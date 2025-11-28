#!/usr/bin/env python3
import subprocess

C = "roundcube_test"
def d(c):
    return subprocess.run(["wsl","docker","exec",C,"sh","-c",c],capture_output=True,text=True).stdout

print("[*] Проверка IDOR (чтение чужих данных)...")

print("\n[1] Mail GET - проверка authorization:")
code = d("sed -n '25,80p' /var/www/html/program/actions/mail/get.php")
print(code[:800])

print("\n[2] Attachment GET - можем ли читать чужие attachments:")
att = d("sed -n '30,60p' /var/www/html/program/actions/mail/attachment_display.php")  
print(att)

print("\n[3] Contact photo - можем ли читать чужие фото:")
photo = d("sed -n '35,60p' /var/www/html/program/actions/contacts/photo.php")
print(photo)

print("\n[*] Ищу UUID/ID generation - предсказуемые ли:")
uuid = d("grep -rn 'file_id\\|generate_id\\|uniqid' /var/www/html/plugins/filesystem_attachments --include='*.php'")
print(uuid)

