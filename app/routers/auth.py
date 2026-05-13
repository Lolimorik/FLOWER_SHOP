"""Module for Flower Shop API."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from ..database import get_db
from ..schemas.user import UserCreate, UserResponse, Token
from ..services.auth import (
    authenticate_user,
    create_access_token,
    create_user,
    get_user_by_username,
    get_user_by_email,
    get_current_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from ..models.user import User

router = APIRouter()

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="🔐 Регистрация",
    description="Регистрирует нового пользователя. Username и email должны быть уникальными.",
    responses={
        201: {"description": "Пользователь создан"},
        400: {"description": "Username или email уже заняты"}
    }
)
def register(user: UserCreate, db: Session = Depends(get_db)):
    # Проверяем что пользователь не существует
    if get_user_by_username(db, user.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    if get_user_by_email(db, user.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    db_user = create_user(db, user.username, user.email, user.password)
    return db_user

@router.post(
    "/login",
    response_model=Token,
    summary="🔐 Вход в систему",
    description="Аутентификация по username/password. Возвращает JWT access token.",
    responses={
        200: {"description": "Токен выдан"},
        401: {"description": "Неверный логин или пароль"}
    }
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get(
    "/me",
    response_model=UserResponse,
    summary="🔐 Текущий пользователь",
    description="Возвращает данные авторизованного пользователя.",
    responses={
        200: {"description": "OK"},
        401: {"description": "Требуется авторизация"}
    }
)
def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get(
    "/protected",
    summary="🔐 Защищённый эндпоинт",
    description="Демонстрационный защищённый эндпоинт.",
    responses={200: {"description": "OK"}, 401: {"description": "Нет доступа"}}
)
def protected_route(current_user: User = Depends(get_current_user)):
    return {
        "message": f"Hello {current_user.username}! This is a protected endpoint.",
        "user_id": current_user.id
    }
