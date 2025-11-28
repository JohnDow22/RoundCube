# Roundcube PHP Vulnerability Scanner
# Usage: .\scan_vuln.ps1 [-Category <category>] [-Output <file>]

param(
    [string]$Category = "all",
    [string]$Output = "",
    [string]$Path = ".."
)

$ErrorActionPreference = "SilentlyContinue"

# Color output
function Write-Critical { param($msg) Write-Host $msg -ForegroundColor Red }
function Write-High { param($msg) Write-Host $msg -ForegroundColor Yellow }
function Write-Medium { param($msg) Write-Host $msg -ForegroundColor Cyan }
function Write-Info { param($msg) Write-Host $msg -ForegroundColor White }

# Pattern definitions
$patterns = @{
    # CRITICAL - RCE
    "rce" = @{
        "Severity" = "CRITICAL"
        "Name" = "Remote Code Execution"
        "Patterns" = @(
            @{ Name = "unserialize()"; Pattern = "unserialize\s*\(" }
            @{ Name = "eval()"; Pattern = "eval\s*\(" }
            @{ Name = "create_function()"; Pattern = "create_function\s*\(" }
            @{ Name = "assert()"; Pattern = "assert\s*\(" }
            @{ Name = "preg_replace /e"; Pattern = "preg_replace\s*\([^)]*\/[a-z]*e" }
        )
    }
    
    # CRITICAL - Command Injection
    "cmdi" = @{
        "Severity" = "CRITICAL"
        "Name" = "Command Injection"
        "Patterns" = @(
            @{ Name = "exec()"; Pattern = "exec\s*\(" }
            @{ Name = "system()"; Pattern = "system\s*\(" }
            @{ Name = "shell_exec()"; Pattern = "shell_exec\s*\(" }
            @{ Name = "passthru()"; Pattern = "passthru\s*\(" }
            @{ Name = "popen()"; Pattern = "popen\s*\(" }
            @{ Name = "proc_open()"; Pattern = "proc_open\s*\(" }
            @{ Name = "pcntl_exec()"; Pattern = "pcntl_exec\s*\(" }
            @{ Name = "backticks"; Pattern = "``.*\$" }
        )
    }
    
    # CRITICAL - SQL Injection
    "sqli" = @{
        "Severity" = "CRITICAL"
        "Name" = "SQL Injection"
        "Patterns" = @(
            @{ Name = "Direct query with var"; Pattern = "->query\s*\([^)]*\$" }
            @{ Name = "mysql_query"; Pattern = "mysql_query\s*\(" }
            @{ Name = "mysqli_query"; Pattern = "mysqli_query\s*\(" }
            @{ Name = "pg_query"; Pattern = "pg_query\s*\(" }
            @{ Name = "sprintf SQL"; Pattern = "sprintf\s*\([^)]*SELECT|INSERT|UPDATE|DELETE" }
        )
    }
    
    # HIGH - File Inclusion
    "lfi" = @{
        "Severity" = "HIGH"
        "Name" = "Local/Remote File Inclusion"
        "Patterns" = @(
            @{ Name = "include with var"; Pattern = "include\s*\([^)]*\$" }
            @{ Name = "include_once with var"; Pattern = "include_once\s*\([^)]*\$" }
            @{ Name = "require with var"; Pattern = "require\s*\([^)]*\$" }
            @{ Name = "require_once with var"; Pattern = "require_once\s*\([^)]*\$" }
        )
    }
    
    # HIGH - Path Traversal
    "path" = @{
        "Severity" = "HIGH"
        "Name" = "Path Traversal"
        "Patterns" = @(
            @{ Name = "file_get_contents"; Pattern = "file_get_contents\s*\([^)]*\$" }
            @{ Name = "file_put_contents"; Pattern = "file_put_contents\s*\([^)]*\$" }
            @{ Name = "fopen"; Pattern = "fopen\s*\([^)]*\$" }
            @{ Name = "readfile"; Pattern = "readfile\s*\([^)]*\$" }
            @{ Name = "unlink"; Pattern = "unlink\s*\(" }
            @{ Name = "copy"; Pattern = "copy\s*\(" }
            @{ Name = "rename"; Pattern = "rename\s*\(" }
        )
    }
    
    # HIGH - XXE
    "xxe" = @{
        "Severity" = "HIGH"
        "Name" = "XML External Entity"
        "Patterns" = @(
            @{ Name = "simplexml_load_file"; Pattern = "simplexml_load_file\s*\(" }
            @{ Name = "simplexml_load_string"; Pattern = "simplexml_load_string\s*\(" }
            @{ Name = "DOMDocument loadXML"; Pattern = "DOMDocument|loadXML" }
            @{ Name = "XMLReader"; Pattern = "XMLReader" }
            @{ Name = "LIBXML_NOENT"; Pattern = "LIBXML_NOENT" }
        )
    }
    
    # HIGH - SSRF
    "ssrf" = @{
        "Severity" = "HIGH"
        "Name" = "Server-Side Request Forgery"
        "Patterns" = @(
            @{ Name = "curl_init"; Pattern = "curl_init\s*\(" }
            @{ Name = "curl_exec"; Pattern = "curl_exec\s*\(" }
            @{ Name = "SoapClient"; Pattern = "SoapClient\s*\(" }
            @{ Name = "file_get_contents URL"; Pattern = "file_get_contents\s*\([^)]*http" }
        )
    }
    
    # MEDIUM - Auth
    "auth" = @{
        "Severity" = "MEDIUM"
        "Name" = "Authentication Issues"
        "Patterns" = @(
            @{ Name = "strcmp"; Pattern = "strcmp\s*\(" }
            @{ Name = "Loose comparison"; Pattern = "==\s*['""]|['""].*==" }
            @{ Name = "Hardcoded password"; Pattern = "(password|passwd|secret)\s*=\s*['""][^'""]+['""]" }
            @{ Name = "md5 hash"; Pattern = "md5\s*\(" }
            @{ Name = "sha1 hash"; Pattern = "sha1\s*\(" }
        )
    }
    
    # MEDIUM - XSS
    "xss" = @{
        "Severity" = "MEDIUM"
        "Name" = "Cross-Site Scripting"
        "Patterns" = @(
            @{ Name = "echo $_GET"; Pattern = "echo\s+\$_GET" }
            @{ Name = "echo $_POST"; Pattern = "echo\s+\$_POST" }
            @{ Name = "echo $_REQUEST"; Pattern = "echo\s+\$_REQUEST" }
            @{ Name = "print $_"; Pattern = "print\s+\$_" }
        )
    }
    
    # MEDIUM - Session
    "session" = @{
        "Severity" = "MEDIUM"
        "Name" = "Session Issues"
        "Patterns" = @(
            @{ Name = "session_id set"; Pattern = "session_id\s*\([^)]" }
            @{ Name = "setcookie"; Pattern = "setcookie\s*\(" }
            @{ Name = "SESSION"; Pattern = "\$_SESSION" }
        )
    }
    
    # MEDIUM - Upload
    "upload" = @{
        "Severity" = "MEDIUM"
        "Name" = "File Upload"
        "Patterns" = @(
            @{ Name = "move_uploaded_file"; Pattern = "move_uploaded_file\s*\(" }
            @{ Name = "$_FILES"; Pattern = "\$_FILES" }
            @{ Name = "getimagesize"; Pattern = "getimagesize\s*\(" }
        )
    }
    
    # LOW - Info Disclosure
    "info" = @{
        "Severity" = "LOW"
        "Name" = "Information Disclosure"
        "Patterns" = @(
            @{ Name = "phpinfo"; Pattern = "phpinfo\s*\(" }
            @{ Name = "var_dump"; Pattern = "var_dump\s*\(" }
            @{ Name = "print_r"; Pattern = "print_r\s*\(" }
            @{ Name = "debug_backtrace"; Pattern = "debug_backtrace\s*\(" }
        )
    }
    
    # LOW - Misc
    "misc" = @{
        "Severity" = "LOW"
        "Name" = "Miscellaneous"
        "Patterns" = @(
            @{ Name = "extract()"; Pattern = "extract\s*\(" }
            @{ Name = "parse_str()"; Pattern = "parse_str\s*\(" }
            @{ Name = "mail()"; Pattern = "mail\s*\(" }
            @{ Name = "header()"; Pattern = "header\s*\([^)]*\$" }
            @{ Name = "rand/mt_rand"; Pattern = "\bmt_rand\s*\(|\brand\s*\(" }
            @{ Name = "uniqid"; Pattern = "uniqid\s*\(" }
        )
    }
    
    # Roundcube specific
    "roundcube" = @{
        "Severity" = "HIGH"
        "Name" = "Roundcube Specific"
        "Patterns" = @(
            @{ Name = "IMAP execute"; Pattern = "->conn->execute|imap_" }
            @{ Name = "Plugin hooks"; Pattern = "add_hook|exec_hook" }
            @{ Name = "Template parse"; Pattern = "->parse\s*\(|->assign\s*\(" }
            @{ Name = "JSON decode"; Pattern = "json_decode\s*\(" }
            @{ Name = "Attachment"; Pattern = "attachment|rcube_attachment" }
        )
    }
}

