# PHP Vulnerability Grep Patterns for Roundcube
## Security Research Patterns

---

## 🔴 CRITICAL - SQL Injection

```bash
# Прямая конкатенация в SQL
grep -rn "\$_GET\|\\$_POST\|\\$_REQUEST\|\\$_COOKIE" --include="*.php" | grep -i "query\|select\|insert\|update\|delete\|where"

# Динамический SQL без prepared statements
grep -rPn "->query\s*\([^)]*\\\$" --include="*.php" .
grep -rPn "->exec\s*\([^)]*\\\$" --include="*.php" .

# MySQL функции с переменными
grep -rn "mysql_query\|mysqli_query\|pg_query" --include="*.php" .

# sprintf в SQL (потенциально опасно)
grep -rPn "sprintf\s*\(['\"][^'\"]*SELECT|INSERT|UPDATE|DELETE" --include="*.php" .

# ORDER BY / LIMIT injection
grep -rPn "ORDER BY.*\\\$|LIMIT.*\\\$" --include="*.php" .
```

---

## 🔴 CRITICAL - Command Injection

```bash
# Опасные функции выполнения команд
grep -rn "exec\s*(" --include="*.php" .
grep -rn "system\s*(" --include="*.php" .
grep -rn "passthru\s*(" --include="*.php" .
grep -rn "shell_exec\s*(" --include="*.php" .
grep -rn "popen\s*(" --include="*.php" .
grep -rn "proc_open\s*(" --include="*.php" .
grep -rn "pcntl_exec\s*(" --include="*.php" .

# Backtick execution
grep -rn "\`.*\\\$" --include="*.php" .

# Все вместе
grep -rPn "(exec|system|passthru|shell_exec|popen|proc_open|pcntl_exec)\s*\(" --include="*.php" .
```

---

## 🔴 CRITICAL - Code Injection

```bash
# eval() с переменными
grep -rn "eval\s*(" --include="*.php" .

# create_function (deprecated, но опасно)
grep -rn "create_function\s*(" --include="*.php" .

# assert() как eval
grep -rn "assert\s*(" --include="*.php" .

# preg_replace с /e модификатором (RCE)
grep -rPn "preg_replace\s*\(['\"][^'\"]*\/[a-z]*e[a-z]*['\"]" --include="*.php" .

# Динамический вызов функций
grep -rPn "\\\$[a-zA-Z_]+\s*\(" --include="*.php" .
grep -rn "call_user_func\|call_user_func_array" --include="*.php" .
```

---

## 🔴 CRITICAL - Deserialization (RCE)

```bash
# unserialize с недоверенными данными
grep -rn "unserialize\s*(" --include="*.php" .

# Особенно опасно с GET/POST/COOKIE
grep -rPn "unserialize\s*\(\s*\\\$_(GET|POST|REQUEST|COOKIE)" --include="*.php" .

# phar:// десериализация
grep -rn "phar://" --include="*.php" .
```

---

## 🟠 HIGH - File Inclusion (LFI/RFI)

```bash
# include/require с переменными
grep -rn "include\s*(" --include="*.php" . | grep "\$"
grep -rn "include_once\s*(" --include="*.php" . | grep "\$"
grep -rn "require\s*(" --include="*.php" . | grep "\$"
grep -rn "require_once\s*(" --include="*.php" . | grep "\$"

# Динамический include
grep -rPn "(include|require)(_once)?\s*\(\s*\\\$" --include="*.php" .

# file_get_contents с переменной
grep -rPn "file_get_contents\s*\(\s*\\\$" --include="*.php" .

# fopen с переменной
grep -rPn "fopen\s*\(\s*\\\$" --include="*.php" .
```

---

## 🟠 HIGH - Path Traversal

```bash
# Операции с файлами + переменные
grep -rPn "(file_get_contents|file_put_contents|fopen|readfile|file)\s*\([^)]*\\\$_(GET|POST|REQUEST)" --include="*.php" .

# Конкатенация путей
grep -rPn "\\\$.*\.\s*['\"]\/|['\"].*\.\s*\\\$" --include="*.php" . | grep -i "path\|file\|dir"

# copy/move/rename с переменными
grep -rPn "(copy|rename|move_uploaded_file)\s*\(" --include="*.php" .

# unlink (удаление файлов)
grep -rn "unlink\s*(" --include="*.php" .

# mkdir/rmdir
grep -rn "mkdir\|rmdir" --include="*.php" .
```

