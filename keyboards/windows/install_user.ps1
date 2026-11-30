# QÜERTY+6 — istifadəçi hissəsi (admin LAZIM DEYİL): düzülüşü cari istifadəçinin dil siyahısına əlavə edir.
# Əvvəlcə install_system.ps1 (admin) işə salınmalıdır.
# Azərbaycan dili siyahıda yoxdursa, əlavə olunur (QÜERTY-Az "Azeri Latin" ilə birlikdə — test sessiyaları 0 və 6 üçün).
# Əvvəlki siyahı %LOCALAPPDATA%\QWERTY6\languages_before.json faylında saxlanılır (uninstall_user.ps1 üçün).
param([string]$KLID = "a001042c")
$ErrorActionPreference = "Stop"
$tip = "042C:" + $KLID.ToUpper()
$latin = "042C:0000042C"
$state = Join-Path $env:LOCALAPPDATA "QWERTY6"
New-Item -ItemType Directory -Force $state | Out-Null

if (-not (Test-Path "HKLM:\SYSTEM\CurrentControlSet\Control\Keyboard Layouts\$KLID")) {
    Write-Output "XƏTA: $KLID qeydiyyatda yoxdur. Əvvəlcə install_system.ps1-i administrator kimi işə salın."
    exit 1
}

# PowerShell 5.1: Get-WinUserLanguageList-in siyahısı boru ilə elementlərə bölünmür → foreach
function Find-Az($l) { foreach ($x in $l) { if ($x.LanguageTag -like "az-Latn*") { return $x } }; return $null }
$list = Get-WinUserLanguageList
if (-not (Test-Path (Join-Path $state "languages_before.json"))) {
    @(foreach ($x in $list) { [pscustomobject]@{ LanguageTag = $x.LanguageTag; InputMethodTips = @($x.InputMethodTips) } }) |
        ConvertTo-Json -Depth 3 | Set-Content (Join-Path $state "languages_before.json") -Encoding UTF8
}

$az = Find-Az $list
if (-not $az) {
    $list.Add("az-Latn-AZ")
    $az = Find-Az $list
    Set-Content (Join-Path $state "added_language.txt") $az.LanguageTag -Encoding UTF8
}
if ($az.InputMethodTips -notcontains $latin) { $az.InputMethodTips.Add($latin) }
if ($az.InputMethodTips -notcontains $tip) { $az.InputMethodTips.Add($tip) }
Set-WinUserLanguageList $list -Force

$now = Find-Az (Get-WinUserLanguageList)
Write-Output ("OK: {0} → {1}" -f $now.LanguageTag, ($now.InputMethodTips -join ", "))
Write-Output "Düzülüşlər arasında Win+Space ilə keçin."
