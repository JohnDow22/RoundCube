#!/usr/bin/env python3
"""
Проверка ВСЕХ возможных RCE векторов в Roundcube
"""
import subprocess

CONTAINER = "roundcube_test"

def docker_exec(cmd):
    result = subprocess.run(
        ["wsl", "docker", "exec", CONTAINER, "sh", "-c", cmd],
        capture_output=True, text=True
    )
    return result.stdout

def banner(title):
    print("\n" + "="*70)
    print(f"[*] {title}")
    print("="*70)

print("="*70)
print("  ПОИСК ВСЕХ RCE ВЕКТОРОВ В ROUNDCUBE 1.6.11")
print("="*70)

# ============================================================
# 1. PHP OBJECT INJECTION
# ============================================================
banner("1. PHP OBJECT INJECTION (unserialize с user input)")

print("\n[Ищу unserialize с GET/POST/COOKIE...]")
obj_inject = docker_exec(r"""
grep -rn 'unserialize.*\$_GET\|unserialize.*\$_POST\|unserialize.*\$_COOKIE' \
/var/www/html/program /var/www/html/plugins --include='*.php'
""")
if obj_inject.strip():
    print("[!!!] НАЙДЕНО:")
    print(obj_inject)
else:
    print("[+] Не найдено (защищено)")

# ============================================================
# 2. SSTI (SERVER-SIDE TEMPLATE INJECTION)
# ============================================================
banner("2. SSTI (Template Injection)")

print("\n[Проверяю eval_expression на уязвимость к SSTI...]")
# Уже нашли eval() - проверяем можно ли влиять на expression
ssti = docker_exec(r"""
grep -B 5 -A 5 'eval_expression' /var/www/html/program/include/rcmail_output_html.php | head -40
""")
print(ssti)

# ============================================================
# 3. XXE (XML EXTERNAL ENTITY)
# ============================================================
banner("3. XXE (XML External Entity Injection)")

print("\n[Ищу XML парсеры...]")
xxe = docker_exec(r"""
grep -rn 'simplexml_load\|DOMDocument\|XMLReader\|xml_parse' \
/var/www/html/program --include='*.php' | head -15
""")
print(xxe if xxe.strip() else "[+] XML парсеры не найдены")

print("\n[Проверяю защиту от XXE (libxml_disable_entity_loader)...]")
xxe_protect = docker_exec(r"""
grep -rn 'libxml_disable_entity_loader\|LIBXML_NOENT' \
/var/www/html/program --include='*.php'
""")
print(xxe_protect if xxe_protect.strip() else "[!] Защита не найдена!")

# ============================================================
# 4. PHAR DESERIALIZATION
# ============================================================
banner("4. PHAR DESERIALIZATION")

print("\n[Ищу phar:// wrapper...]")
phar = docker_exec(r"""
grep -rn 'phar://\|file_get_contents.*phar\|file_exists.*phar' \
/var/www/html/program /var/www/html/plugins --include='*.php'
""")
print(phar if phar.strip() else "[+] Phar wrapper не используется")

# ============================================================
# 5. IMAGETRAGICK / IMAGEMAGICK RCE
# ============================================================
banner("5. IMAGEMAGICK RCE (ImageTragick)")

print("\n[Проверяю использование ImageMagick...]")
imagick = docker_exec(r"""
grep -rn 'new.*Imagick\|\\Imagick\|imagemagick\|convert.*exec' \
/var/www/html/program --include='*.php' | head -10
""")
print(imagick if imagick.strip() else "[+] ImageMagick не используется")

# Проверяем rcube::exec для ImageMagick
print("\n[Проверяю rcube::exec с convert/identify...]")
im_exec = docker_exec(r"""
grep -A 5 'rcube::exec.*convert\|rcube::exec.*identify' \
/var/www/html/program/lib/Roundcube/rcube_image.php | head -20
""")
print(im_exec)

# ============================================================
# 6. SSRF (SERVER-SIDE REQUEST FORGERY)
# ============================================================
banner("6. SSRF (Server-Side Request Forgery)")

print("\n[Ищу curl/file_get_contents с URL...]")
ssrf = docker_exec(r"""
grep -rn 'curl_init\|curl_exec\|file_get_contents.*http' \
/var/www/html/program --include='*.php' | head -15
""")
print(ssrf if ssrf.strip() else "[+] SSRF векторы не найдены")

# ============================================================
# 7. IMAP COMMAND INJECTION
# ============================================================
banner("7. IMAP COMMAND INJECTION")

print("\n[Ищу IMAP команды с user input...]")
imap_inject = docker_exec(r"""
grep -rn 'imap_search\|->search\|SEARCH.*\$' \
/var/www/html/program/lib/Roundcube/rcube_imap*.php | head -10
""")
print(imap_inject)

# ============================================================
# 8. SIEVE SCRIPT INJECTION
# ============================================================
banner("8. SIEVE SCRIPT INJECTION")

print("\n[Проверяю ManageSieve plugin...]")
sieve = docker_exec(r"""
grep -rn 'sieve.*script\|load_script\|save_script' \
/var/www/html/plugins/managesieve/lib --include='*.php' | head -10
""")
print(sieve)

# ============================================================
# 9. RACE CONDITION
# ============================================================
banner("9. RACE CONDITION в temp files")

print("\n[Проверяю предсказуемость temp файлов...]")
race = docker_exec(r"""
ls -la /tmp/roundcube-temp/ 2>/dev/null | head -10
""")
print(race if race.strip() else "[+] Temp директория пуста")

# ============================================================
# 10. CRYPTO WEAKNESSES
# ============================================================
banner("10. КРИПТОГРАФИЯ (слабые алгоритмы)")

print("\n[Проверяю des_key и encryption...]")
crypto = docker_exec(r"""
grep -rn 'des_key\|mcrypt\|md5.*password\|sha1.*password' \
/var/www/html/program/lib --include='*.php' | head -10
""")
print(crypto)

print("\n" + "="*70)
print("ФИНАЛЬНЫЕ ВЫВОДЫ:")
print("="*70)

