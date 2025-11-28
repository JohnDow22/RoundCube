#!/usr/bin/env python3
"""
Активный поиск LFI в Roundcube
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

print("="*70)
print("АКТИВНЫЙ ПОИСК LFI (LOCAL FILE INCLUSION) В ROUNDCUBE")
print("="*70)

# 1. ПОИСК: include/require с GET/POST параметрами
print("\n[1] Ищу include/require с user input...")
print("-"*70)

search1 = r"""
find /var/www/html/program /var/www/html/plugins -name '*.php' -exec grep -l 'include.*\$_GET\|include.*\$_POST\|include.*\$_REQUEST\|require.*\$_GET\|require.*\$_POST' {} \; 2>/dev/null
"""
result = docker_exec(search1)
if result.strip():
    print("[!!!] НАЙДЕНЫ ФАЙЛЫ С ПРЯМЫМ include($_GET):")
    print(result)
else:
    print("[+] Прямых include($_GET) не найдено")

# 2. ПОИСК: Параметры которые влияют на пути файлов
print("\n[2] Ищу параметры влияющие на file paths...")
print("-"*70)

# Ищем get_input_value для file-related параметров
search2 = r"""
grep -rn 'get_input.*_file\|get_input.*_path\|get_input.*_skin\|get_input.*_lang\|get_input.*_plugin\|get_input.*_template' \
/var/www/html/program/actions --include='*.php' | head -20
"""
result = docker_exec(search2)
print(result)

# 3. ДЕТАЛЬНАЯ ПРОВЕРКА: Skin handling
print("\n[3] Детальная проверка обработки _skin параметра...")
print("-"*70)

search3 = r"""
grep -A 20 'function load_skin' /var/www/html/program/lib/Roundcube/rcube_output.php | head -25
"""
result = docker_exec(search3)
print(result)

# 4. ПРОВЕРКА: Template loading
print("\n[4] Как загружаются templates...")
print("-"*70)

search4 = r"""
grep -A 15 'function load_template' /var/www/html/program/include/rcmail_output_html.php | head -20
"""
result = docker_exec(search4)
print(result)

# 5. ПРОВЕРКА: Plugin loading
print("\n[5] Как загружаются плагины...")
print("-"*70)

search5 = r"""
grep -A 10 'function load_plugin' /var/www/html/program/lib/Roundcube/rcube_plugin_api.php | head -15
"""
result = docker_exec(search5)
print(result)

# 6. ПОИСК: readfile/file_get_contents с параметрами
print("\n[6] readfile/file_get_contents с user input...")
print("-"*70)

search6 = r"""
grep -rn 'readfile.*get_input\|file_get_contents.*get_input' /var/www/html/program --include='*.php'
"""
result = docker_exec(search6)
if result.strip():
    print(result)
else:
    print("[+] Не найдено")

# 7. ПРОВЕРКА: Attachment display/download
print("\n[7] Attachment display (потенциальный LFI)...")
print("-"*70)

search7 = r"""
cat /var/www/html/program/actions/mail/attachment_display.php | head -60
"""
result = docker_exec(search7)
print(result[:800])

print("\n" + "="*70)
print("ИТОГО:")
print("="*70)