---

## 🟠 HIGH - XSS (Cross-Site Scripting)

```bash
# Прямой вывод без экранирования
grep -rn "echo\s*\\\$_" --include="*.php" .
grep -rn "print\s*\\\$_" --include="*.php" .

# Вывод в HTML контексте
grep -rPn "echo\s+['\"].*\\\$|print\s+['\"].*\\\$" --include="*.php" .

# Опасные контексты (JavaScript, href, src)
grep -rPn "javascript:.*\\\$" --include="*.php" .
grep -rPn "href\s*=\s*['\"].*\\\$" --include="*.php" .
grep -rPn "src\s*=\s*['\"].*\\\$" --include="*.php" .

# Отсутствие htmlspecialchars
grep -rPn "(\\\$_GET|\\\$_POST|\\\$_REQUEST)" --include="*.php" . | grep -v "htmlspecialchars\|htmlentities\|strip_tags"
```

---

## 🟠 HIGH - SSRF (Server-Side Request Forgery)

```bash
# URL функции с переменными
grep -rPn "curl_setopt.*CURLOPT_URL.*\\\$" --include="*.php" .
grep -rPn "file_get_contents\s*\(['\"]?https?://\|file_get_contents\s*\(\s*\\\$" --include="*.php" .
grep -rPn "fopen\s*\(['\"]?https?://\|fopen\s*\(\s*\\\$" --include="*.php" .

# curl инициализация
grep -rn "curl_init\|curl_exec" --include="*.php" .

# SoapClient (SSRF через WSDL)
grep -rn "SoapClient\s*(" --include="*.php" .

# SimpleXML load (XXE + SSRF)
grep -rn "simplexml_load_file\|simplexml_load_string" --include="*.php" .
```

---

## 🟠 HIGH - XXE (XML External Entity)

```bash
# XML парсеры
grep -rn "simplexml_load" --include="*.php" .
grep -rn "DOMDocument" --include="*.php" .
grep -rn "XMLReader" --include="*.php" .
grep -rn "xml_parse" --include="*.php" .

# libxml_disable_entity_loader (должен быть TRUE для безопасности)
grep -rn "libxml_disable_entity_loader" --include="*.php" .

# LIBXML_NOENT (опасно!)
grep -rn "LIBXML_NOENT" --include="*.php" .
```

---

## 🟡 MEDIUM - Authentication/Authorization

```bash
# Слабое сравнение (type juggling)
grep -rPn "==\s*['\"]|['\"].*==" --include="*.php" . | grep -i "pass\|auth\|token\|key\|secret"

# strcmp (возвращает NULL при ошибке → == 0)
grep -rn "strcmp\s*(" --include="*.php" .

# Проверка сессии
grep -rn "\\\$_SESSION" --include="*.php" .

# HTTP Basic Auth
grep -rn "HTTP_AUTHORIZATION\|PHP_AUTH" --include="*.php" .

# Хардкод credentials
grep -rPn "(password|passwd|pwd|secret|api_key|apikey|token)\s*=\s*['\"][^'\"]+['\"]" --include="*.php" .
```

---

## 🟡 MEDIUM - Insecure Randomness

```bash
# Слабые генераторы случайных чисел
grep -rn "rand\s*(\|mt_rand\s*(\|srand\s*(\|mt_srand\s*(" --include="*.php" .

# uniqid (предсказуемо)
grep -rn "uniqid\s*(" --include="*.php" .

# Должно использоваться:
grep -rn "random_bytes\|random_int\|openssl_random_pseudo_bytes" --include="*.php" .
```

---

## 🟡 MEDIUM - Information Disclosure

```bash
# Вывод ошибок
grep -rn "error_reporting\|display_errors\|ini_set.*error" --include="*.php" .

# phpinfo()
grep -rn "phpinfo\s*(" --include="*.php" .

# var_dump/print_r в продакшене
grep -rn "var_dump\|print_r\|debug_print_backtrace" --include="*.php" .

# Комментарии с чувствительной информацией
grep -rPn "//.*TODO.*password|//.*FIXME.*secret|//.*HACK" --include="*.php" .
```

---

## 🟡 MEDIUM - File Upload

```bash
# Функции загрузки файлов
grep -rn "move_uploaded_file\s*(" --include="*.php" .
grep -rn "\\\$_FILES" --include="*.php" .

# Проверка типа файла (обходимая)
grep -rn "mime_content_type\|finfo_file\|getimagesize" --include="*.php" .

# Проверка расширения
grep -rPn "pathinfo.*PATHINFO_EXTENSION|\\.[a-z]+['\"]" --include="*.php" .
```

