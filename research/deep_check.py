#!/usr/bin/env python3
import subprocess

CONTAINER = "roundcube_test"

def d(cmd):
    return subprocess.run(["wsl", "docker", "exec", CONTAINER, "sh", "-c", cmd], 
                         capture_output=True, text=True).stdout

print("[*] Проверка .htaccess upload...")
htaccess = d("grep -rn 'htaccess\\|\\.htaccess' /var/www/html/program/actions --include='*.php' | head -5")
print(htaccess if htaccess.strip() else "[+] Нет специальной обработки")

print("\n[*] Проверка file extension validation...")
ext_check = d("grep -rn 'pathinfo.*EXTENSION\\|getimagesize\\|mime_content_type' /var/www/html/program/actions/contacts/upload_photo.php")
print(ext_check)

print("\n[*] Какие extensions разрешены для upload...")
allowed = d("grep -rn 'IMAGE_TYPES\\|allowed.*ext' /var/www/html/program/actions/contacts/upload_photo.php | head -3")
print(allowed)

print("\n[*] Проверка session storage location...")
sess = d("php -r 'echo session_save_path();'")
print(f"Session path: {sess}")

print("\n[*] Temp files - можем ли создать predictable name...")
temp_test = d("ls -la /tmp/roundcube-temp/ | head -10")
print(temp_test)

print("\n[*] Проверка ManageSieve - можем ли загрузить скрипт с PHP...")
sieve = d("cat /var/www/html/plugins/managesieve/lib/Roundcube/rcube_sieve_engine.php | grep -A 10 'file_get_contents.*_FILES'")
print(sieve[:500] if sieve.strip() else "[+] Sieve безопасен")

print("\n[*] Проверка Enigma - GPG key import...")
enigma = d("find /var/www/html/plugins/enigma -name '*.php' -exec grep -l 'import.*key\\|gnupg' {} \\; | head -5")
print(enigma)

print("\n[*] Ищу deprecated функции (могут быть баги)...")
deprecated = d("grep -rn 'create_function\\|assert.*\\$\\|preg_replace.*/e' /var/www/html/program --include='*.php'")
print(deprecated if deprecated.strip() else "[+] Deprecated функций нет")

print("\n[*] Проверка strcmp (type juggling)...")
strcmp = d("grep -rn 'strcmp.*password\\|strcmp.*token' /var/www/html/program --include='*.php' | head -5")
print(strcmp if strcmp.strip() else "[+] strcmp не используется")

print("\n[*] Loose comparison (==) в auth...")
loose = d("grep -rn '==.*password\\|==.*auth\\|==.*token' /var/www/html/program/actions --include='*.php' | head -5")
print(loose if loose.strip() else "[+] Строгое сравнение")

