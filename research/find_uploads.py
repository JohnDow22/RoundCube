#!/usr/bin/env python3
"""
Поиск file upload endpoints и проверка на path traversal
"""
import subprocess
import re

CONTAINER = "roundcube_test"

def docker_exec(cmd):
    result = subprocess.run(
        ["wsl", "docker", "exec", CONTAINER, "sh", "-c", cmd],
        capture_output=True, text=True
    )
    return result.stdout

print("="*60)
print("ПОИСК FILE UPLOAD ВЕКТОРОВ В ROUNDCUBE")
print("="*60)

# 1. Ищем все места где используется $_FILES
print("\n[1] Поиск использования $_FILES...")
files_usage = docker_exec("grep -r '\\$_FILES' /var/www/html/program /var/www/html/plugins --include='*.php' | head -20")
print(files_usage)

# 2. Ищем move_uploaded_file
print("\n[2] Поиск move_uploaded_file()...")
move_files = docker_exec("grep -rn 'move_uploaded_file' /var/www/html/program /var/www/html/plugins --include='*.php'")
print(move_files)

# 3. Ищем file upload actions
print("\n[3] Поиск upload actions...")
actions = docker_exec("find /var/www/html/program/actions -name '*upload*' -o -name '*import*' -o -name '*attach*'")
print(actions)

# 4. Проверяем куда сохраняются attachments
print("\n[4] Проверка attachment handler...")
attach_code = docker_exec("cat /var/www/html/plugins/filesystem_attachments/filesystem_attachments.php | grep -A 10 'move_uploaded_file'")
print(attach_code)

# 5. Ищем temp_filename (куда сохраняются временные файлы)
print("\n[5] Поиск temp_filename()...")
temp_usage = docker_exec("grep -rn 'temp_filename\\|tempnam' /var/www/html/program/lib --include='*.php' | head -10")
print(temp_usage)

# 6. Проверяем contact import (vCard/CSV)
print("\n[6] Проверка contact import...")
import_code = docker_exec("cat /var/www/html/program/actions/contacts/import.php | grep -A 5 'move_uploaded_file'")
print(import_code)

print("\n" + "="*60)
print("ВЫВОДЫ:")
print("="*60)
print("""
НУЖНО ПРОВЕРИТЬ:
1. Attachment upload - path traversal в имени файла?
2. Contact import (vCard/CSV) - можно ли загрузить PHP?
3. Sieve script upload - исполняется ли как PHP?
4. Avatar/photo upload - контроль пути?
5. Temp files - предсказуемые имена?

СЛЕДУЮЩИЙ ШАГ: Попробовать загрузить файл через каждый endpoint
с payload: filename="../../../config/evil.inc.php"
""")

