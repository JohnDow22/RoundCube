#!/usr/bin/env python3
"""
Тестирование Path Traversal в file uploads
Можем ли контролировать куда сохраняется файл через имя?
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
print("ПОИСК PATH TRAVERSAL В FILE UPLOADS")
print("="*60)

# 1. Проверяем КАК обрабатывается filename при upload
print("\n[1] Обработка filename в contact import:")
code = docker_exec("""
cat /var/www/html/program/actions/contacts/import.php | grep -A 20 'tmp_name'
""")
print(code[:1000])

# 2. Смотрим temp_filename детально - можем ли влиять на путь?
print("\n[2] Функция temp_filename (генерация пути):")
temp_func = docker_exec("sed -n '1719,1750p' /var/www/html/program/lib/Roundcube/rcube_utils.php")
print(temp_func)

# 3. Проверяем есть ли места где filename напрямую используется в пути
print("\n[3] Поиск прямого использования filename в пути:")
dangerous = docker_exec(r"""
grep -rn 'move_uploaded_file.*\$_FILES.*name\|copy.*\$_FILES.*name' \
/var/www/html/program /var/www/html/plugins --include='*.php'
""")
if dangerous.strip():
    print("[!!!] НАЙДЕНО:")
    print(dangerous)
else:
    print("[+] Прямого использования не найдено")

# 4. Проверяем filesystem_attachments plugin детально
print("\n[4] filesystem_attachments - КАК генерируется путь:")
fs_attach = docker_exec("sed -n '70,90p' /var/www/html/plugins/filesystem_attachments/filesystem_attachments.php")
print(fs_attach)

# 5. Проверяем есть ли verify_path или подобная защита
print("\n[5] Проверка на наличие verify_path:")
verify = docker_exec("grep -rn 'verify_path' /var/www/html/plugins/filesystem_attachments/filesystem_attachments.php")
print(verify)

print("\n" + "="*60)
print("ВЫВОД:")
print("="*60)
print("""
Path Traversal защищен если:
- Имя файла НЕ используется в move_uploaded_file()
- Путь генерируется через temp_filename() с uniqid()
- Есть verify_path() проверка

Альтернативные векторы:
- Symlink attack (если можем создавать симлинки)
- Race condition в temp файлах
- Предсказуемые имена временных файлов
""")

