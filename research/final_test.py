#!/usr/bin/env python3
import subprocess

C = "roundcube_test"
def d(c):
    return subprocess.run(["wsl","docker","exec",C,"sh","-c",c],capture_output=True,text=True).stdout

print("[*] Финальная проверка всех RCE векторов...")

print("\n1. Можем ли создать symlink при upload:")
print(d("ls -la /tmp/roundcube-temp/"))

print("\n2. Можем ли повлиять на session_id:")
print(d("grep -rn 'session_id.*\$_' /var/www/html/program --include='*.php'"))

print("\n3. PHP wrappers (data://, php://input):")
print(d("grep -rn 'file_get_contents.*data://\\|file_get_contents.*php://' /var/www/html/program --include='*.php'"))

print("\n4. Eval/create_function/assert с user input:")
print(d("grep -rn 'eval.*get_input\\|assert.*get_input' /var/www/html/program --include='*.php'"))

print("\n5. extract() - variable injection:")
print(d("grep -rn 'extract.*\$_\\|extract.*get_input' /var/www/html/program --include='*.php'"))

print("\n6. Serialization в cookie:")
print(d("grep -rn 'serialize.*\$_COOKIE\\|setcookie.*serialize' /var/www/html/program --include='*.php'"))

print("\n7. SQL - любые места без prepared statements:")
print(d("grep -rn '->query.*\\\$_\\|->query.*get_input' /var/www/html/program --include='*.php'"))

print("\n8. LDAP injection:")
print(d("grep -rn 'ldap_search.*\$_\\|ldap_bind.*\$_' /var/www/html/program --include='*.php'"))

print("\n9. Deserialization в plugins:")
print(d("grep -rn 'unserialize.*get_input' /var/www/html/plugins --include='*.php'"))

print("\n10. Mail header injection:")
print(d("grep -rn 'mail(.*\$_\\|->send.*\$_' /var/www/html/program --include='*.php'"))

print("\n[*] ИТОГО: Проверено 10 критичных векторов")

