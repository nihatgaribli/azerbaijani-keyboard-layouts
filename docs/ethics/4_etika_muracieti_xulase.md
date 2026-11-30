# Etika komitəsinə müraciət: xülasə

*BDU Etika Komitəsinin rəsmi müraciət forması varsa, bu mətn onun bölmələrinə köçürülməlidir.*

| Bölmə | Məzmun |
|---|---|
| **Tədqiqatın adı** | Azərbaycan dili üçün klaviatura düzülüşünün yazı sürətinə təsiri |
| **Tədqiqatçı** | Nihat Garibli, BDU, [fakültə/kafedra, vəzifə] |
| **Elmi rəhbər / məsul şəxs** | [əgər tələb olunursa] |
| **Müddət** | [başlama tarixi] – [bitmə tarixi]; hər iştirakçı üçün 2–3 həftə (əsas tədqiqatda 7 sessiya, pilotda 3 sessiya). Ümumi məlumat toplama: pilot, 25 etibarlı iştirakçıdan sonra aralıq analiz, lazım olsa 40-a qədər davam; ən gec [tarix] |
| **Maliyyə** | Yoxdur [və ya mənbə] |

## 1. Məqsəd və əsaslandırma

Korpus əsaslı simulyasiya göstərir ki, adi Azərbaycan QÜERTY düzülüşündə 6 cüt hərf dəyişməsi eyni barmaqla ardıcıl basmaların payını 7,8%-dən 4,2%-ə endirir. Bu dəyişiklik ölçülmüş digraph xərcləri ilə orta interkey vaxtını 170,5 ms-dən 153,8 ms-ə qısaldır. Tədqiqat bu proqnozun real yazıda özünü göstərib-göstərmədiyini yoxlayır.

## 2. İştirakçılar

- Əsas tədqiqat: 25–40 etibarlı iştirakçı (BDU tələbələri). Dizayn iki mərhələli ardıcıldır: 25 etibarlı iştirakçıdan (sessiya 0 və 5) sonra aralıq analiz aparılır; effekt bu mərhələdə təsdiqlənməsə, 40 etibarlı iştirakçıya qədər davam edilir. Bundan əlavə, pilot: 5–8 nəfər (sessiya 0–2), eyni daxil olma şərtləri ilə; pilot sessiya 0-ın müddətini və seçim nisbətini ölçür.
- Yaş ≥ 18, on barmaqla (toxunma üsulu ilə) yazmalı və sessiya 0-da QÜERTY-Az-da ən azı 25 söz/dəq sürətə çatmalıdırlar. Bu şərtlər sessiya 0-da yoxlanılır; cavab verməyənlər sessiya 0-dan sonra tədqiqatdan çıxarılır, onların faylları analizə daxil edilmir.
- **İştirakçıların cəlbi:** elan, kurs qrupları və sosial şəbəkə vasitəsilə. Tədqiqatçının birbaşa dərs dediyi tələbələr cəlb edilmir, ya da cəlb edilərsə, qiymətləndirmə ilə heç bir əlaqə olmadığı açıq bildirilir. Bu, asılılıq münasibətinin təsirini aradan qaldırmaq üçündür.
- **Xaric olma şərtləri:** son 6 ayda əl, bilək və ya çiyin ağrısı və ya zədəsi; on barmaqla yazmamaq; əvvəllər alternativ düzülüşdə yazmış olmaq.

## 3. Prosedur

- 7 sessiya, universitet kompüter laboratoriyasında. Sessiya 0 ≤ 45 dəqiqə: razılıq, anket, 15 test cümləsi, sonra iki 1 dəqiqəlik fasilə ilə 25 baza cümləsi. Anket sessiyadan əvvəl onlayn da doldurula bilər. Sessiya 1–6 ≤ 30 dəqiqə. Sessiya 0-ın real müddəti pilotda ölçülür.
- Yazı testi tək bir HTML faylıdır, internet bağlantısı tələb etmir. Yalnız ekranda göstərilən cümlələri yazarkən düymə basmalarının vaxtı və düymə kodu qeydə alınır.
- Yeni düzülüş laboratoriya kompüterinə quraşdırılır, iştirakçının şəxsi cihazına toxunulmur.
- Ətraflı protokol: `docs/user_study_plan.md`.

## 4. Risklər və onların azaldılması

| Risk | Ehtimal | Tədbir |
|---|---|---|
| Əldə və ya biləkdə yorğunluq, narahatlıq | Aşağı | Sessiya 0 ≤ 45 dəq, digərləri ≤ 30 dəq; sessiya 0-da iki məcburi 1 dəqiqəlik fasilə; ağrı olanda dərhal dayandırma; zədə tarixçəsi olanlar xaric edilir |
| Yeni düzülüşün adi yazı vərdişinə müvəqqəti təsiri | Aşağı | Sessiyalar qısadır; sessiya 6-da adi düzülüşdə yazı ölçülür və iştirakçıya bildirilir |
| Məxfilik | Çox aşağı | Kodlaşdırma; ad və kod əlaqəsi ayrıca saxlanılır; şəxsi mətn yazılmır |
| Asılılıq münasibəti (tələbə və müəllim) | Aşağı | Bax: bölmə 2 |

## 5. Razılıq

Yazılı razılıq alınır: məlumat vərəqəsi (`1_melumat_vereqesi.md`) və razılıq forması (`2_raziliq_formasi.md`). Məlumatların açıq repozitoriyada paylaşılması üçün ayrıca, könüllü razılıq bəndi var.

## 6. Məlumatların idarə olunması

- Düymə logları JSON faylı şəklində saxlanılır və yalnız kodla işarələnir. Fayllar universitetin şifrəli diskində və ya tədqiqatçının şifrəli kompüterində saxlanılır.
- Ad ilə kod arasındakı əlaqə və razılıq formaları ayrıca, kilidli yerdə saxlanılır və tədqiqat bitdikdən sonra [müddət] ərzində məhv edilir.
- Anonim məlumatlar yalnız razılıq verən iştirakçılar üçün açıq repozitoriyada (məs. OSF) paylaşıla bilər.

## 7. Kompensasiya

[Məsələn, iştirak sertifikatı. Pul ödənişi nəzərdə tutulmur.]

## 8. Əlavələr

1. İştirakçı üçün məlumat vərəqəsi
2. Razılıq forması
3. İlkin anket
4. Tədqiqat protokolu (`docs/user_study_plan.md`)
5. Yazı testinin ekran görüntüləri (`docs/ethics/screenshots/`)
