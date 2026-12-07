# QÜERTY+6 klaviatura düzülüşü (eksperimental)

> Bu, tədqiqat və simulyasiya namizədidir, tövsiyə olunan və ya standart düzülüş deyil. Onun real yazıda faydası hələ istifadəçi testi ilə yoxlanılmayıb.

Bu düzülüş adi Azərbaycan QÜERTY klaviaturasından yalnız **6 cüt hərf dəyişməsi** ilə fərqlənir:

`f↔n, a↔k, j↔ə, m↔ü, e↔y, h↔i`

Qalan hər şey adi Windows "Azerbaijani Latin" düzülüşü ilə eynidir: rəqəmlər, durğu işarələri, `AltGr+2 = @`, `AltGr+4 = ₼`.

```text
q m y r t e u h o p ö ğ
 k s d n g i ə a l ı j
  z x c v b f ü ç ş
```

- `i` düyməsi Shift ilə `İ`, `ı` düyməsi isə Shift ilə `I` verir, adi düzülüşdə olduğu kimi.
- Windows-da qısayollar hərfə bağlıdır: Ctrl+C üzərində `c` yazılmış düymədədir, Ctrl+A isə `a` hərfinin yeni yerindədir.

> Fayllar `make_keyboards.py` ilə avtomatik yaradılıb və hər üç platformanın öz alətləri ilə yoxlanılıb (03.11.2026):
>
> - **Windows:** Microsoft-un `kbdutool` 3.40 aləti (MSKLC 1.4) faylı xətasız yoxladı və 64-bit DLL-ə yığdı. Çıxan 3 xəbərdarlıq orijinal Microsoft KBDAZEL faylında da eynidir. DLL-in cədvəlləri oxunub yoxlanılıb (`tests/verify_kbd_dll.py`): 32 hərf, Shift, qısayol kodları (VK), rəqəmlər, `AltGr+2 = @`, `AltGr+4 = ₼` düzgündür.
> - **Linux:** `xkbcli` 1.7.0 + xkeyboard-config 2.41 faylı xətasız kompilyasiya etdi (`tests/verify_xkb_keymap.py`). 32 hərf QÜERTY+6-ya uyğundur, qalan 385 düymə `az(latin)` ilə eynidir.
> - **macOS:** Apple-ın TN2056 DTD sxeminə və qaydalarına uyğundur (`tests/validate_keylayout.py`).
>
> Windows faylı real Windows 11-ə quraşdırılıb və Notepad-da fiziki skan-kodlarla yazı testindən keçib (aşağıya bax). Linux və macOS faylları real sistemdə sınanmayıb. Problem görsəniz, xəbər verin.

## Windows 10/11

### A. Skriptlə (tövsiyə olunur, MSKLC lazım deyil)

Hazır DLL-lər `windows/build/` qovluğundadır: `amd64` və `wow64`. Onlar Microsoft-un `kbdutool` 3.40 aləti ilə yığılıb.

1. **Administrator** PowerShell-də:
   `powershell -ExecutionPolicy Bypass -File windows\install_system.ps1`
   Bu addım DLL-i System32 və SysWOW64 qovluqlarına köçürür və düzülüşü reyestrdə `a001042c` (Layout Id `00d6`) kimi qeydiyyatdan keçirir. Əgər bu nömrələr həmin kompüterdə artıq məşğuldursa, skript dayanır və xəbər verir.
2. **Adi** (admin olmayan) PowerShell-də, düzülüşdən istifadə edəcək hesabla:
   `powershell -ExecutionPolicy Bypass -File windows\install_user.ps1`
   Bu addım dil siyahısına Azərbaycan dilini iki düzülüşlə əlavə edir: Azeri Latin və QÜERTY+6.
3. Düzülüşlər arasında `Win+Space` ilə keçin.

**Silmək üçün:** əvvəlcə adi pəncərədə `uninstall_user.ps1`, sonra administrator pəncərəsində `uninstall_system.ps1`. Əgər Azərbaycan dilini skript özü əlavə etmişdisə, `uninstall_user.ps1` onu da silir.

Bu üsul 03.11.2026-da müəllifin kompüterində sınanıb (Windows 11). `tests/verify_installed_layout.py` Windows API-si ilə yoxlayıb: HKL `0xF0D6042C`, 32 hərf, Shift, qısayollar, rəqəmlər, `@` və `₼` düzgündür. Silib yenidən quraşdırma (gidiş-dönüş) da sınanıb.

**Real yazı testi:** `tests/verify_typing_notepad.py` Notepad-a fiziki düymə skan-kodları göndərir. Nəticədə cümlə düzgün yazıldı (`Ə İ I @ ₼` daxil), `Ctrl+A` və `Ctrl+C` hərfə bağlı işlədi. Laboratoriya kompüterində quraşdırmadan sonra eyni testi işə salmaq olar. Test zamanı (~30 s) klaviaturaya toxunmayın.

### B. MSKLC ilə (alternativ)

1. Microsoft Keyboard Layout Creator 1.4 (MSKLC) proqramını yükləyin. Pulsuzdur və Microsoft-un saytındadır.
2. MSKLC-də: **File → Load Source File…** → `windows/KBDAZQ6.klc`.
3. **Project → Validate Layout**. Xəbərdarlıq olsa, mətnini yazıb saxlayın.
4. **Project → Build DLL and Setup Package**. Yaranan qovluqda `setup.exe`-ni işə salın.
5. **Parametrlər → Vaxt və dil → Dil və region → Azərbaycan dili → Dil seçimləri → Klaviatura əlavə et** → "Azerbaijani QWERTY+6 (experimental)".
6. Düzülüşlər arasında `Win+Space` ilə keçin.

Silmək üçün: **Proqramlar → Quraşdırılmış proqramlar** → "Azerbaijani QWERTY+6".

## Linux (X11)

```bash
mkdir -p ~/.config/xkb/symbols
cp linux/az_qwerty6 ~/.config/xkb/symbols/
# yoxlama (libxkbcommon-tools):
xkbcli compile-keymap --include ~/.config/xkb --include-defaults --layout az_qwerty6 > /dev/null && echo OK
# aktivləşdirmək (X11 sessiyası):
setxkbmap -I"$HOME/.config/xkb" az_qwerty6 -print | xkbcomp -I"$HOME/.config/xkb" - "$DISPLAY"
# geri qaytarmaq:
setxkbmap az
```

Wayland (GNOME/KDE) sessiyalarında istifadəçi səviyyəsində düzülüş əlavə etmək masaüstündən asılıdır. Ən sadə yol sınaq zamanı X11 sessiyası seçməkdir.

## macOS

1. `macos/Azerbaijani-QWERTY6.keylayout` faylını `~/Library/Keyboard Layouts/` qovluğuna köçürün.
2. Sistemdən çıxıb yenidən daxil olun.
3. **System Settings → Keyboard → Input Sources → Edit… → +** → **Others** → "Azerbaijani QWERTY+6 (experimental)".

Option+2 `@`, Option+4 isə `₼` verir.

## Mənbələr

- Windows "Azerbaijani Latin" (KBDAZEL): kbdlayout.info-dan KLC ixracı. Fayl: `data/raw/KBDAZEL_kbdlayout.info.klc`, SHA-256 `5f96f0e6…dd7b966`.
- Linux: xkeyboard-config `symbols/az`, `latin` variantı. Fayl: `data/raw/xkb_symbols_az`, SHA-256 `d122e557…79153c8a`.
