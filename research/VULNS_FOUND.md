# ��🔥 РЕАЛЬНЫЕ УЯЗВИМОСТИ И ВЕКТОРЫ АТАКИ В ROUNDCUBE

---

## ✅ ПОДТВЕРЖДЁННЫЕ СЛАБЫЕ МЕСТА

### 1. 🚨 COMMAND INJECTION через конфиг (Password Plugin)

**Файл:** `plugins/password/drivers/sasl.php:43`

```php
$args = rcmail::get_instance()->config->get('password_saslpasswd_args', '');
if ($fh = popen("{$curdir}/chgsaslpasswd -p {$args} {$username}", 'w')) {
```

**Проблема:**
- `$args` берётся из конфига БЕЗ санитизации
- Напрямую подставляется в `popen()`
- Если конфиг `password_saslpasswd_args` = `"; whoami #"`, то выполнится команда!

**Эксплуатация:**
```ini
; В config.inc.php
$config['password_saslpasswd_args'] = '"; rm -rf / #';
```

**Требования:** Доступ админа к конфигу (или уязвимость записи в конфиг)

**Severity:** 🔴 CRITICAL (если есть config write)

---

### 2. 🚨 COMMAND INJECTION #2 (DBMail driver)

**Файл:** `plugins/password/drivers/dbmail.php:41`

```php
$args = rcmail::get_instance()->config->get('password_dbmail_args', '');
$command = "{$curdir}/chgdbmailusers -c {$username} -w {$password} {$args}";
exec($command, $output, $return_value);
```

**Проблема:** Аналогична sasl.php

**Severity:** 🔴 CRITICAL (если есть config write)

---

### 3. 🟠 ПОТЕНЦИАЛЬНЫЙ SSTI через eval_expression()

**Файл:** `program/include/rcmail_output_html.php:1284`

```php
protected function eval_expression($expression)
{
    $expression = preg_replace(
        ['/session:([a-z0-9_]+)/i', '/request:([a-z0-9_]+)/i', ...],
        ["(\$_SESSION['\\1'] ?? null)", "rcube_utils::get_input_value('\\1', ...)", ...],
        $expression
    );
    return eval("return ({$expression});");
}
```

**Проблема:**
- Используется `eval()` на шаблонных выражениях
- Регулярка ограничивает инъекцию (`[a-z0-9_]+`), НО:
  - Если кастомный скин/плагин передаёт сырой `$expression` от юзера → RCE
  - Если есть способ повлиять на сам шаблон → RCE

**Вектор атаки:**
1. Найти плагин который вызывает `eval_expression()` с юзерским вводом
2. Или скомпрометировать скин/шаблон

**Severity:** 🟠 HIGH (требует дополнительной уязвимости)

---

### 4. 🟠 UNSERIALIZE на зашифрованных данных (Enigma Plugin)

**Файл:** `plugins/enigma/lib/enigma_engine.php:1170`

```php
if (!empty($_SESSION['enigma_pass'])) {
    $config = $this->rc->decrypt($_SESSION['enigma_pass']);
    $config = unserialize($config);
}
```

**Проблема:**
- `unserialize()` на данных из сессии
- Даже после расшифровки — если есть способ записать в `$_SESSION['enigma_pass']` сырые данные → PHP Object Injection

**Вектор атаки:**
1. Session fixation/poisoning
2. Обход шифрования (слабый ключ?)
3. Прямая запись в сессию через другую уязвимость

**Severity:** 🟠 HIGH (требует session poisoning)

---

### 5. 🟡 XSS в шаблонах (требует проверки)

**Места:**
- Любые места где `eval_expression()` вызывается с аттрибутами из HTML
- Template: `<object expression="..." />`
- Condition: `<if condition="..." />`

**Если скин позволяет юзеру влиять на эти аттрибуты → потенциальный XSS**

**Severity:** 🟡 MEDIUM (зависит от скинов/плагинов)

---

## 🎯 ВЕКТОРЫ ДАЛЬНЕЙШЕЙ АТАКИ

### A. Поиск Config Write уязвимости
- ✅ Installer закрыт (404) — ОК
- ⚠️ Проверить плагины на наличие функций записи в конфиг
- ⚠️ Проверить Settings → можно ли через UI менять опасные настройки

### B. Session Poisoning
- Попробовать записать в `$_SESSION` произвольные данные
- Проверить plugin hooks которые пишут в сессию
- LFI → session file → unserialize

### C. Template/Skin Injection
- Найти плагин который генерирует шаблоны с юзерским вводом
- Проверить загрузку кастомных скинов

### D. Plugin-Specific Bugs
- `managesieve`: загрузка Sieve-скриптов (проверить парсер)
- `filesystem_attachments`: path traversal в uploaded files
- `enigma`: GPG key injection

---

## 📋 ДАЛЬШЕ ДОЛБИТЬ:

1. **Попробовать войти в Roundcube** (нужны валидные креды)
2. **Включить SQL query log** в Docker (смотреть на SQLi)
3. **Fuzzing файлов:**
   - Загрузить crafted изображение (ImageMagick RCE)
   - Загрузить malformed vCard/CSV (contacts import)
   - Загрузить Sieve script с инъекцией
4. **Проверить все плагины** один за одним
5. **Попытаться повлиять на конфиг** через Settings UI

---

## 🔥 ГДЕ КОПАТЬ ДАЛЬШЕ

### Приоритет 1: Password Plugin
- Найти способ записи в config → instant RCE через sasl/dbmail drivers
- Проверить можно ли через UI задать `password_*_args`

### Приоритет 2: Enigma Plugin  
- Session poisoning → Object Injection
- Проверить GPG key import на command injection

### Приоритет 3: ManageSieve
- Sieve script upload → server-side code execution?
- Parser bugs в libsieve

### Приоритет 4: File Uploads
- ImageMagick exploits (crafted JPEG/PNG)
- Path traversal в attachments
- ZIP bomb/directory traversal при распаковке

---

**Статус:** ⏳ Нужен доступ в Docker контейнер для глубокой проверки  
**Найдено векторов:** 5 потенциальных  
**Критичность:** 2x CRITICAL (при наличии config write)

