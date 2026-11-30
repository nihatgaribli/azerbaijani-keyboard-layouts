# QÜERTY+6-nı sistemdən silir (ADMIN lazımdır). Əvvəlcə uninstall_user.ps1-i işə salın.
#Requires -RunAsAdministrator
param([string]$KLID = "a001042c")
$ErrorActionPreference = "Stop"
$key = "HKLM:\SYSTEM\CurrentControlSet\Control\Keyboard Layouts\$KLID"
if (Test-Path $key) {
    if ((Get-ItemProperty $key).'Layout File' -ne "KBDAZQ6.dll") { throw "$KLID QÜERTY+6 deyil — silinmir." }
    Remove-Item $key -Recurse -Force
}
foreach ($d in @("System32", "SysWOW64")) {
    $f = Join-Path $env:windir "$d\KBDAZQ6.dll"
    if (Test-Path $f) { Remove-Item $f -Force -ErrorAction SilentlyContinue }
}
Write-Output "OK: QÜERTY+6 sistemdən silindi (yenidən başlatdıqdan sonra DLL tam azad olur)."
