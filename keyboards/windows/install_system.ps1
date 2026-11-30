# QÜERTY+6 — sistem hissəsi (ADMIN lazımdır): DLL-lərin köçürülməsi və reyestr qeydiyyatı.
# İşə salmaq (administrator PowerShell):  powershell -ExecutionPolicy Bypass -File install_system.ps1
# Sonra ADİ (admin olmayan) pəncərədə:      powershell -ExecutionPolicy Bypass -File install_user.ps1
# Geri qaytarmaq: uninstall_user.ps1, sonra uninstall_system.ps1 (admin).
#Requires -RunAsAdministrator
param(
    [string]$KLID = "a001042c",          # a0xx + 042c (Azərbaycan dili, Latın); xüsusi düzülüşlər üçün a0 prefiksi
    [string]$LayoutId = "00d6",          # bu kompüterdə boş olan Layout Id (yoxlanılır)
    [string]$LayoutText = "Azerbaijani QWERTY+6 (experimental)"
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$log = Join-Path $here "install_system.log"
Start-Transcript -Path $log -Force | Out-Null
try {
    $dll = "KBDAZQ6.dll"
    $base = "HKLM:\SYSTEM\CurrentControlSet\Control\Keyboard Layouts"
    $key = Join-Path $base $KLID

    # Toqquşma yoxlamaları: KLID başqa düzülüşə, Layout Id başqa açara məxsus olmamalıdır
    if (Test-Path $key) {
        $f = (Get-ItemProperty $key).'Layout File'
        if ($f -ne $dll) { throw "$KLID artıq başqa düzülüşə ($f) məxsusdur. Başqa -KLID seçin." }
    }
    $taken = Get-ChildItem $base | Where-Object { $_.PSChildName -ne $KLID } |
        Where-Object { (Get-ItemProperty $_.PSPath).'Layout Id' -eq $LayoutId }
    if ($taken) { throw "Layout Id $LayoutId artıq $($taken.PSChildName) tərəfindən istifadə olunur. Başqa -LayoutId seçin." }

    # 1) DLL-lər: 64-bit → System32, 32-bit proqramlar üçün WOW64 → SysWOW64
    Copy-Item (Join-Path $here "build\amd64\$dll") (Join-Path $env:windir "System32\$dll") -Force
    if (Test-Path (Join-Path $env:windir "SysWOW64")) {
        Copy-Item (Join-Path $here "build\wow64\$dll") (Join-Path $env:windir "SysWOW64\$dll") -Force
    }

    # 2) Reyestr
    New-Item -Path $key -Force | Out-Null
    New-ItemProperty -Path $key -Name "Layout File" -Value $dll -PropertyType String -Force | Out-Null
    New-ItemProperty -Path $key -Name "Layout Text" -Value $LayoutText -PropertyType String -Force | Out-Null
    New-ItemProperty -Path $key -Name "Layout Id" -Value $LayoutId -PropertyType String -Force | Out-Null

    Write-Output "OK: $dll köçürüldü, $KLID qeydiyyatdan keçdi (Layout Id $LayoutId)."
}
catch {
    Write-Output "XƏTA: $($_.Exception.Message)"
    exit 1
}
finally {
    Stop-Transcript | Out-Null
}