# Results storage
$results = @()

function Scan-Pattern {
    param($PatternInfo, $Category)
    
    $files = Get-ChildItem -Path $Path -Filter "*.php" -Recurse -ErrorAction SilentlyContinue
    
    foreach ($file in $files) {
        # Skip test files and vendor
        if ($file.FullName -match "\\tests\\|\\vendor\\|\\node_modules\\") {
            continue
        }
        
        $content = Get-Content $file.FullName -Raw -ErrorAction SilentlyContinue
        if (-not $content) { continue }
        
        $lineNum = 0
        foreach ($line in (Get-Content $file.FullName -ErrorAction SilentlyContinue)) {
            $lineNum++
            if ($line -match $PatternInfo.Pattern) {
                $result = [PSCustomObject]@{
                    Category = $Category
                    Severity = $patterns[$Category].Severity
                    Pattern = $PatternInfo.Name
                    File = $file.FullName.Replace($Path, "").TrimStart("\")
                    Line = $lineNum
                    Code = $line.Trim().Substring(0, [Math]::Min(100, $line.Trim().Length))
                }
                $script:results += $result
                
                # Output immediately
                $prefix = switch ($patterns[$Category].Severity) {
                    "CRITICAL" { "🔴" }
                    "HIGH" { "🟠" }
                    "MEDIUM" { "🟡" }
                    "LOW" { "🟢" }
                }
                Write-Host "$prefix [$($patterns[$Category].Severity)] $($PatternInfo.Name)" -NoNewline
                Write-Host " - $($result.File):$lineNum" -ForegroundColor DarkGray
            }
        }
    }
}

# Main execution
Write-Host @"

 ____                      _            _          
|  _ \ ___  _   _ _ __   __| | ___ _   _| |__   ___ 
| |_) / _ \| | | | '_ \ / _` |/ __| | | | '_ \ / _ \
|  _ < (_) | |_| | | | | (_| | (__| |_| | |_) |  __/
|_| \_\___/ \__,_|_| |_|\__,_|\___|\__,_|_.__/ \___|
                                                    
   ___  _  _ ___   __   __     _         ___                          
  | _ \| || | _ \  \ \ / /  __| |_ __   / __| __ __ _ _ _  _ _  ___ _ _ 
  |  _/| __ |  _/   \ V / _|_| | ' \   \__ \/ _/ _` | ' \| ' \/ -_) '_|
  |_|  |_||_|_|      \_/ (_)___|_||_|  |___/\__\__,_|_||_|_||_\___|_|  
                                                                       
"@ -ForegroundColor Cyan

Write-Host "Target: $Path" -ForegroundColor Yellow
Write-Host "Category: $Category`n" -ForegroundColor Yellow

if ($Category -eq "all") {
    foreach ($cat in $patterns.Keys) {
        Write-Host "`n=== Scanning: $($patterns[$cat].Name) ($($patterns[$cat].Severity)) ===" -ForegroundColor Magenta
        foreach ($p in $patterns[$cat].Patterns) {
            Scan-Pattern -PatternInfo $p -Category $cat
        }
    }
} else {
    if ($patterns.ContainsKey($Category)) {
        Write-Host "`n=== Scanning: $($patterns[$Category].Name) ===" -ForegroundColor Magenta
        foreach ($p in $patterns[$Category].Patterns) {
            Scan-Pattern -PatternInfo $p -Category $Category
        }
    } else {
        Write-Host "Unknown category: $Category" -ForegroundColor Red
        Write-Host "Available: $($patterns.Keys -join ', ')"
        exit 1
    }
}

# Summary
Write-Host "`n`n========== SUMMARY ==========" -ForegroundColor Cyan

$critCount = ($results | Where-Object { $_.Severity -eq "CRITICAL" }).Count
$highCount = ($results | Where-Object { $_.Severity -eq "HIGH" }).Count
$medCount = ($results | Where-Object { $_.Severity -eq "MEDIUM" }).Count
$lowCount = ($results | Where-Object { $_.Severity -eq "LOW" }).Count

Write-Host "🔴 CRITICAL: $critCount" -ForegroundColor Red
Write-Host "🟠 HIGH: $highCount" -ForegroundColor Yellow
Write-Host "🟡 MEDIUM: $medCount" -ForegroundColor Cyan
Write-Host "🟢 LOW: $lowCount" -ForegroundColor Green
Write-Host "Total findings: $($results.Count)"

# Export if requested
if ($Output) {
    $results | Export-Csv -Path $Output -NoTypeInformation
    Write-Host "`nResults exported to: $Output" -ForegroundColor Green
}

# Return results for piping
return $results