---

## 🟡 MEDIUM - Session Issues

```bash
# Фиксация сессии
grep -rn "session_id\s*(" --include="*.php" .
grep -rn "session_regenerate_id" --include="*.php" .

# Сессия в URL
grep -rn "SID\|session.use_trans_sid" --include="*.php" .

# Небезопасные cookie
grep -rn "setcookie\s*(" --include="*.php" .
grep -rn "session_set_cookie_params" --include="*.php" .
```

---

## 🟢 LOW - Miscellaneous

```bash
# Header injection
grep -rn "header\s*(" --include="*.php" . | grep "\$"

# mail() injection
grep -rn "mail\s*(" --include="*.php" .

# extract() (переменные injection)
grep -rn "extract\s*(" --include="*.php" .

# parse_str (без второго аргумента)
grep -rPn "parse_str\s*\([^,)]+\)" --include="*.php" .

# Deprecated функции
grep -rn "mysql_\|ereg\|eregi\|split\|spliti" --include="*.php" .
```

---

## 🎯 ROUNDCUBE SPECIFIC PATTERNS

```bash
# IMAP команды (injection)
grep -rn "imap_\|->conn->execute\|->imap->" --include="*.php" .

# Поиск в почте (IMAP search injection)
grep -rPn "SEARCH.*\\\$|imap_search.*\\\$" --include="*.php" .

# Attachment handling
grep -rn "attachment\|upload\|download" --include="*.php" .

# Template injection
grep -rPn "->parse\s*\(|\->assign\s*\(" --include="*.php" .

# Plugin hooks (custom code execution)
grep -rn "add_hook\|exec_hook" --include="*.php" .

# Encryption/Decryption
grep -rn "encrypt\|decrypt\|openssl_\|mcrypt_" --include="*.php" .

# JSON handling (type confusion)
grep -rn "json_decode\s*(" --include="*.php" .
```

---

## 📜 BATCH SCAN SCRIPTS

### Windows (PowerShell)
```powershell
# Сохрани как scan_roundcube.ps1
$patterns = @(
    "unserialize\s*\(",
    "eval\s*\(",
    "exec\s*\(",
    "system\s*\(",
    "shell_exec\s*\(",
    "passthru\s*\(",
    "include.*\\\$",
    "require.*\\\$",
    "file_get_contents.*\\\$_",
    "preg_replace.*\/e"
)

$path = "C:\Users\Admin\Desktop\Projects\RoundCube"
foreach ($pattern in $patterns) {
    Write-Host "`n=== Pattern: $pattern ===" -ForegroundColor Yellow
    Get-ChildItem -Path $path -Filter "*.php" -Recurse | 
        Select-String -Pattern $pattern |
        Select-Object Path, LineNumber, Line
}
```

### Linux/Bash
```bash
#!/bin/bash
# scan_php.sh

PATTERNS=(
    "unserialize\s*\("
    "eval\s*\("
    "exec\s*\("
    "system\s*\("
    "shell_exec\s*\("
    "preg_replace.*/e"
    "include.*\$"
    "require.*\$"
)

for pattern in "${PATTERNS[@]}"; do
    echo -e "\n=== Pattern: $pattern ==="
    grep -rPn "$pattern" --include="*.php" .
done
```

---

## 🎯 PRIORITY SCANNING ORDER

1. **FIRST** - Критические RCE векторы:
   - `unserialize()` 
   - `eval()`
   - Command execution functions
   - `preg_replace` с /e

2. **SECOND** - SQL Injection:
   - Прямые query с переменными
   - Динамический SQL

3. **THIRD** - File operations:
   - include/require с переменными
   - file_get_contents от юзера
   - File upload handling

4. **FOURTH** - Auth bypass:
   - Слабые сравнения
   - Session handling

5. **FIFTH** - XSS/SSRF:
   - Вывод без экранирования
   - URL функции с user input

---

## 📝 NOTES

- Roundcube использует свой ORM - ищи методы `->query()`, `->execute()` в классах
- Проверь плагины отдельно - они часто менее безопасны
- IMAP injection - специфика почтовых клиентов
- Attachment handling - часто есть path traversal
- Template engine - возможен SSTI

---

*Last updated: 2024-11-28*
*Target: Roundcube Webmail*

