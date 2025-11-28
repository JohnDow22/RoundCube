#!/usr/bin/env python3
"""
Тестирование XXE (XML External Entity) в Roundcube
"""
import subprocess

CONTAINER = "roundcube_test"

def docker_exec(cmd):
    result = subprocess.run(
        ["wsl", "docker", "exec", CONTAINER, "sh", "-c", cmd],
        capture_output=True, text=True
    )
    return result.stdout

print("="*70)
print("ПРОВЕРКА XXE (XML EXTERNAL ENTITY INJECTION)")
print("="*70)

# 1. Проверяем КАК используется DOMDocument
print("\n[1] Детальный анализ использования DOMDocument:")
dom_code = docker_exec("""
sed -n '690,710p' /var/www/html/program/lib/Roundcube/rcube_washtml.php
""")
print(dom_code)

# 2. Проверяем есть ли защита от XXE
print("\n[2] Поиск защиты от XXE:")
xxe_protection = docker_exec(r"""
grep -B 3 -A 3 'new DOMDocument\|loadXML' /var/www/html/program/lib/Roundcube/rcube_washtml.php | head -40
""")
print(xxe_protection)

# 3. Где используется XML parsing из user input?
print("\n[3] Поиск XML parsing с user input:")
xml_input = docker_exec(r"""
grep -rn 'loadXML.*\$_\|simplexml_load.*\$_' /var/www/html/program --include='*.php'
""")
if xml_input.strip():
    print("[!!!] НАЙДЕНО:")
    print(xml_input)
else:
    print("[+] Прямого XML parsing user input не найдено")

# 4. Проверяем vCard import (может быть XML)
print("\n[4] vCard import (может содержать XML):")
vcard = docker_exec("""
grep -A 10 'vcard.*import\|rcube_vcard' /var/www/html/program/actions/contacts/import.php | head -20
""")
print(vcard)

# 5. Проверяем SVG upload (SVG = XML!)
print("\n[5] SVG upload (SVG это XML - XXE возможен!):")
svg = docker_exec(r"""
grep -rn 'image/svg\|svg.*upload\|\.svg' /var/www/html/program --include='*.php' | head -10
""")
print(svg if svg.strip() else "[+] SVG handling не найден")

print("\n" + "="*70)
print("ВЫВОД:")
print("="*70)
print("""
XXE ВЕКТОР:
1. DOMDocument используется БЕЗ libxml_disable_entity_loader(true)
2. Если есть места где парсится XML от пользователя → XXE!
3. Особенно: vCard (может быть XML), SVG images

PAYLOAD для XXE:
<?xml version="1.0"?>
<!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>
<root>&xxe;</root>

НУЖНО: Найти endpoint где можно загрузить XML/SVG
""")

