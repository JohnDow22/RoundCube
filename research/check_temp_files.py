#!/usr/bin/env python3
"""
Проверка куда сохраняются временные файлы и можно ли их контролировать
"""
import subprocess

CONTAINER = "roundcube_test"

def docker_exec(cmd):
    result = subprocess.run(
        ["wsl", "docker", "exec", CONTAINER, "sh", "-c", cmd],
        capture_output=True, text=True
    )
    return result.stdout

print("="*60)
print("АНАЛИЗ TEMP FILES И UPLOAD PATHS")
print("="*60)

# 1. Смотрим функцию temp_filename
print("\n[1] Функция temp_filename():")
code = docker_exec("sed -n '1719,1760p' /var/www/html/program/lib/Roundcube/rcube_utils.php")
print(code)

# 2. Смотрим куда temp_dir указывает
print("\n[2] Проверка temp_dir из конфига:")
temp_dir = docker_exec("grep -r 'temp_dir' /var/www/html/config/")
print(temp_dir)

# 3. Проверяем права на /tmp
print("\n[3] Права на /tmp/:")
perms = docker_exec("ls -lad /tmp /var/www/html/temp")
print(perms)

# 4. Смотрим attachment_upload.php детально
print("\n[4] Код attachment_upload.php:")
attach = docker_exec("cat /var/www/html/program/actions/mail/attachment_upload.php | head -80")
print(attach[:1500])

# 5. Проверяем можем ли контролировать имя через filename
print("\n[5] Обработка filename в upload:")
filename_check = docker_exec("grep -A 5 -B 5 'filename' /var/www/html/program/actions/mail/attachment_upload.php | head -30")
print(filename_check)

print("\n" + "="*60)
print("КЛЮЧЕВЫЕ НАХОДКИ:")
print("="*60)

