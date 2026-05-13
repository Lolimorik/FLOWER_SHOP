import os
import re

def fix_file(filepath):
    """Исправляет основные проблемы pylint в файле"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. Удаляем trailing whitespace
    content = re.sub(r'[ \t]+$', '', content, flags=re.MULTILINE)
    
    # 2. Добавляем final newline
    if not content.endswith('\n'):
        content += '\n'
    
    # 3. Добавляем базовый docstring для модуля если его нет
    if not content.startswith('"""'):
        lines = content.split('\n')
        # Находим первую строку с кодом
        insert_pos = 0
        for i, line in enumerate(lines):
            if line.startswith('#') or line.strip() == '':
                insert_pos = i + 1
            else:
                break
        lines.insert(insert_pos, '"""Module for Flower Shop API."""\n')
        content = '\n'.join(lines)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

# Обрабатываем все Python-файлы
for root, dirs, files in os.walk('app'):
    for file in files:
        if file.endswith('.py'):
            filepath = os.path.join(root, file)
            print(f"Fixing {filepath}...")
            fix_file(filepath)

print("Done! All files fixed.")