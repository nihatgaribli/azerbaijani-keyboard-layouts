# QÜERTY+6-nı cari istifadəçinin dil siyahısından çıxarır (admin lazım deyil).
# install_user.ps1 Azərbaycan dilini özü əlavə etmişdisə, dil də silinir; əks halda yalnız QÜERTY+6.
param([string]$KLID = "a001042c")
$ErrorActionPreference = "Stop"
$tip = "042C:" + $KLID.ToUpper()
$state = Join-Path $env:LOCALAPPDATA "QWERTY6"
$added = Join-Path $state "added_language.txt"

# PowerShell 5.1: Get-WinUserLanguageList-in siyahısı boru ilə elementlərə bölünmür → foreach
function Find-Az($l) { foreach ($x in $l) { if ($x.LanguageTag -like "az-Latn*") { return $x } }; return $null }
$list = Get-WinUserLanguageList
$az = Find-Az $list
if ($az) {
    if (Test-Path $added) {
        [void]$list.Remove($az)
        Remove-Item $added
    }
    elseif ($az.InputMethodTips -contains $tip) {
        [void]$az.InputMethodTips.Remove($tip)
    }
    Set-WinUserLanguageList $list -Force
}
$after = Get-WinUserLanguageList   # əvvəl dəyişənə: yoxsa foreach siyahını bölmür
Write-Output ("OK: dil siyahısı → " + (@(foreach ($x in $after) { "$($x.LanguageTag) [$($x.InputMethodTips -join ', ')]" }) -join "; "))
