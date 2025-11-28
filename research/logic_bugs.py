#!/usr/bin/env python3
import subprocess

C = "roundcube_test"
def d(c):
    return subprocess.run(["wsl","docker","exec",C,"sh","-c",c],capture_output=True,text=True).stdout

print("[*] Поиск LOGIC BUGS...")

print("\n[1] CSRF token bypass - есть ли незащищённые actions:")
print(d("grep -rn 'check_request.*nocheck\\|skip.*token' /var/www/html/program/actions --include='*.php'")[:500])

print("\n[2] Auth bypass - проверка авторизации:")
print(d("grep -rn 'login_check\\|check_auth' /var/www/html/program/include --include='*.php'")[:500])

print("\n[3] Password reset - можем ли предсказать токен:")
print(d("grep -rn 'password.*reset\\|forgot.*password' /var/www/html/program/actions --include='*.php'")[:300])

print("\n[4] Account takeover - можем ли изменить email без подтверждения:")
print(d("grep -rn 'identity.*save\\|email.*change' /var/www/html/program/actions/settings --include='*.php'")[:400])

print("\n[5] IDOR - можем ли читать чужие данные:")
print(d("cat /var/www/html/program/actions/mail/get.php | grep -A 5 '_uid'")[:500])

print("\n[6] Mass assignment - можем ли установить admin через POST:")
print(d("grep -rn 'is_admin\\|role.*admin' /var/www/html/program --include='*.php'")[:300])

print("\n[7] Weak randomness - rand() вместо random_bytes:")
print(d("grep -rn '\\bmt_rand\\b\\|\\brand\\b' /var/www/html/program/lib --include='*.php'")[:400])

print("\n[*] Проверяю есть ли debug endpoints...")
print(d("find /var/www/html/program/actions -name '*debug*' -o -name '*test*' 2>/dev/null"))

print("\n[*] Проверяю info disclosure...")
print(d("grep -rn 'phpinfo\\|print_r.*\$_\\|var_dump.*\$_' /var/www/html/program --include='*.php'")[:300])

