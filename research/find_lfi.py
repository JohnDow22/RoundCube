#!/usr/bin/env python3
"""
Поиск LFI (Local File Inclusion) в Roundcube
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
print("ПОИСК LFI (LOCAL FILE INCLUSION)")
print("="*60)

# 1. Ищем include/require с переменными
print("\n[1] Поиск include/require с переменными:")
includes = docker_exec(r"""
grep -rn 'include.*\$\|require.*\$' /var/www/html/program --include='*.php' | \
grep -v 'vendor\|test' | head -20
""")
print(includes)

# 2. Ищем параметры которые могут быть файлами
print("\n[2] Поиск опасных параметров (_skin, _lang, _file):")
params = docker_exec(r"""
grep -rn 'get_input.*_skin\|get_input.*_lang\|get_input.*_file\|get_input.*_plugin' \
/var/www/html/program --include='*.php' | head -20
""")
print(params)

# 3. Проверяем обработку _skin параметра
print("\n[3] Как обрабатывается _skin:")
skin_code = docker_exec("""
grep -A 10 -B 5 '_skin' /var/www/html/program/lib/Roundcube/rcube_config.php | head -30
""")
print(skin_code)

# 4. Проверяем template включение
print("\n[4] Поиск template inclusion:")
templates = docker_exec(r"""
grep -rn 'include.*template\|require.*template' /var/www/html/program/include --include='*.php' | head -10
""")
print(templates)

# 5. Ищем file_get_contents с переменными
print("\n[5] file_get_contents с user input:")
fgc = docker_exec(r"""
grep -rn 'file_get_contents.*\$' /var/www/html/program/actions --include='*.php' | head -15
""")
print(fgc)

print("\n" + "="*60)
print("ПОТЕНЦИАЛЬНЫЕ LFI ВЕКТОРЫ:")
print("="*60)
print("""
Нужно проверить параметры:
1. _skin - выбор темы оформления
2. _lang - выбор языка
3. _plugin - загрузка плагинов
4. _template - шаблоны
5. _file - любые file операции

ТЕСТ:
curl http://localhost:8080/?_skin=../../../../etc/passwd
curl http://localhost:8080/?_lang=../../../../etc/passwd
""")

