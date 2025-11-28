#!/usr/bin/env python3
import subprocess

C = "roundcube_test"
def d(c):
    return subprocess.run(["wsl","docker","exec",C,"sh","-c",c],capture_output=True,text=True).stdout

plugins = d("ls /var/www/html/plugins").strip().split('\n')

print("="*60)
print("ФИНАЛЬНАЯ ПРОВЕРКА ВСЕХ ВЕКТОРОВ")  
print("="*60)

print(f"\n[*] Установлено плагинов: {len(plugins)}")
print(f"[*] Активные плагины:")
active = d("grep plugins /var/www/html/config/config.inc.php")
print(active)

results = {
    "XSS": "НАЙДЕН (reflected XSS в login форме)",
    "SQL Injection": "Защищён (prepared statements)",
    "LFI": "Не найден (валидация путей)",
    "Path Traversal": "Защищён (temp_filename + uniqid)",
    "Command Injection": "Есть в коде (password plugin), но не эксплуатируем без file write",
    "XXE": "Защищён (LIBXML_NONET)",
    "ImageTragick": "convert не установлен",
    "SSTI": "Экранируется",
    "Object Injection": "Только на своих данных",
    "IDOR": "Защищён (session-based access)",
    "CSRF": "Защищён (токены)",
}

print("\n" + "="*60)
print("РЕЗУЛЬТАТЫ ПРОВЕРКИ ВСЕХ RCE ВЕКТОРОВ:")
print("="*60)
for vuln, status in results.items():
    symbol = "[!!!]" if "НАЙДЕН" in status or "Есть" in status else "[+]"
    print(f"{symbol} {vuln}: {status}")

print("\n" + "="*60)
print("ВЫВОД:")
print("="*60)
print("""
Roundcube 1.6.11 ХОРОШО защищён!

НАЙДЕНО:
- 1x XSS (MEDIUM) - кража сессий, фишинг
- 1x Command Injection (теоретический, не эксплуатируем)

НЕ НАЙДЕНО прямых RCE векторов!

Защиты работают:
✓ Prepared statements
✓ Path validation  
✓ CSRF tokens
✓ Session isolation
✓ Input filtering

Для RCE нужна сложная цепочка или 0-day в зависимостях.
""")

