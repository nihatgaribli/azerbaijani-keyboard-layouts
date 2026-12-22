# Azərbaycan klaviatura düzülüşü — məqalə layihəsi

> Bu fayl VS Code-dakı Codex üçün kontekstdir. Layihə qovluğunun kökünə `AGENTS.md` adı ilə qoy.
> **Bu, `CLAUDE.md`-nin nüsxəsidir (06.12.2026-da eyniləşdirilib). Əsas mənbə `CLAUDE.md`-dir; dəyişiklikləri orada edin və buraya köçürün.**
> Müəllif: Nihat Garibli (BDU, AI Researcher). Ünsiyyət dili: **Azərbaycan dili**.

## Məqsəd

Azərbaycan dili üçün klaviatura düzülüşlərini korpus əsaslı müqayisə edən məqalə:

- **QÜERTY-Az** — Windows "Azerbaijani Latin" (KBDAZEL); Windows-un Azərbaycan giriş profilinin əsas klaviaturası (Microsoft 2024). İstifadə statistikası yoxdur.
- **PÜŞUD** — Windows "Azerbaijani (Standard)" (KBDAZST). AMEA Kibernetika İnstitutunun alimləri hazırlayıb, yaradıcılardan biri Qorxmaz Əfəndiyevdir. O, Abbasov et al. (2009) məqaləsindəki "G. Afandiyev"dir (müəllif təsdiqləyib, 04.11.2026).
  - **2010:** Rabitə və İT Nazirliyinin kollegiyasının qərarı ilə standart kimi qəbul edilib, nömrəsi AZS 495-2010-dur (AzStand kataloqu 2023).
  - **Oktyabr 2013:** Windows 8.1-ə daxil edilib (Milli.az, 8.11.2013; Oxu.az, 29.10.2013).
  - Keçid məcburi olmayıb və praktikada tutmayıb.
  - Əvvəllər burada "2013-də standart" yazılmışdı. 2013 standartın qəbulu deyil, Windows-a daxil edilmə ilidir.
- **QÜERTY + 6 dəyişmə** — minimal dəyişiklikli təklifimiz.
- **Optimal (SA)** — model xərci ilə tapılmış ən yaxşı düzülüş (yuxarı sərhəd). 03.11.2026-da v2 ilə, 06.12.2026-da (təkrarsız korpus) v3 ilə əvəz olunub, bax 4-cü tapıntı.

Məqalənin hekayəsi (06.11.2026-dan, müəllifin seçimi — "B variantı"): mərkəzdə QÜERTY+6 və minimal dəyişiklik dayanır, PÜŞUD isə əsas müqayisə düzülüşüdür (neytral tonda). Başlıq (06.12.2026, 34-cü tapıntı; beşli rəyin "simulyasiya kimi təqdim et" tövsiyəsi, müəllif Claude-un tövsiyəsini qəbul etdi, geri qaytara bilər): *"A few letter swaps for the Azerbaijani keyboard: A corpus-based simulation of gains, relearning burden, and comparison with the national standard"* (07.12.2026, müəllifin seçimi: son paneldən sonra "6"-nı başlıqdan çıxarmaq, çünki heç bir meyar məhz 6-nı seçmir; QÜERTY+6 mətndə sınaq namizədi kimi qalır, highlight 1 "Six letter swaps" dəqiqlik üçün saxlanılıb). Əvvəlki başlıqlar: "Six letter swaps for the Azerbaijani keyboard: A corpus-based simulation study and comparison with the national standard" (06.12.2026), "Minimal-Change Revisions of the Azerbaijani Keyboard: Gains, Relearning Burden, and the National Standard" (21-ci tapıntı), "Six Swaps: A Minimal-Change Revision of the Azerbaijani QWERTY Keyboard" və "Six Swaps Beat a National Standard" (qarşıdurma kimi görünə bilərdi).

## Əsas tapıntılar (03.11.2026)

1. PÜŞUD-da **eyni barmaq bigram (SFB) 14,4%**-dir, QÜERTY-Az-da isə 7,7%, yəni təxminən 2 qat pisdir.
   - Ən böyük SFB-lər: `ar` 1,82%, `ən` 1,42%, `da` 1,35%, `mə` 1,15%, `ra` 0,89%, `rd` 0,70%.
   - Səbəb: a, r, d, u, t, k sol şəhadət barmağında; ə, n, m, b, e, q sağ şəhadət barmağındadır. Basmaların 30,2%-i sol şəhadətə, 28,0%-i sağ şəhadətə düşür, cəmi 58% (`results/finger_load.csv`).
   - Orijinal iş: Abbasov, Hajiyev, Afandiyev (2009), *Applied and Computational Mathematics* 8(1), 36–41; Hajiyev və Afandiyev (2009), *J. Automation and Information Sciences* 41(10), 65–70.
     - **Tam mətn (04.11.2026, müəllif tapdı):** `docs/sources/Abbasov_Hajiyev_Afandiyev_2009_ACM.pdf` (müəllif hüququ var, repoya əlavə edilmir). Bax 14-cü tapıntı.
     - Əvvəl yazılan "yalnız tək hərf tezliyi" və "dərc olunmuş təsvirlər eyni barmaq cütlərini qeyd etmir" iddiaları **səhv idi**: dizaynda K₂+K₃ (eyni barmaqla ardıcıl 2 və 3 basma) meyarı var.
     - Əfəndiyevin 2013-cü il müsahibəsində: "dilin qanunauyğunluqları, hərflərin rastgəlmə tezliyi, barmaqların aktivliyi".
2. QÜERTY-də cəmi **6 cüt dəyişmə** PÜŞUD-dan yaxşı nəticə verir: `f↔n, a↔k, j↔ə, m↔ü, e↔y, h↔i`.
   - Acgöz seçim top-600 bigramla da, bütün bigramlarla da eyni 12 dəyişməni eyni ardıcıllıqla verir.
3. Nəticə **3 korpusda** təsdiqlənib (kitab, sosial şərh, Vikipediya). Düzülüşlər yalnız kitab korpusunda qurulub, şərh və Vikipediya test korpusudur.
   - Xərc sıralaması hər üç korpusda eynidir: Optimal < QÜERTY+6 < PÜŞUD < QÜERTY-Az.
   - SFB sıralaması da eynidir: Optimal < QÜERTY+6 < QÜERTY-Az < PÜŞUD.
   - Dürüst qeyd: hər üç korpusda PÜŞUD-un orta sıra payı QÜERTY+6-dan bir qədər yüksək, çeçələ yükü isə aşağıdır. Bu fərqlər statistik cəhətdən əhəmiyyətlidir (orta sıra 0,8–1,2, çeçələ 3,4–5,6 faiz bəndi). QÜERTY+6 SFB, alternasiya, sıra sıçrayışı və xərcdə üstündür.
4. **Köhnə Optimal (v1) optimum deyildi** (`sa_model.py`). v1 `kbd_eval.anneal` ilə tapılmışdı (4 seed × 60k, top-600). Onun model xərci 1,18198-dir və sadə 2-opt onu 1,15896-ya endirir (təkrarsız korpusda: 1,18117 → 1,15872), yəni lokal optimum da deyil.
   - Yeni axtarış: SA 16 seed × 5 mln iterasiya + 2-opt, bütün bigramlarla. Tapılan ən yaxşı nəticə v2 = 1,15725 idi (təkrarlı korpus). **06.12.2026:** təkrarsız kitab korpusunda eyni axtarış **v3 = 1,15511** tapdı (SA 2/16, ILS 14/16; v2-dən fərq: e↔ü, a↔ə). Məqalədə Optimal = v3.
   - Yoxlama: müstəqil ILS axtarışının 16 təsadüfi başlanğıcından 14-ü eyni düzülüşə gəlir, ondan aşağı nəticə tapılmayıb. Qlobal optimum sübut olunmur, "tapılmış ən yaxşı" kimi təqdim edilməlidir.
   - v1 → v2 fərqi: kitab 1,182 → 1,157, şərh 1,237 → 1,233, viki 1,191 → 1,166. v3 (06.12.2026, təkrarsız korpus): kitab 1,155, şərh 1,243, viki 1,169. Bütün nəticələr v3 ilə yenidən hesablanıb.
5. **Cəza çəkilərinə həssaslıq** (`sensitivity.py`): SFB ∈ {1,3,5}, same-hand ∈ {0; 0,3; 0,6}, row-jump ∈ {0; 1,5; 3}, cəmi 27 kombinasiya.
   - Hər üç korpusda **27/27** halda (təkrarsız korpusda da) tam sıralama dəyişmir: Optimal < QÜERTY+6 < PÜŞUD < QÜERTY-Az.
   - PÜŞUD − QÜERTY+6 xərc fərqi 0,050 ilə 0,666 arasındadır. Ən kiçik fərq SFB=1, SH=0, RJ=0 olanda alınır.
6. **Ölçülmüş digraph xərcləri** (İşeri–Ekşioğlu 2015, Table 6; `measured_cost.py`) ilə də sıralama 3 korpusda və 2 variantda eynidir. Orta interkey vaxtı (kitab / şərh / viki, ms):
   - QÜERTY-Az: 170,4 / 170,0 / 169,6
   - PÜŞUD: 161,6 / 162,5 / 162,1
   - QÜERTY+6: 153,8 / 155,4 / 154,0
   - Optimal (model, v3): 146,8 / 148,0 / 147,6

   QÜERTY+6 PÜŞUD-dan 7,1–8,1 ms sürətlidir (95% CI sıfırı əhatə etmir). 6 dəyişmə QÜERTY-Az → Optimal (model) fərqinin 70,3 / 66,3 / 70,9%-ni bağlayır. Müqayisə üçün Türk düzülüşləri (İşeri–Ekşioğlu): Q 170, F 149, I 141 ms.
7. **k dəyişmə əyrisi** (`kcurve.py`; dəyişmələr kitabda seçilib, şərh və viki test korpusudur). Ardıcıllıq: f↔n, a↔k, j↔ə, m↔ü, e↔y, h↔i, g↔r, h↔o, f↔ö, g↔t, e↔j, b↔v.
   - **Xərcdə PÜŞUD-u keçmək üçün 3 dəyişmə kifayətdir** (şərhdə 2). Ölçülmüş xərclə də 3 dəyişmə kifayətdir.
   - 6 dəyişmə QÜERTY-Az → Optimal (v3) fərqinin **74,6 / 70,9 / 73,1%**-ni bağlayır (model xərci).
   - Kəskin "dirsək" nöqtəsi yoxdur, qazanc hər addımda tədricən azalır.
   - SFB monoton azalmır: `j↔ə` dəyişməsi SFB-ni 4,36-dan 7,80%-ə qaldırır.
   - Ölçülmüş xərclə ən aşağı nöqtə hər korpusda k=11-dədir (təkrarsız korpus; əvvəl kitab və vikidə k=10, şərhdə k=9 idi). 12-ci dəyişmə xərci yenidən qaldırır, k=12 hər korpusda k=10-dan pisdir. Bu, 6 dəyişmədə dayanmağın xeyrinə arqumentdir.
8. **Bootstrap 95% CI** (`bootstrap.py`, 2000 təkrar; vahid: cümlə / şərh / məqalə). Korpus daxilində intervallar çox dardır: SFB ±0,01–0,07 faiz bəndi, xərc ±0,001–0,004. Cütləşmiş fərqlərin hamısı əhəmiyyətlidir. Ən kiçiyi kitabda QÜERTY+6 ilə PÜŞUD-un sol əl payıdır (fərq −0,05, CI [−0,10; −0,01]), praktik baxımdan əhəmiyyətsizdir. Təkrarlar silinməzdən əvvəl bu fərq 0,00 idi (CI [−0,04; 0,04]) və yeganə istisna idi; bunu `tests/check_paper_numbers.py` tapmışdı.
   - Korpuslar arasındakı fərq (məsələn, QÜERTY+6 SFB: 4,17 / 4,31 / 4,69) CI-dən çox böyükdür, yəni əsas dəyişkənlik mətn növündən gəlir.
9. **SA ölçülmüş xərclə** (`sa_measured.py`; kitab korpusu, 8 seed × 1 mln + 2-opt). Yuxarı sərhəd: **142,77 / 143,88 / 143,67 ms** (kitab / şərh / viki).
   - Axtarış yığılır: SA-nın 8 seed-indən 6-sı, ILS-in 16 təsadüfi başlanğıcının hamısı (16/16) eyni düzülüşə gəlir.
   - QÜERTY+6 bu sərhədə qədər olan fərqin 60,2 / 55,9 / 60,2%-ni bağlayır.
   - Model Optimal-ı (v3) ölçülmüş xərclə 146,8 ms alır, yəni ikinci yerdədir. Ölçülmüş Optimal isə model xərci ilə 1,296 alır. Deməli, iki xərc modeli hansı düzülüşün yaxşı olduğu barədə razılaşır.
   - Ölçülmüş Optimal-ın yükləri: çeçələ 9,74%, sol əl 48,1%, alternasiya 81,4%, SFB 2,90%.
10. **Acgöz dəyişmələr ölçülmüş xərclə** fərqli seçim verir: a↔l, k↔ə, f↔r, ü↔ş, j↔k, e↔ğ. Bizim 6 dəyişmə ilə ortaq heç bir dəyişmə yoxdur (0/6).
    - Bu "ölçülmüş QÜERTY+6" ölçülmüş xərcdə daha yaxşıdır: kitabda 150,3 ms, bizim QÜERTY+6 isə 153,8 ms.
    - Amma model xərcində zəifdir: 1,779 / 1,887 / 1,804, PÜŞUD-un 1,801 / 1,914 / 1,779 nəticəsinə qarşı. Vikipediyada PÜŞUD-a uduzur, sıra sıçrayışı 7,9%, orta sıra cəmi 50%-dir.
    - **Bizim QÜERTY+6 isə hər iki xərc modelində və hər üç korpusda PÜŞUD-u keçir.** Ən yaxşı 6 (A) və ən yaxşı 6 (B) da keçir (12-ci tapıntı), yəni bu dayanıqlıq QÜERTY+6-ya xas deyil. Kövrək olan B ilə acgöz seçimdir. (Əvvəl "yeganə" yazılmışdı, səhv idi; simulyasiya edilmiş rəy tapdı.)
11. **Bigram sinifləri** (`results/bigram_classes.csv`):
    - A sinfi: QÜERTY-Az-da SFB olub QÜERTY+6-da olmayan bigramlar. 62 bigram, kitab mətninin 5,72%-i (`ki, un, aq, qa, ik, nu`).
    - B sinfi: QÜERTY+6-da yeni SFB olan bigramlar. 60 bigram, mətnin 2,21%-i (`ha, ah, fə, fi`).
    - Fərq 3,51 faiz bəndidir, bu da SFB-nin 7,68-dən 4,17%-ə düşməsinə bərabərdir. İstifadəçi testində mexanizm testi bu siniflər üzərində qurulub.
12. **Acgöz seçim nə qədər yaxşıdır?** (`kswap_optimal.py`, kitab korpusu). QÜERTY-Az-dan ən çox k dəyişmə (Cayley məsafəsi ≤ k) ilə alınan ən yaxşı düzülüş axtarılıb.
   - Üsul: k ≤ 3 üçün dəqiq tam sayma (17 954 456 düzülüş), k = 1…12 üçün dəyişmə siyahısı üzərində ILS (16 iş × 150; iş 0 acgöz həldən başlayır). ILS k ≤ 3-də dəqiq optimumu 16/16 tapır. Əvvəlki cəhd (məsafə məhdudiyyətli SA) yığılmadı və atıldı.
   - **Model A:** acgöz k ≤ 3-də dəqiq optimaldır, k=4-də tapılan ən yaxşı ilə eynidir (16/16). k=6-da acgöz 1,44456, ən yaxşı 1,43058: acgöz ən yaxşı qazancın **98,4%**-ni alır. k = 1…12 üzrə ən az 95,4%.
   - **Model B:** acgöz qazancın ən az 93,7%-ni alır.
   - **Ən yaxşı 6 (A):** f↔n, a↔k, e↔m, h↔ə, i↔j, y↔ü (13/16 iş). Bizim 6 dəyişmə ilə eyni 12 hərfi oynadır, fərq yalnız cütləşmədədir.
     - 3 korpusda A xərci 1–5% aşağıdır, SFB 3,52 (bizdə 4,17).
     - B xərci kitabda praktik olaraq eynidir (153,861 və QÜERTY+6-da 153,815 ms; təkrarlı korpusda 153,8247 və 153,8204 idi), şərh və vikidə 0,5–1,2 ms yaxşıdır.
     - Sıra sıçrayışı bir az pisdir (1,79 və 1,66).
     - Ən yaxşı 6 (B) isə A xərcində pisdir (1,74), sıçrayış 8%-dir.
   - **Ən yaxşı düzülüşlər iç-içə deyil:** ən yaxşı 3-də j↔ə var, ən yaxşı 6-da yoxdur. Acgöz düzülüşlər isə iç-içədir, ona görə QÜERTY+3 → QÜERTY+6 keçidində öyrənilmiş dəyişmə geri qaytarılmır.
   - **Qərar (müəllif, 03.11.2026):** QÜERTY+6 təklif kimi qalır, ən yaxşı 6 məqalədə müqayisə kimi verilir (draft §4.7, Table 4; LaTeX `tab:kswap`).
13. **Model qeyri-müəyyənliyi və rəyçi qeydləri** (`robustness.py`; simulyasiya edilmiş rəy: `docs/review/simulated_review_2026-11-03.md`).
   - **B modeli.** Table 6-ya log-normal səs-küy: σ=0,10 olanda tam sıralama 1000/1000 qorunur, 3 korpusda. σ=0,20 olanda QÜERTY+6 < PÜŞUD 97,7–99,4%, tam sıralama 93,0–93,8%.
   - **A modeli.** Baza səyə səs-küy: σ=0,5 olanda tam sıralama 100%. σ=1,0 olanda QÜERTY+6 < PÜŞUD 99,9–100%.
   - **İki model arasında uyğunluq ortadır:** Spearman ρ = 0,55–0,69 (kitab; 496 tək dəyişmə, 2000 düzülüş 6 təsadüfi dəyişmə ilə, 2000 təsadüfi permutasiya). Bu dörd düzülüşün sıralamasında razılaşırlar, ümumilikdə yox. Əvvəl "modellər razılaşır" deyilirdi, bu ifadə yumşaldıldı.
   - **Yerini dəyişən 12 hərf basmaların 52,16%-ini təşkil edir** (şərh 51,34, viki 52,15%), PÜŞUD-da isə 95,88%. Onların arasında a, ə, i var. "6 dəyişmə" kiçik görünür, amma öyrənmə yükü kiçik deyil. Bu, indi məqalədə yazılıb, interferensiya məhdudiyyəti də əlavə edilib.
   - QÜERTY+6 PÜŞUD-dan 4,4–5,0% sürətlidir (B modeli).
   - Yeni istinadlar: Feit et al. 2021 (AZERTY amélioré, CACM 64(2)), Bi, Smith, Zhai 2010 (Quasi-QWERTY, CHI), Carpalx (Krzywinski). Crossref ilə yoxlanılıb, tam mətnləri oxunmayıb.

14. **PÜŞUD-un orijinal dizaynı** (Abbasov, Hajiyev, Afandiyev 2009, tam mətn; `pusud_original.py`).
   - Metod: tək hərf, hərf cütü və üçlük tezlikləri (~400 min hərf); baza model ("samitlər həmişə saitlərin ətrafında"); KS testi ilə 14 klaster; klaster sərhədlərində dəyişmə ilə ~500 variant; 120 min hərflik mətndə simulyasiya. Meyarlar: T = Σ vᵢmᵢ → min və **K₂ + K₃ → min** (eyni barmaqla ardıcıl 2 və 3 basma). QWERTY-yə qarşı ~14,5% qazanc iddia olunub.
   - Fig. 1-dəki düzülüş hərf-hərf KBDAZST ilə eynidir (`assert`). Amma orijinalda boşluq 3 hissəyə bölünür: sol və sağ hissə "lər" və "lar" yazır. Windows-da bu düymələr yoxdur.
   - **Mexanizm:** PÜŞUD SFB-lərinin 85,6% (kitab) / 87,4% (şərh) / 85,2% (viki)-i sait–samit cütləridir. Baza model qaydası tezlik cütlərini eyni şəhadət barmağına yığıb, K₂+K₃ isə yalnız bu modelin ~500 variantı arasında seçib.
   - **lər/lar düymələri ilə** (kitab: hərflərin 4,40%-i baş barmaqla): PÜŞUD SFB 14,20%, xərc A 1,832, B 162,0 ms; düymələrsiz QÜERTY+6: 4,17%, 1,445, 153,8 ms. 3 korpusda eyni. Düymələri bütün düzülüşlərə versək də sıralama dəyişmir. Məhdudiyyət: 3 hərfin bir basma ilə yığılmasından gələn qazanc hesablanmır.
   - Ölçülmüş xərclə PÜŞUD-un QÜERTY-Az-a qarşı qazancı 5,2%-dir (iddia: 14,5%).
   - Məqalənin hekayəsi dəyişdi: "bigramlara baxmayıblar" yox, "baxıblar, amma baza model tezlik cütlərini eyni barmağa yığıb, dar axtarış bunu düzəldə bilməyib".

15. **Öyrənmə yükü və eyni əl alternativi** (`learning_burden.py`, 06.11.2026).
   - QÜERTY+6-nın 4 dəyişməsi (f↔n, a↔k, m↔ü, e↔y) hərfi o biri ələ keçirir: basmaların 31,53%-i o biri ələ, orta yerdəyişmə 4,24 düymə. PÜŞUD: 21,41% və 2,89; Optimal (v3): 53,79% və 4,19.
   - **Eyni əl +6** (acgöz, yalnız eyni əl daxilində dəyişmə; kitab, top-600, xərc A): j↔n, k↔ə, f↔r, a↔d, u↔ç, g↔t. O biri ələ 0%, yerdəyişmə 1,93 düymə, eyni barmaqda qalan 19,20%.
   - Kitab: SFB 3,50, orta sıra 59,76, alternasiya 50,26 (dəyişə bilməz), çeçələ 16,71, xərc A 1,5274, B 159,34 ms. Şərh / viki: A 1,6102 / 1,5064, B 160,43 / 159,12.
   - PÜŞUD-u hər korpusda A və B üzrə keçir, 27/27 çəkidə və B′-də də. Amma B fərqi kiçikdir (2,0–3,0 ms): B səs-küyü σ=0,1 → 86,9–95,0%, σ=0,2 → 69,9–80,7% (`samehand_robustness.csv`). QÜERTY+6 daha dayanıqlıdır.
   - **Qərar (06.11.2026):** QÜERTY+6 əsas təklif qalır, eyni əl +6 daha asan öyrənilən alternativ kimi verilir (draft §4.4, Table 3, Appendix B; LaTeX `tab:burden`, `fig:tradeoff`).

### Nəticə cədvəli (06.12.2026, təkrarsız korpuslar, `analysis.py` → `results/metrics_wide.csv`; Optimal = v3; Azərbaycan kiçik hərf qaydası)

| Metrika (korpus) | QÜERTY-Az | PÜŞUD | QÜERTY+6 | Optimal |
|---|---|---|---|---|
| Orta sıra % (kitab) | 43,80 | 59,68 | 58,88 | 68,02 |
| Orta sıra % (şərh) | 40,85 | 55,21 | 54,32 | 64,36 |
| Orta sıra % (viki) | 43,29 | 60,07 | 58,85 | 67,54 |
| Yuxarı sıra % (kitab) | 35,10 | 25,64 | 28,91 | 18,99 |
| Yuxarı sıra % (şərh) | 37,55 | 28,34 | 33,20 | 21,79 |
| Yuxarı sıra % (viki) | 36,25 | 24,76 | 29,33 | 19,53 |
| Aşağı sıra % (kitab) | 21,10 | 14,68 | 12,21 | 12,99 |
| Aşağı sıra % (şərh) | 21,60 | 16,45 | 12,48 | 13,85 |
| Aşağı sıra % (viki) | 20,46 | 15,17 | 11,82 | 12,93 |
| Sol əl % (kitab) | 43,70 | 45,34 | 45,29 | 49,61 |
| Sol əl % (şərh) | 46,33 | 44,44 | 46,21 | 48,57 |
| Sol əl % (viki) | 44,18 | 46,15 | 45,02 | 49,91 |
| Çeçələ barmaqlar % (kitab) | 29,14 | 5,81 | 11,37 | 13,92 |
| Çeçələ barmaqlar % (şərh) | 25,94 | 6,98 | 10,34 | 14,64 |
| Çeçələ barmaqlar % (viki) | 27,56 | 5,59 | 10,61 | 13,73 |
| SFB % (kitab) | 7,68 | 14,42 | 4,17 | 1,11 |
| SFB % (şərh) | 8,24 | 14,52 | 4,31 | 1,25 |
| SFB % (viki) | 7,72 | 14,12 | 4,68 | 1,32 |
| Əl alternasiyası % (kitab) | 50,26 | 52,30 | 72,79 | 80,15 |
| Əl alternasiyası % (şərh) | 50,38 | 51,35 | 73,26 | 80,72 |
| Əl alternasiyası % (viki) | 50,51 | 53,09 | 71,79 | 78,89 |
| Sıra sıçrayışı % (kitab) | 9,39 | 3,32 | 1,66 | 0,55 |
| Sıra sıçrayışı % (şərh) | 9,55 | 4,14 | 2,10 | 0,93 |
| Sıra sıçrayışı % (viki) | 9,60 | 3,19 | 1,96 | 0,78 |
| Xərc (kitab) | 2,29 | 1,80 | 1,44 | 1,16 |
| Xərc (şərh) | 2,29 | 1,91 | 1,55 | 1,24 |
| Xərc (viki) | 2,27 | 1,78 | 1,47 | 1,17 |

Qeyd: `ə`-nin payı kitabda 9,93%, Vikipediyada 8,96%, sosial şərhlərdə isə 7,56%-dir (`results/corpus_stats.csv`). İnsanlar qeyri-rəsmi yazıda xüsusi hərfləri buraxırlar, bu da məqalədə müzakirə üçün maraqlı bir mövzudur.

### Rəylərdən sonrakı əlavələr (06.11–06.12.2026; 16–37-ci tapıntılar)

16. **Məqalənin çərçivəsi (B variantı, müəllifin seçimi):** başlıq "Six Swaps: A Minimal-Change Revision of the Azerbaijani QWERTY Keyboard"; draft v0.3. İki xarici rəyin tövsiyələri tətbiq olunub: annotasiya ≤ 250 söz (244), B üçün yalnız B-optimumuna qədər fərq (60,2 / 55,9 / 60,2%), dairəvilik paraqrafı (§3.7), Yılmaz–Çiçək fərqi, David (1985), istinadlar əlifba sırası ilə, Table 2 tam (k = 1…12), MacKenzie–Soukoreff mətndə istinad edilir.
17. **Trigram metrikləri** (`trigram_metrics.py`): QÜERTY+6-da SFS ən yüksəkdir (kitab 15,29%; QÜERTY-Az 8,70, PÜŞUD 12,07), redirect isə 14,90 → 5,36%. SFS cəzası (w = 0,25/0,5/1 × SFB cəzası) ilə də QÜERTY+6 < PÜŞUD hər korpusda.
18. **Pareto cəbhəsi** (`pareto.py`, C + λ·R, R = yerini dəyişən basma payı): QÜERTY+6 cəbhədə deyil. Eyni R-də cəbhə: A 1,3457 (R 49,75%, 17 hərf), B 147,58 ms (R 45,80%, 13 hərf). Yəni basma payı ilə ölçəndə daha çox, amma nadir hərfləri dəyişmək səmərəlidir; dəyişmə sayı ilə ölçəndə QÜERTY+6 ən yaxşıya yaxındır.
19. **Xərc modeli C** (`dhakal_cost.py`, 136M Keystrokes, Dhakal et al. 2018; 77 323 iştirakçı, 30 583 684 cüt; lisenziya: qeyri-kommersiya, istinadla; repoya daxil edilmir).
   - Xam C: QÜERTY+6 ilə PÜŞUD yaxındır (kitab 185,14 / 182,90; şərh 184,09 / 184,69; viki 182,62 / 182,08). 369/1024 xana < 100 müşahidə, modellə doldurulur; QÜERTY+6 bigramlarının 28,22%-i doldurulmuş xanalara düşür. 5 doldurma qaydası × 3 korpus: QÜERTY+6 15-in 13-də qabaqdadır. Strata (modelsiz) yoxlaması xam C ilə razılaşır.
   - İngilis məşqi: cüt 10 dəfə tez-tez → IKI × 0,824 [0,809; 0,840]. Məşqdən təmizlənmiş C-də sıralama A/B ilə eynidir, QÜERTY+6 PÜŞUD-dan 7,9–9,0 ms sürətlidir. Təmizləmə nəticəni gördükdən sonra əlavə olunub (məqalədə açıq yazılıb).
   - Eyni əl +6 C-də PÜŞUD-u keçmir (xam və əsas təmizlənmiş versiyada). Uyğunluq zəifdir: ρ(C, A) 0,28–0,49, ρ(C, B) 0,47–0,53.
20. **Güc simulyasiyası** (`power_sim.py`; küy 0,55 136M datasından, τ = 0,1): β = 0,15 → n = 25 güc 0,97, n = 6 (pilot) 0,35; β = 0,08 → n = 25 güc 0,67. 136M-də SFB xam medianda 43% yavaş, reqressiyada "eyni barmaq" əlavəsi 7%. Pilot planı: `docs/user_study_plan.md` §6a.

21. **Üçüncü rəy (06.11.2026):** başlıq dəyişdi: "Minimal-Change Revisions of the Azerbaijani Keyboard: Gains, Relearning Burden, and the National Standard" (rəyin təklifi; müəllif geri qaytara bilər). Draft v0.4. Annotasiyaya SFS (8,7 → 15,2%) və "post hoc adjustment" əlavə olundu.
22. **Ölçülmüş skipgram vaxtı** (`dhakal_cost.py` → `skipgram_c.csv`; 21 248 220 a·x·c üçlüyü): eyni barmaq skipgramları yavaş deyil — median 286 ms, digərləri 303 ms; düymə və həndəsə nəzərə alınanda əmsal 0,962 (log n ilə 0,979). Yəni QÜERTY+6-nın yüksək SFS-i vaxt baxımından cərimə gətirmir (rahatlıq ölçülməyib).
23. **Pareto ədaləti** (`pareto.py` → `pareto_eval.csv`): cəbhə A nöqtəsi (17 hərf, **15 dəyişmə**, R 49,6%) QÜERTY+6-dan A, B (1,2–2,3 ms) və xam C-də (4,9–6,6 ms) hər korpusda yaxşıdır, təmizlənmiş C-də 0,4–1,3 ms pisdir. Cəbhə B nöqtəsi (13 hərf, 12 dəyişmə) və acgöz B +6 A-da QÜERTY+6-dan pisdir — B-yə uyğunlaşıblar. **Açıq sual (müəllif):** təklif QÜERTY+6 olaraq qalsın, yoxsa cəbhə A düzülüşü də alternativ kimi verilsin?
24. **Model əsaslı güc** (`power_sim.py` → `power_model_pred.csv`, `power_model_sim.csv`): təmizlənmiş C ilə H1 kontrastının proqnozu Δ = −0,101 (xam C −0,311, B −0,223); simulyasiyada n = 25 üçün d_z −0,84…−0,91, güc 0,97–0,99; pilot (n = 6) 0,38–0,47.

25. **Dördüncü rəy (06.11.2026):** müəllif QÜERTY+6-nı təklif olaraq saxladı. Əsas arqument: cəbhə A-nın üstünlüyü yalnız bərabər məşqi təsvir edən təmizlənmiş C-də yox olur, üstəlik 17 düymə interferensiya və etiketləmə deməkdir. Cəbhə A müqayisə kimi qalır, A, B və xam C-dəki üstünlüyü açıq yazılıb.
26. **Ən kiçik maraqlı effekt** (`power_sim.py` → `power_min_effect.csv`): müşahidə olunan Δ = −0,05 üçün n = 25 ilə güc 0,35–0,37, n = 40 ilə 0,47–0,53. 0,80 güc üçün n ≈ 71. n = 25 ilə MDE |Δ| ≈ 0,087. Test proqnozlaşdırılan effekt üçün yetərlidir, ən kiçik maraqlı effekt üçün yox. Bu, ön qeydiyyatda və planda yazılıb.
27. **SFS izahı:** QÜERTY+6-nın SFS-lərinin 86,08%-ində orta hərf o biri əldədir (QÜERTY-Az 52,68%). Beşinci rəy: orta düymənin əli nəzarətə alınanda eyni barmaq əmsalı ~1-dir (0.968; yalnız orta o biri əldə 0.987, yalnız orta eyni əldə 0.947), sürət orta düymənin o biri əldə olmasından gəlir (əmsal 0.928). Xərc A cəzası "konservativ ssenari" kimi qalır.
28. **Beşinci rəy (06.11.2026):** (1) pilotdan sonra n yalnız Δ-nın iştirakçılar arası SD-si və səhvlər səbəbindən itən sözlərin payı ilə seçilir, pilotun effekt ölçüsü ilə yox (plan §6a, ön qeydiyyat) [31-ci tapıntı ilə əvəz olunub: n ardıcıl dizaynla müəyyəndir — aralıq 25, yekun 40; pilot sessiya 0-ın müddətini və seçim nisbətini ölçür]. Zənginləşdirmə simulyasiyası (`power_sim.enriched_power` → `power_enriched.csv`, |Δ| ≈ 0,05): 15 cümlə, cümlədə A ≥ 3–4 → n = 25 güc 0,46–0,56, n = 40 0,68–0,75; 30 cümlə, A ≥ 2–4 → 0,66–0,72 və 0,89–0,91. Zənginləşdirilməmiş təsadüfi setlərdə |Δ| 0,030–0,033 / 0,078–0,079, yəni setin tərkibi effekti dəyişir. (2) SFS izahı orta düymənin əli ilə nəzarət olunub (27-ci tapıntı).
29. **Altıncı rəy (06.11.2026):** (1) median göstəricisi stimul setinin tərkibindən asılıdır, ölçüsündən yox (`stimulus_sampling.csv`: küysüz orta Δ 15 və 30 cümlə ilə −0,0384 / −0,0375, set cütləri arası SD 0,012–0,013). Düzülüş dəyişmədikdə median testi H0-ı 0,045–0,268 rədd edir, qarışıq model (`lmm.py`, çarpaz iştirakçı + bigram effektləri) t(n − 1) ilə 0,028–0,052 (normal z ilə 0,030–0,068 — liberal, ona görə t(n − 1) seçildi). Əsas test (H1, H1b) indi qarışıq modeldir, median testi əlavədir. `lmm.py` statsmodels ilə yoxlanılıb (`tests/test_lmm.py`). (2) Sessiya 5 məşqinin sabit ilk 25 cümləsi H1 məlumatına daxildir. (3) −0,05: A bigramı başına 10,9 ms, orta bigram başına 0,62 ms (`min_effect_basis.csv`) ["proqnozun yarısı (0,494)" iddiası geri götürülüb — iki miqyası qarışdırırdı; əsas testin miqyasında SESOI proqnozun 0,31 qatıdır, 32-ci tapıntı].
30. **Sessiya 0 baza bloku (müəllif təsdiqlədi, 06.11.2026):** 25 cümlə (13 + 12; hər hissədən əvvəl 60 s məcburi fasilə, cəmi iki fasilə), testdən sonra; `make_baseline_block.py`. A/M tipləri sessiya 5 məlumatına uyğunlaşdırılıb: JS(A)+JS(M) 0,1951 → 0,0522 bit (təsadüfi blok median 0,1527); sessiya 5 ilə 4+ hərfli ortaq söz yoxdur. Qarışıq model t(n − 1), |Δ| = 0,05: n = 25 ilə 0,70–0,71, n = 40 ilə 0,85–0,87 (bloksuz 0,47–0,49 / 0,66); proqnozda 1,00. 25 WPM ilə blok 11,2 dəq, sessiya 0 ≤ 45 dəq (etika sənədləri yeniləndi). Yorğunluq yoxlaması qarışıq modellə (sinif × hissə), çünki median nisbətləri hissələrin tərkibinə həssasdır. Yazı testi v1.1; jsdom və Chrome testləri keçib. **Pilotda:** sessiya 0-ın müddəti və seçim nisbəti (n = 40 realdırmı?).
31. **Yeddinci rəy (06.11.2026):** (1) iki mərhələli ardıcıl dizayn: aralıq n = 25, yekun n = 40, Lan–DeMets O'Brien–Fleming; nominal p həddi 0,0132 / 0,0450; yalnız effektivlik üçün dayanma; işə götürmə 40-a çatmasa aralıqda faktiki istifadə olunan sərhəd (|z| 2,479) saxlanılır, yekun hədd isə ümumi α = 0,05 olsun deyə korrelyasiya √(25/n) ilə həll edilir (32-ci tapıntıda düzəldilib; n ≤ 25: tək analiz, α = 0,05) (`analyze_study.seq_p_bound`, `--stage`). Simulyasiya (`power_sequential.csv`): H0-da ümumi rədd 0,047; SESOI-də güc 0,779–0,816, gözlənilən n 35,1–35,6; proqnozda 25-də dayanma 0,978–0,985 (SESOI 32-ci tapıntıdakı əmsal kalibrasiyası ilə; median üzrə köhnə kalibrasiyada güc 0,815–0,860, gözlənilən n 34,7 idi). (2) Nəticənin üç ssenarisi əvvəlcədən yazılıb (`analyze_study.classify`): dəstəklənir / qeyri-müəyyən (qalan bütün hallar: dəstəklənmir və 90% CI-nin aşağı həddi ≤ −0,05; adətən CI həm 0-ı, həm −0,05-i əhatə edir) / maraq doğuran effekt yoxdur (90% CI aşağı həddi > −0,05). H0-da 3-cü ssenari 0,977, SESOI-də qeyri-müəyyən 0,174–0,197 (köhnə kalibrasiyada 0,133–0,185).

32. **Draft-ın bərpası və ardıcıllıq yoxlaması (24.11.2026).** (1) 06.11 saat 18:00-da `paper/draft.md` VS Code-da Undo ilə v0.3-ə qayıtmışdı (tarixçədə mənbə `undoRedo.source`). Sessiya tarixçəsindən bərpa olundu: 09:23-dəki tam Write + sonrakı bütün draft əməliyyatları ardıcıllıqla; aralıq vəziyyət (09:27) geri qaytarılmış faylla tam eyni çıxdı (bir boşluq istisna). (2) Tam təkrar (`run_all.py`): `run_all.py` 24.11.2026-da 2 saat 36 dəqiqə çəkdi: 22 analiz addımının hamısı OK (son addım — yoxlayıcı — sənədlər yenilənənə qədər gözlənildiyi kimi uğursuz idi). `power_sim`-dən əvvəlki 59 çıxış faylı (CSV, PNG, stimullar, yazı testi, klaviatura faylları) və `power_sim`-in 10 çıxışı əvvəlki nüsxə ilə bayt-bayt eynidir; yalnız `power_sequential.csv` qəsdən dəyişib (SESOI kalibrasiyası), `sesoi_calibration.csv` yenidir. (3) Altı rəyçi + üç təsdiqçi agentlə sənədlərarası ardıcıllıq yoxlaması: 130 tapıntıdan 105-i təsdiqləndi və düzəldildi (köhnə n = 25 / median testi / 0,35–0,37 / "proqnozun yarısı" ifadələri, pilotun rolu, etika sənədlərində 25–40 iştirakçı, H3 istiqamətsiz, H2 analizi, işləmə müddəti). (4) Kod: `analyze_study.seq_p_bound` düzəldildi — işə götürmə 40-dan tez bitəndə aralıq sərhəd (0,0132) saxlanılır, yekun hədd ümumi α = 0,05 olsun deyə √(25/n) ilə həll edilir (əvvəlki üsul konservativ idi; n = 30-da indi 0,0486); `--stage` məcburidir; aralıqda "davam et" qərarı; pilot rejimi `--post 2`; H3 istiqamətsiz. (5) SESOI əsas testin əmsalı üzrə kalibrləndi (`calibrate_sesoi`, k = 0,3252; köhnə median üzrə k = 0,3574); eyni miqyasda SESOI proqnozun 0,31 qatıdır ("yarısı" iddiası iki miqyası qarışdırırdı). Ardıcıl dizayn yeni kalibrasiya ilə: güc 0,779–0,816, gözlənilən n 35,1–35,6, sabit n = 25 / 40: 0,609–0,643 / 0,797–0,829; H0-da ümumi rədd 0,047. (6) İkinci müstəqil yoxlama (4 rəyçi + 2 təsdiqçi): 55 tapıntıdan 40-ı təsdiqləndi və düzəldildi — draft-da aralıqda "davam et" qaydası, LaTeX-də köhnə median miqyasının adı, ön qeydiyyatda 40-dan sonra qoşulan iştirakçılar və çatışmayan məlumat qaydası, plan Markdown quruluşu (§4 başlığı, şərh bloku), draft fiqurlarının ilk istinad sırasına görə nömrələnməsi, H3-dən p-dəyərinin çıxarılması, qalıq SD-nin hesabata yazılması, etika sənədlərində pilot. PDF 7 səhifə; analiz testləri keçir.

33. **Beşli rəy və təkrarsız korpus (06.12.2026;** `docs/review/five_reviewers_2026-12-06.md`**).**
   - **Korpus:** tam təkrarlar silindi (Data bölməsi); hamısı yenidən hesablandı. Bütün sıralamalar qorunur, QÜERTY+6-nın dəyişmələri eynidir. Optimal → v3 (4-cü tapıntı). Kitabda sol əl istisnası itdi (8-ci tapıntı), ölçülmüş k əyrisinin minimumu hər korpusda k=11-dir (7-ci tapıntı).
   - **Yeni analizlər** (`reviewer_checks.py`): xərc A-da PÜŞUD − QÜERTY+6 fərqinin 83,7–90,3%-i SFB-dən gəlir; acgöz 27 çəkinin hər birində yenidən seçiləndə də PÜŞUD-u keçir; B-də sıralama yalnız bütün alternasiya xanaları 32,3–43,2 ms yavaş olsaydı dəyişərdi; C-də n_min = 500 ilə xam C də QÜERTY+6-nın xeyrinədir, bütün təmizlənmiş variantlar QÜERTY+6-nın xeyrinədir; Gilmore–Lawler: Optimal-lar optimumdan ən çox 12,08% (A) və 3,47% (B) uzaqdır (ən yaxşı / sərhəd − 1; əvvəl məxrəc səhvən "ən yaxşı" idi və 10,8 / 3,4% yazılmışdı, 36-cı tapıntı); ABŞ QWERTY ilə ziddiyyət: QÜERTY+6 10 ingilis hərfini köçürür (basmaların 40,31%-i); SFS-lərin 45,57%-i sait–samit–saitdir (ahəng qanunu).
   - **İstifadəçi testinin qarışıqlığı** (`study_design_checks.py`, plan §3e): A bigramlarında alternasiya 0 → 90,18% (M 50,51 → 77,49%). "Eyni barmaq" xərci olmayan real sıfırda əsas test 77,7–92,3% rədd edir; kovariatlı model qarışıqlığı aradan qaldırır, amma gücü 0,08–0,30-dur. Hazırkı həll: H1 altı dəyişmənin A bigramlarına birgə təsirini yoxlayır, SFB-yə ayrıca aid edilmir; kovariatlı model həssaslıq analizidir; H1b gatekeeping ilə; müdaxilə səhvləri kəşfiyyat analizidir. **Müəllifin qərarı gözlənilir.**
   - `lmm.py`: böyük θ-da LinAlgError artıq `inf` qaytarır (əvvəl `study_design_checks` dayanırdı). PDF 8 səhifə (əvvəl 7).

34. **PLOS ONE versiyası (06.12.2026; yol A, müəllif Claude-un tövsiyəsini qəbul etdi).**
   - **Struktur:** draft.md PLOS ardıcıllığına keçirildi: Introduction → Materials and methods (layouts, corpora, metrics, cost models A/B/C, optimisation, independence, uncertainty, software, AI) → Results (Main results; Relearning burden; Robustness) → Discussion (proposal; adoption and standardisation; user study; limitations) → Conclusions → S1/S2 Appendix. Bölmə nömrələri yoxdur, istinadlar adla verilir; cədvəl və fiqurlar ilk istinad sırası ilə nömrələnib (korpus cədvəli indi Table 1, cəmi 8 cədvəl, 5 fiqur; "Fig N").
   - **Yazı dəyişiklikləri (beşli rəyin yol xəritəsi, B 9–13):** yeni başlıq və annotasiya (291 söz, "simulation results" çərçivəsi); "relearning burden" proksi kimi; istifadəçi testi bölməsi 961 → 234 söz (ətraflısı plan/ön qeydiyyatda, 2-ci məqalə); Discussion-a "Adoption and standardisation"; barmaq yükü təhlili tarazlaşdırıldı (QÜERTY+6 sağ şəhadət 26,7%, şəhadətlər cəmi 49,0% / PÜŞUD 58,2%; səbəb yük yox, hansı hərflərin bir barmağı paylaşmasıdır); 9 saitin hamısı QÜERTY+6-da sağ əldədir (Dvorak / Türk F prinsipi); Feit et al. (2021) təsviri norme-azerty.fr ilə dəqiqləşdirildi; MacKenzie & Soukoreff istinadları çıxdı (artıq istinad olunmur).
   - **Yeni bölmələr:** proqram versiyaları (`run_all.software_versions` → `results/software_versions.csv`), statistik qaydalar, "Use of AI tools" (müəllif təsdiqləməlidir).
   - **Fiqurlar:** Arial, ≥ 8 pt, TIFF; `fig_tradeoff`-da etiket toqquşmaları düzəldi.
   - **Yoxlayıcı:** 642 yoxlama; köhnə istifadəçi testi paraqraflarının md yoxlamaları çıxarıldı (plan/ön qeydiyyatda qalır), qısa paraqraf üçün yenisi əlavə olundu.
   - **Qalır (2-ci addım):** yeni ədəbiyyat (Bi & Zhai 2016, Dunlop & Levine 2012, Karrenbauer & Oulasvirta 2014, Feit et al. 2016, Liebowitz & Margolis 1990, Noyes 1983, Tok et al. 2019, Türk F mənbəyi); Dhakal 2018 və Klein 2026-nın tam mətnini oxumaq; bir əvvəlcədən yazılmış qərar qaydası (rəy B 9).

35. **Ödənişsiz jurnal və yeni ədəbiyyat (06.12.2026).**
   - Müəllif ödənişsiz jurnal istədi, hədəf IJIE oldu (bax: Hədəf nəşrlər). Draft v0.6: annotasiya 236 söz (≤ 250), 5 highlight (≤ 85 simvol), Elsevier bəyanatları (CRediT, maraq toqquşması, maliyyə, data, generativ süni intellekt; TODO-lar müəllifə), əlavələr Appendix A/B.
   - **Yeni ədəbiyyat (7, cəmi 33):** Bi & Zhai 2016 (IJQwerty: QWERTY-dən bir cüt düymə fərqi, ilk istifadədə QWERTY qədər sürətli), Dunlop & Levine 2012 (sürət, düzəliş, QWERTY-yə oxşarlıq üzrə Pareto; ilk istifadədə 64%, dörd qısa sessiyada 85%), Karrenbauer & Oulasvirta 2014 (tam ədədli proqramlaşdırma, sərhədlər), Feit, Weir & Oulasvirta 2016 (özünü öyrədənlər az barmaqla da sürətli ola bilər), Liebowitz & Margolis 1990, Noyes 1983, Osgood 1949 (eyni stimula yeni cavab — ən güclü interferensiya). Crossref ilə yoxlanılıb; məzmun OpenAlex annotasiyalarından (Noyes və Osgood-un mətni oxunmayıb). Türk F öyrənmə tədqiqatı (Tok et al.) tapılmadı.
   - **Aykaç-ın cavabı (06.12.2026):** istifadə MIT lisenziyasına uyğundur. Əsas istinad olaraq Aykaç, Ozkan, Samet (2026, *IEEE Access*) məqaləsini dataset ilə birlikdə istəyib. Draft-a əlavə olundu: mənşə paraqrafında; qeyri-rəsmi yazıda diakritiklərin buraxılması üçün III-E bölməsi (tam mətn oxunub). Məqalədə "e for ə" konkret yazılmayıb, yalnız "missing diacritics, or ASCII approximations" var. Yazılış "Aykaç"-dır. Cəmi 34 istinad. Böyük MahSA korpusu (~80,7 min unikal şərh) təklif olunub, amma istifadə edilmir: şərh korpusu dəyişsə bütün nəticələr yenidən hesablanmalıdır.
   - Bib: Milli.az/Oxu.az adları, AZS URL-i (`url` sahəsi), Gilmore/Lawler başlıqları cümlə hərf qaydasında.
   - **Repo və Zenodo (06.12.2026, müəllifin icazəsi ilə):** commit `e47733f` push olundu; repo public edildi (github.com/nihatgaribli/azerbaijani-keyboard-layouts); müəllif Zenodo-GitHub inteqrasiyasını açdı, release `v0.6` → DOI 10.5281/zenodo.24887171 (versiya), 10.5281/zenodo.24887170 (bütün versiyalar). **Release `v0.7` (06.12.2026, göndəriş versiyası, müəllifin icazəsi ilə)** → DOI 10.5281/zenodo.24892363. **Release `v0.8` (22.12.2026, cari göndəriş versiyası, müəllifin icazəsi ilə)** → DOI 10.5281/zenodo.25513440; məqalə "version 0.8" və concept DOI-ni göstərir. İşeri cədvəlləri yoxdursa `run_all.py` onları tələb edən addımları ötürür (`NEEDS_ISERI`). `data/`-dan yalnız kiçik istinad faylları repodadır (KBDAZEL klc, xkb az; İşeri cədvəlləri v0.8-dən çıxarılıb, aşağıya bax); korpuslar `data_prep.py` ilə yaradılır.

36. **İkinci beşli rəy — Major Revision (06.12.2026;** `docs/review/major_revision_2026-12-06.md`**).** Hamısı `revision_checks.py` ilə; draft-da tətbiq olunub.
   - **QAP məxrəc xətası:** boşluq = ən yaxşı / sərhəd − 1 → **12,08% (A), 3,47% (B)** (əvvəl 10,8 / 3,4%). Məqalədə "Optimal" → **"Best found"** (cədvəl və fiqurlar; kodda ad "Optimal" qalır).
   - **C modelinin yozumu:** "practice-adjusted" → **"frequency-standardised C"**; xam C = ingilis QWERTY yazanlarının vaxtları, standart C = ingilis cüt tezliyi medianda. "İlk həftələr / uzunmüddətli istifadə / bərabər məşq" yozumları çıxarıldı (uzununa məlumat yoxdur).
   - **Seçim tarixçəsi (Methods; müəllif təsdiqlədi, 06.12.2026):** dəyişmələr də, k = 6 da kitab korpusunda (xərc A və modeldən asılı olmayan göstəricilərlə), şərh korpusuna baxmazdan əvvəl seçilib; əvvəlcədən dayanma qaydası olmayıb. Şərh, Vikipediya, B, C, ən yaxşı k, Pareto, eyni əl sonra gəlib, ona görə hər iki test korpusu seçimdən müstəqildir.
   - **Namizədlər (Table 6, kitab):** QÜERTY+2 (4 hərf, R 20,39%, SFB 4,36%) B, xam və standart C-də hər korpusda, A-da kitab və vikidə PÜŞUD-dan pisdir; cəbhə A (15 dəyişmə, 17 hərf, R 49,75%) A, B, xam C-də QÜERTY+6-dan yaxşı, standart C-də pis. Seçim dəyişiklik ölçüsündən asılıdır.
   - **QÜERTY+3-ün davamları** (ilk 6 hərf yerində, ≤ 3 əlavə dəyişmə, 4 909 125 düzülüş, dəqiq): A-da ən yaxşı davam eyni 6 hərfi (e h i m y ü) başqa cütləşmə ilə oynadır, 1,4347 / 1,4446 (QÜERTY+6 qazancın 96,2%-i); B-də başqa hərflər (e i l ü ş), 150,99 / 153,82 ms (58,0%).
   - **PÜŞUD mexanizmi dəyişdi:** PÜŞUD-un 8 barmaq və 3 sıra yükü ilə (±1 faiz bəndi) 4000 təsadüfi düzülüşdə SFB medianı 17,60% (15,42–19,88); PÜŞUD (14,42%) onların 99,62%-indən yaxşıdır; eyni məhdudiyyətlə tapılan minimum 11,15%; sait–samit payı 89,43% (84,16–93,70), yəni 85,6% adidir. **Yüksək SFB yükün şəhadət barmaqlarında cəmlənməsindən gəlir (58,2%), "samitlər saitlərin ətrafında" qaydasından yox.** Töhfə 3, highlight 4, nəticələr, annotasiya yenidən yazıldı (14-cü tapıntıdakı "mexanizm" bəndi bununla əvəz olunur).
   - **B, Dhakal qrupları** (tam mətn yoxlanılıb: sürətli/təlimli/təlimsiz yazanlarda alternasiya 5–20 ms sürətli, yavaşlarda 20–28 ms yavaş): alternasiya xanaları elə sürüşdürülür ki, orta alternasiya − orta eyni əl = −20 / −5 / +20 / +28 ms (indi −33,8). QÜERTY+6 üstünlükdə 4,04–5,49 və 0,75–2,68 ms öndədir; **yavaş yazanlar ssenarisində PÜŞUD 1,99–4,73 və 3,49–6,48 ms öndədir.** Annotasiya, müzakirə və nəticələrdə şərt kimi yazıldı.
   - **QÜERTY-Az:** "əksəriyyətin istifadə etdiyi" → Windows-un Azərbaycan giriş profilinin əsas klaviaturası (Microsoft Learn, 042C:0000042C; Microsoft 2024 istinadı, cəmi 35). ABŞ QWERTY ilə 25 ortaq hərf eyni yerdədir, W-də ü.
   - İstifadəçi testi: əsas sual barmaq və əl dəyişikliklərinin birgə təsiridir, kovariatlı model həssaslıq analizidir.

37. **Son beşli panel — Minor Revision (06.12.2026;** `docs/review/final_panel_2026-12-06.md`**).** 4 rəyçi Minor (69,7–73,0), əks-arqument rəyçisi kritik tapmadı. Altı konkret iddia Claude tərəfindən kodla təsdiqləndi və hamısı düzəldildi (`revision_checks.py` genişləndirildi):
   - Faktiki səhvlər: ən çox işlənən hərf *a*-dır (10,07%), *ə* deyil (9,93%); QÜERTY+6-da sağ şəhadətdə 5 sait (e, i, u, ü, ə) + f var, 3 yox.
   - **B şərti dəqiqləşdi:** PÜŞUD = QÜERTY+6 bərabərləşməsi alternasiya − eyni əl = +4,0 (kitab), +9,3 (viki), −1,6 ms (şərh); şərt: "alternasiya ən azı ~2 ms qənaət edərsə". **Eyni əl +6** B ssenarilərində: 20 ms üstünlükdə QÜERTY+6 1,86–2,41 ms öndə, 5 ms-də eyni əl +6 0,97–1,57 ms öndə, bərabərləşmə 9,3–11,9 ms; eyni əl +6 bütün ssenarilərdə PÜŞUD-dan yaxşıdır (2,18–4,56 ms).
   - **Yük nəzarəti 3 düzülüş üçün** (`matched_loads.csv`, 8 zəncir: 4-ü düzülüşdən, 4-ü minimumdan; 8 SA işi): PÜŞUD yükləri — təsadüfi median 17,62% (15,44–19,92; zəncir medianları 17,46–17,86), PÜŞUD 99,65%-dən yaxşı, alt hədd 11,15% (8-dən 3 iş); QÜERTY-Az yükləri — median 7,49%, ən aşağı 0,80%; QÜERTY+6 yükləri — median 8,76%, ən aşağı 0,94%. **Nəticə:** PÜŞUD-un yükləri ~11% alt hədd qoyur və bu, onun QÜERTY-Az-dan artıq SFB-sinin təxminən yarısını izah edir; qalan 3,3 bənd yerləşmədir. "Yük, yerləşmə yox" ifadəsi çıxarıldı (highlight 4: "load sets a floor of 11%").
   - **Yalnız milli hərflər** (7! = 5040; ingilis hərfləri yerində; Table 6): A-ən yaxşı 5 hərf, 4 dəyişmə, R 18,21%, SFB 6,84, A 2,192, B 167,03 ms; xam C-də QÜERTY+6 və PÜŞUD-dan yaxşı, B və standart C-də PÜŞUD-dan pis.
   - **Erqonomika** (`ergonomics.csv`): QÜERTY+6 çeçələ yükünü 29,14 → 11,37% endirir, ən yüklü barmaq (sağ şəhadət) 17,98 → 26,72%; PÜŞUD sol şəhadət 30,20%; eyni əl +6 sağ orta 21,82%. Sağlamlıq iddiası yoxdur (Häger-Ross & Schieber 2000 yoxlandı: çeçələ "zəif" iddiasını dəstəkləmir, istinad edilmədi).
   - C n_min = 500: QÜERTY-Az şərh (1,92) və vikidə (0,47 ms) QÜERTY+6-dan yaxşıdır — mətnə yazıldı. k = 6-nı heç bir meyar seçmir (xam C QÜERTY+3-ü üstün tutur) — açıq yazıldı. Model-asılı olmayan göstəricilər A xərcinin hissələridir — müstəqillik bölməsində yazıldı.
   - Yeni istinadlar (cəmi 37): Liu, Crump & Logan 2010 (açıq PDF-in annotasiyası oxundu: "poor explicit knowledge of key locations"), Coleman 2006 (Colemak, colemak.com yoxlanıldı: 17 düymə, 2-si o biri ələ, Ctrl+Z/X/C/V yerində). Tarmak təsdiqlənmədi, istinad edilmədi.
   - Silindi: köhnə annealing nəticəsi paraqrafı, "təkrarlar silinməzdən əvvəl" cümləsi. Əlavə: qısa yollar (Ctrl+A fiziki K-ya keçir), istifadə ssenariləri (paylaşılan kompüter, telefon, rus/ingilis), üç seçim (dəyişiklik yox / yalnız milli hərflər / 6 dəyişmə), nəticələrin başqa dillərə ümumiləşdirilməsi hipotez kimi. Annotasiya 245 söz, PDF 33 səhifə.

38. **Dördüncü simulyasiya rəyi — Major Revision (07.12.2026; yalnız xülasə, müəllif yapışdırdı).** Tələblər mətnlə bağlı idi, hamısı tətbiq olundu (yeni hesablama yoxdur):
   - QÜERTY+6 "təklif" yox, **simulyasiya namizədi** ("not a selected or proven best layout"); Discussion başlığı "The minimal-change candidate"; fig_kcurve əfsanəsi "QWERTY+6 (candidate)".
   - **"11% floor" çıxarıldı:** 11,15% "best-found heuristic result, not a proven lower bound" (highlight 4: "With PÜŞUD's finger loads, the best layout found still has 11% same-finger bigrams.").
   - **B/C:** "outperforms" → "lower modelled cost"; B üstünlüyü "only if hand alternation saves at least about 2 ms"; nəticələrdə "model results, size depends on the cost model".
   - **Öyrənmə/standartlaşdırma:** standart qurumuna üç seçim tövsiyəsi çıxarıldı; "no recommendation about the national standard"; eyni əl +6 "easier relearning" yox, "smaller displacement"; klaviş etiketlərinin faydası "uncertain"; son cümlə — benimsənmə və öyrənmə xərcləri açıq sual.
   - **İstifadəçi testi protokolu məqalədən çıxarıldı:** n = 25/40, proqnoz −0,101, real sıfırda 77,7–92,3% rədd, kovariatlı güc — hamısı yalnız plan/ön qeydiyyatda (2-ci məqalə). Məqalədə qısa paraqraf qalır (A bigramları həm barmaq, həm əl dəyişir; test birgə təsiri ölçə bilər). Töhfə 5: "draft materials for a planned user study".
   - Annotasiya 247 söz, PDF 32 səhifə, yoxlayıcı 706.

39. **Beşinci simulyasiya rəyi — Minor Revision (07.12.2026; 4/5 Minor, 1/5 Major; xülasə).** Üç tələb tətbiq olundu (yeni hesablama yoxdur):
   - **B "hibrid" adlanır** (eyni əl xanaları ölçülüb, alternasiya xanaları törədilib): Methods və Results başlıqları "Cost model B: hybrid digraph costs", Table 7 "modelled ... hybrid", mətndə "measured cost" → "cost B"; annotasiya "hybrid digraph times from seven typists (B)". **Standart C kəşfiyyat xarakterlidir** (annotasiya, nəticələr, müzakirə); model CI-ləri hüceyrə səviyyəlidir, yazanlar arası dəyişkənliyi əhatə etmir (yazıldı).
   - **Skipgram:** "no measurable penalty" → ingilis məlumatında nöqtəvi qiymət, qeyri-müəyyənlik hesablanmayıb, kiçik cəza istisna edilə bilməz.
   - **Göndəriş paketi:** "people already use" → "default layout"; README əsas mətnə uyğunlaşdırıldı (namizəd, hibrid B, kəşfiyyat C, revision_checks, İşeri cədvəlləri üçün icazə qeydi); submission_notes-a üçüncü tərəf materialı bölməsi (Table 6 məqalədə təkrarlanmır; icazə istənib) və tarix TODO-sunun qəsdən saxlanması.
   - Annotasiya 249 söz, PDF 33 səhifə, yoxlayıcı 710.

40. **Yeddinci simulyasiya paneli — Minor Revision (22.12.2026; `docs/review/round7_panel_2026-12-22.md`).** 4 rəyçi Minor (69,4–72,9), əks-arqument kritik tapmadı. Müəllif QÜERTY+6-nı əsas namizəd saxladı, QÜERTY+3 "ən azı eyni dərəcədə dayanıqlı" ehtiyatlı variant kimi verildi (müəllif razılaşdı). Yeni hesablamalar `revision_checks.py`-də:
   - **Xam C doldurması (`cost_c_countfill.csv`):** 369 seyrək xana tezlikdən asılı olmayan modellə doldurulurdu (QÜERTY+6-nın kütləsinin 28%-i oradadır). Xanalar öz ingilis sayları ilə doldurulanda QÜERTY+6 hər korpusda PÜŞUD-dan (3,50–8,44 ms; n ≥ 100 ilə 0,78–4,55) və QÜERTY-Az-dan geri qalır. "Xam C-də bərabərlik" iddiası çıxarıldı.
   - **B ssenariləri mütləq (`cost_b_scenarios_layouts.csv`, yeni Table 8; köhnə 8 → 9, 9 → 10):** QÜERTY-Az → QÜERTY+6 qazancı transkripsiyada 16,6 ms, 5 ms faydada 10,1, 20 ms geriləmədə 4,5 ms. 5 ms faydada QÜERTY+3 QÜERTY+6-dan ən çox 0,59 ms fərqlənir, faydasız hər korpusda yaxşıdır.
   - **QÜERTY+3:** A, B, xam və standart C-də PÜŞUD-dan yaxşı (tezliyə uyğun xam C-də yalnız kitabda geri), SFB-ni azaltmır (7,80%).
   - **Yük izahı simmetrik:** median 17,62 / 7,49 → yük tipik SFB-ni ~10,1 bənd artırır (bütün 6,74 bənd fərqdən çox); PÜŞUD öz medianından 3,2 bənd aşağı, QÜERTY-Az öz medianında. **Tolerantlıq (`matched_tolerance.csv`):** ən aşağı SFB ±0,5 → 12,97%, ±1 → 11,18%, ±2 → 2,00% (median 15,14, PÜŞUD 62,2%-dən yaxşı) — 11% "alt hədd" kövrəkdir; highlight 4 indi mediana əsaslanır.
   - Ən yaxşı 6 ilə fərq kitabda ~1%, şərhdə 5,2%, vikidə 2,5%; ILS k ≥ 10-da 16-dan 1–4 işdə. Uzanma düymələri ([ ] '): QÜERTY-Az 11,35%, QÜERTY+6 1,45%. Roll-lar: içəri 20,12 → 10,76%, çölə 20,94 → 11,29%. QÜERTY-Az üzərində qənaət (kitab): A 37,0%, B 9,8% / 5 ms-də 5,5%, standart C 12,9%, xam C 3,0%, tezliyə uyğun xam C-də −2,5%.
   - Mətn: giriş 3 paraqraf; Cənubi Azərbaycan (fars əlifbası) əhatədən kənar; klaviş etiketləri (ABŞ etiketində 25-dən 15-i düzgün); qısa yolların sürüşməsi (Ctrl+A→K, F→N, H→I, E↔Y); maraqlı qruplar; köçürülə bilən metodlar paraqrafı; söz sərhədi məhdudiyyəti. Annotasiya 250 söz, PDF 35 səhifə, yoxlayıcı 743.

## Düzülüşlər (ANSI, 32 hərf yeri)

Sıralar: yuxarı 12 düymə (Q…]), orta 11 düymə (A…'), aşağı 9 düymə (Z….).

```text
QÜERTY-Az                  PÜŞUD
q ü e r t y u i o p ö ğ    p ü ş u d b m y o h x j
 a s d f g h j k l ı ə      g ı s a r n ə l i c ğ
  z x c v b n m ç ş          ç f v t k e q z ö

QÜERTY + 6 dəyişmə         Optimal v3 (model xərci; analysis.OPTIMAL)
q m y r t e u h o p ö ğ    g v ü e ö x k s y c ç f
 k s d n g i ə a l ı j      t i a ə ı m n r l d z
  z x c v b f ü ç ş          p ğ o u j q b ş h

Optimal (ölçülmüş xərc)    QÜERTY + 6 (ölçülmüş acgöz; təklif deyil)
j x ü u o c s t z h v f    q ş ğ f t y u i o p ö e
 e ə i a k b l r n y ç      l s d r g h k ə a ı j
  p ğ ö ı g d m ş q          z x c v b n m ç ü

Eyni əl +6 (alternativ; learning_burden.py)
q ü e f g y ç i o p ö ğ
 d s a r t h n ə l ı k
  z x c v b j m u ş

Optimal v1 (köhnə; analysis.OPTIMAL_V1, optimum deyil)
f g ü o ö ç z s ş v x p
 t i a ə e m n r l d k
  c ğ u ı j q b y h

Optimal v2 (təkrarlı korpus; analysis.OPTIMAL_V2)
g v e ü ö x k s y c ç f
 t i ə a ı m n r l d z
  p ğ o u j q b ş h
```

PÜŞUD mənbəyi: kbdlayout.info/KBDAZST/shiftstates. QÜERTY-Az mənbəyi: kbdlayout.info/KBDAZEL. KLC ixracı `data/raw/KBDAZEL_kbdlayout.info.klc`-dədir və hərf düzülüşünün `kbd_eval.QUERTY_AZ` ilə eyni olduğu `assert` ilə yoxlanılıb.

## Data

| Korpus | Mənbə | Lisenziya | Lokal fayl | Həcm |
|---|---|---|---|---|
| Kitab (47 kitab, 6 sahə) | github.com/NijatZeynalov/norvig-s-spell-checker-algorithm-for-azerbaijani-language → `data/book_sentences_200k.txt` | GPL-3.0 | `data/book.txt` | 172 min cümlə (təkrarsız), 8,2 mln hərf |
| Sosial şəbəkə və e-ticarət şərhləri | github.com/evrenaykac/SentimentLabeledComments (Y. E. Aykaç, 2025; əsas istinad: Aykaç, Ozkan, Samet 2026, *IEEE Access* 14, 18828–18856, müəllifin istəyi ilə) → `SentimentLabeledCommentsTwoDomainsMerged.xlsx` (1-ci sütun, başlıq sətri yoxdur) | MIT | `data/comments.txt` | 55,7 min şərh (təkrarsız), 3,9 mln hərf |
| Vikipediya | huggingface.co/datasets/wikimedia/wikipedia → `20231101.az` (parquet, SHA-256 `e89a396f…b213532`) | CC BY-SA 4.0 | `data/wiki.txt` | 3 357 məqalə (təkrar sətirsiz), 10,0 mln hərf |

**Mənşə (03.11.2026):** `data_prep.py` URL-ləri konkret commit/revizyaya bağlayır və SHA-256-ı yoxlayır: kitab `9b90371`, Aykaç `777fc5a`, Hugging Face `b04c8d1`. 04.11.2026-dan şərh korpusu birbaşa Aykaç-ın orijinal `.xlsx`-indən oxunur (əvvəl SentimentAZ-dakı CSV nüsxəsindən). `comments.txt` bayt-bayt eyni qaldı (md5 `fd5a4a9c…`). SentimentAZ-a istinad məqalədən çıxarılıb (müəllifin qərarı).

**Təkrarların təmizlənməsi (06.12.2026, beşli rəy):** hər korpusda tam eyni vahid (kitab cümləsi, şərh, Vikipediya sətri) yalnız bir dəfə saxlanılır (`data_prep.py`). Kitabda 194 368 sətirdən 22 082-si təkrar idi (11,4% sətir, 7,7% simvol; çoxu yükləmə su nişanları, müəllif adları, səhifə başlıqları), şərhlərdə 11, Vikipediyada 413 sətir. Bütün nəticələr təkrarsız korpuslarla yenidən hesablanıb. **Stimullar dəyişməyib:** 03.11.2026-da seçilmiş test setləri və baza bloku ön qeydiyyat materialıdır, ona görə `make_stimuli.py` köhnə (təkrarlı) nüsxələri oxuyur: `data/stimuli_source_book.txt` və `data/stimuli_source_wiki.txt` (köhnə `book.txt`/`wiki.txt` ilə bayt-bayt eyni). Bigram sinifləri (A/B) isə təkrarsız kitabdan hesablanır; siniflərin tərkibi dəyişmir (`assert`), yalnız payları.

**Vikipediya nümunəsinin seçimi:**

- Uzunluğu ≥1000 simvol olan, "(dəqiqləşdirmə)" olmayan məqalələr (80 103 namizəd) seed=42 ilə qarışdırılıb və 10 mln hərfə çatana qədər götürülüb.
- "İstinadlar / Xarici keçidlər / Ədəbiyyat / Həmçinin bax / Mənbə(lər) / Qeydlər" bölmələri kəsilib, yalnız ≥40 simvolluq sətirlər saxlanılıb.
- Məqalələr boş sətirlə ayrılır (bootstrap vahidi). Xam fayllar `data/raw/`-dadır.

**Kitab korpusunun xüsusiyyətləri:**

- Böyük `İ` kiçildilərkən bəzən itib (məs. "nsan"). Kiçik bir səs-küydür, amma təmizləmədə nəzərə al.
- Fayl cümlələrə görə tərs əlifba sırasında düzülüb, ona görə hansı cümlənin hansı kitabdan olduğu bilinmir.
- Bəzi sətirlər kəsilib və `�` simvolu ilə bitir.

**Ölçülmüş xərclər:** `data/iseri2015_table6_lower.txt` (Table 6, 32×32 ms, aşağı üçbucaq) və `data/iseri2015_table3.txt` (Table 3, 241 eyni əl tapping sürəti). Hər ikisi PDF-dən əl ilə köçürülüb. **22.12.2026-dan repoda deyil:** Ekşioğlu 06.12-dəki icazə məktubuna cavab vermədi, ona görə fayllar `git rm --cached` ilə çıxarıldı (lokalda qalır, `.gitignore`-dadır). `measured_cost.py` fayl yoxdursa izahla dayanır, rəqəmlər köçürmədən fərqlənirsə SHA-256 xəbərdarlığı verir (`T6_DIGEST`, `T3_DIGEST`; şərh və boşluqlar nəzərə alınmır). Format README-də, "İşeri–Ekşioğlu files". v0.6 və v0.7 (Zenodo) və git tarixçəsində fayllar qalır; etiraz olarsa Zenodo dəstəyinə yazılmalıdır. İcazə gəlsə geri əlavə edilə bilər.

- Düymə nömrələri Fig. 1-ə görədir: yuxarı sıra 1,4,…,28,30,32; orta 2,5,…,29,31; aşağı 3,6,…,27. 1–15 sol əl, 16–32 sağ əldir. Bu, `kbd_eval.finger()` ilə eynidir.
- Köçürmə yoxlanılıb: alternasiya blokunda additivlik qalığı ≤0,58 ms-dir. 241 eyni əl xanasının 211-i tənlik 2-dən ≤2 ms fərqlənir, 10-u isə >5 ms. Bu 10 xana PDF ilə tutuşdurulub və uyğunsuzluğun məqalənin özündə olduğu müəyyən edilib. Ona görə B variantı da hesablanır.

## Kod: `kbd_eval.py`

- `load_stats(path)`: sözlər daxilində unigram və bigram sayır (boşluq baş barmaqla basıldığı üçün söz sərhədindən keçən bigramlar sayılmır).
- Barmaq xəritəsi standart toxunma-yazı qaydasıdır. Sütun 4 sol şəhadət, sütun 5–6 sağ şəhadət, sütun 9+ sağ çeçələdir.
- **Xərc modeli** (sadələşdirilmiş, Carpalx ruhunda):
  - `BASE[row][col]`: düymə başına baza səy (orta sıra şəhadət/orta barmaq = 0).
  - Eyni əllə ardıcıl basmada `SAME_HAND_PEN` = 0,3, üstəgəl `SFB_PEN` = 3,0 (eyni barmaq), üstəgəl `ROW_JUMP_PEN` = 1,5 (yuxarı↔aşağı).
  - `score = orta baza səy + orta bigram cəzası`.
- `anneal()`: simulated annealing, 4 seed × 60k iterasiya, top-600 bigram (kütlənin 99,6%-i). **Yığılmır**, bax 4-cü tapıntı. Yuxarı sərhəd üçün `sa_model.py` istifadə olunur.
- `greedy_swaps()`: QÜERTY-dən başlayaraq hər addımda ən faydalı cüt dəyişməni seçir.
- İşə salmaq: `python3 kbd_eval.py corpus.txt` (təxminən 1,5 dəqiqə). Windows-da: `python -X utf8 kbd_eval.py data/book.txt` (~1 dəq). `-X utf8` olmasa konsol `ə`-ni çap edə bilmir. Çıxış: `results/kbd_eval_book_log.txt`.

## Kod: analiz boru xətti

Hamısını işə salmaq üçün: `python -X utf8 run_all.py` (`--prep` ilə korpusları da hazırlayır). ~5 saat çəkir (16 nüvədə, 06.12.2026): korpus analizləri ~26 dəq, `power_sim.py` 2 saat 43 dəq, `study_design_checks.py` 1 saat 56 dəq. Hər skriptin çıxışı `results/<ad>_log.txt`-dədir. CSV-lər `utf-8-sig` kodlaşdırmasındadır (Excel üçün).

- `data_prep.py`: üç korpusu yükləyir (`data/raw/`, artıq varsa yenidən yükləmir) və `data/{book,comments,wiki}.txt` yaradır (`WIKI_SEED = 42`). Nəticə md5 ilə yoxlanılıb və təkrarlanır.
- `analysis.py`: 4 düzülüşü 3 korpusda `kbd_eval.metrics()` ilə qiymətləndirir. Burada `OPTIMAL` (v3, 06.12.2026), `OPTIMAL_V2` (təkrarlı korpusda tapılmış) və `OPTIMAL_V1` (köhnə) sabitləri saxlanılır. Çıxışlar: `metrics_long.csv`, `metrics_wide.csv`, `corpus_stats.csv`.
- `kcurve.py`: k = 0…12 acgöz dəyişmə (kitab korpusu, top-600), sonra 3 korpusda qiymətləndirmə. Çıxış: `kcurve.csv`.
- `sensitivity.py`: 27 cəza çəkisi kombinasiyası × 3 korpus. Çıxış: `sensitivity.csv`.
- `bootstrap.py`: hər mətn vahidi üçün kifayət edən statistikalar, 2000 təkrar (`SEED = 42`). Nöqtə qiymətinin `metrics()` ilə eyni olduğunu `assert` yoxlayır. Çıxış: `bootstrap_ci.csv`.
- `measured_cost.py`: İşeri–Ekşioğlu xərcləri, A və B variantları, köçürmə yoxlamaları, bootstrap CI, ölçülmüş xərclə k əyrisi. Çıxış: `measured_cost.csv`, `measured_kcurve.csv`.
- `sa_measured.py`: ölçülmüş xərclə SA (T0=0,5, 8 seed × 1 mln + 2-opt) və ILS yoxlaması (16 təsadüfi başlanğıc × 3000), acgöz dəyişmələr. Burada `anneal`, `polish`, `ils`, `greedy` istənilən xərc funksiyası ilə işləyir. Çıxış: `sa_measured.csv`, `sa_measured_layouts.txt`.
- `sa_model.py`: model xərci QAP formasında yazılır (`kbd_eval.score()` ilə eyniliyi `assert` olunur). v1-ə 2-opt tətbiq olunur, sonra SA (T0=0,02, 16 seed × 5 mln, paralel) və ILS yoxlaması aparılır. `analysis.OPTIMAL`-ın tapılan düzülüşlə eyni olduğunu `assert` yoxlayır. Çıxış: `sa_model.csv`, `sa_model_layouts.txt`.
  - T0 seçimi: 1 mln iterasiyada heç bir T0 yığılmadı. 5 mln iterasiyada T0=0,02 → 3/4 seed eyni nəticə; T0=0,005 → 1/4; T0=0,01 → 0/4.
- `plots.py`: `results/figures/` qovluğunda PDF, PNG və TIFF (300 dpi; TIFF PLOS üçün: RGB, LZW; şrift Arial, ≥ 8 pt). Qrafiklər: `fig_kcurve`, `fig_sfb` (CI ilə), `fig_key_heatmap`, `fig_finger_load`, `fig_tradeoff` (öyrənmə yükü və xərc, bir sütunluq; eyni əl seriyası 5-ci kateqorial rəngdədir, `#e87ba4`). LaTeX versiyasında `fig_finger_load` yoxdur (6 səhifəyə sığmaq üçün). Etiketlər ingiliscədir (`NAME`, `CORPUS` lüğətləri). Rəng hər düzülüşə bağlıdır və palitra yoxlanılıb. Cədvəl ekvivalentləri: `finger_load.csv`, `key_load.csv`.
- `power_analysis.py`: köhnə iştirakçı səviyyəli t-testi üçün ilkin güc analizi (qeyri-mərkəzi t paylanması; yalnız müqayisə üçün). Çıxış: `power_analysis.csv`. Cari dizaynın gücü `power_sim.py`-dədir.
- `make_stimuli.py`: yazı testi üçün 7 set × 15 cümlə (Vikipediya, `SEED = 2026`). Setlər bigram paylanması və SFB baxımından balanslaşdırılıb. Çıxış: `docs/stimuli/`, `results/bigram_classes.csv`.
- `make_baseline_block.py`: sessiya 0-ın 25 cümləlik baza bloku (altıncı rəy): sessiya 5 məlumatı ilə A/M bigram tipləri uyğunlaşdırılır (JS), sessiya 5 ilə 4+ hərfli ortaq söz yoxdur, iki hissə (13 + 12) tərkibcə balanslaşdırılıb; `EXCLUDE` — əl ilə atılan cümlələr. Çıxış: `docs/stimuli/baseline_block.csv`, `baseline_block_summary.csv`. `run_all.py`-də `make_stimuli`-dən sonra gəlir; `power_sim` indi `make_typing_test`-dən sonradır (stimul fayllarından asılıdır).
- `make_keyboards.py`: QÜERTY+6 klaviatura faylları (`keyboards/`). Mənbə KBDAZEL KLC-dir. Yaradılan fayllar geri oxunub yoxlanılır.
- `robustness.py`: model qeyri-müəyyənliyi (13-cü tapıntı). B: Table 6 xanalarına log-normal səs-küy; A: baza səyə normal səs-küy; hər σ üçün 1000 təkrar (`SEED = 42`). Bundan başqa, C_A ilə C_B arasında Spearman ρ və yerini dəyişən hərflərin basma payı hesablanır. Çıxışlar: `robustness.csv`, `cost_agreement.csv`, `moved_letters.csv`.
- `pusud_original.py`: PÜŞUD-un orijinal dizaynı ilə müqayisə (14-cü tapıntı). Fig. 1 = KBDAZST `assert`-i, SFB-də sait–samit payı, lər/lar düymələri ilə bütün düzülüşlər. Çıxışlar: `pusud_original.csv`, `pusud_cv_sfb.csv`.
- `learning_burden.py`: öyrənmə yükü (15-ci tapıntı): yerini dəyişən hərflərin basma payı, eyni barmaq / eyni əl / o biri əl bölgüsü, orta yerdəyişmə; acgöz və eyni əl k-əyriləri, PÜŞUD, Optimal; eyni əl +6 üçün dayanıqlıq (B səs-küyü, A səs-küyü, B′, 27 çəki). Çıxışlar: `learning_burden.csv`, `samehand_robustness.csv`.
- `pareto.py`: dəyişiklik–qazanc Pareto cəbhəsi (18-ci tapıntı). Çıxışlar: `pareto.csv`, `pareto_summary.csv`.
- `trigram_metrics.py`: SFS, rolls, redirects və SFS cəzası ilə həssaslıq (17-ci tapıntı). Çıxış: `trigram_metrics.csv`.
- `dhakal_cost.py`: xərc modeli C (19-cu tapıntı). Ağır hissə (zip-dən oxuma, ~1 dəq) `data/dhakal_iki_hist.npz`-də keşlənir. Çıxışlar: `cost_c.csv`, `cost_c_agreement.csv`, `cost_c_matrix.csv`, `cost_c_practice.csv`.
- `power_sim.py`: simulyasiya əsaslı güc analizi (20, 24, 26, 28–32-ci tapıntılar). Çıxışlar: `power_sim.csv`, `power_sim_anchor.csv`, `power_model_pred.csv`, `power_model_sim.csv`, `power_min_effect.csv`, `min_effect_basis.csv`, `power_enriched.csv` (~16 dəq), `power_h1_models.csv` və `stimulus_sampling.csv` (~58 dəq), `power_h1_predicted.csv` (29-cu tapıntı, ~15 dəq), `power_sequential.csv` və `sesoi_calibration.csv` (31–32-ci tapıntılar); bütün `power_sim.py` 24.11.2026-da ~2 saat çəkdi.
- `lmm.py`: H1 üçün çarpaz təsadüfi effektli qarışıq model (REML, lme4 forması). `analyze_study.py` və `power_sim.py` istifadə edir; `tests/test_lmm.py` statsmodels MixedLM ilə tutuşdurur (statsmodels yalnız bu test üçün lazımdır).
- `reviewer_checks.py`: beşli rəyin yoxlamaları (33-cü tapıntı), ~30 s. Çıxışlar: `cost_a_decomposition.csv`, `cost_a_breakeven.csv`, `greedy_rederived.csv`, `cost_b_alternation.csv`, `cost_c_extra.csv`, `gap_closed_all.csv`, `layout_metrics_extra.csv`, `sfs_top_trigrams.csv`, `sfs_summary.csv`, `qap_bounds.csv`, `class_alternation.csv`.
- `revision_checks.py`: ikinci beşli rəyin və son panelin yoxlamaları (36–37-ci tapıntılar), ~3 dəq. Çıxışlar: `candidates.csv` (milli hərflər daxil), `continuations.csv`, `matched_loads.csv`, `matched_tolerance.csv`, `cost_b_scenarios.csv`, `cost_b_scenarios_layouts.csv`, `cost_c_countfill.csv`, `ergonomics.csv`, `us_qwerty.csv`; ~4,5 dəq. `run_all.py`-də `reviewer_checks`-dən sonra gəlir.
- `study_design_checks.py`: H1-in əl alternasiyası ilə qarışıqlığı — real sıfır, SESOI və proqnoz ssenariləri, əsas və kovariatlı model (33-cü tapıntı; `power_sim.py`-dən sonra, 16 nüvədə ~1 saat 56 dəq). Çıxış: `study_design_checks.csv`.
- `kswap_optimal.py`: ən yaxşı k-dəyişmə axtarışı (12-ci tapıntı). Təxminən 11 dəqiqə çəkir (16 nüvədə, 06.12.2026). Çıxışlar: `kswap_optimal.csv`, `kswap_best6.csv`, `kswap_optimal_layouts.txt`.
- `analysis.py` həm də `sfb_top_bigrams.csv`-ni yazır: hər düzülüş və korpus üçün ən böyük 10 SFB bigramı. Draft §4.1-dəki `ar 1,82%` və s. buradan gəlir.
- **`tests/check_paper_numbers.py`**: draft, LaTeX, CLAUDE.md, plan və ön qeydiyyatdakı rəqəmləri `results/` fayllarına qarşı yoxlayır (743 yoxlama, 22.12.2026). Bunlara cədvəllər sətir-sətir, mətn iddiaları və məntiqi iddialar daxildir. `run_all.py`-nin son addımıdır. **Mətndə rəqəm dəyişəndə və ya yeni rəqəm əlavə ediləndə yoxlayıcıya da əlavə et.**

## Sənədlər və materiallar

- **`docs/MENIM_ISLERIM.md`**: müəllifin addım-addım iş siyahısı. Hansı işlərin müəllifə qaldığı burada yazılıb.
- `docs/user_study_plan.md` (+ `.docx`): istifadəçi testi planı. Subyekt daxili dizayn, 7 sessiya, iki mərhələli ardıcıl dizayn (aralıq analiz n = 25, yekun n = 40; p həddi 0,0132 / 0,0450). Əsas test (H1, H1b): token səviyyəsində log(IKI) üzrə qarışıq modeldə sinif × sessiya əmsalı, t(n − 1) ilə; A/M median nisbəti testi əlavədir (aşağıya bax).
- `docs/preregistration.md`: OSF ön qeydiyyat mətni (ingiliscə).
- `docs/ethics/`: məlumat vərəqəsi, razılıq forması, ilkin anket, etika komitəsinə müraciətin xülasəsi (`.md` və `.docx`).
- `docs/stimuli/`: test setləri (7 × 15), `sets_summary.csv`, məşq hovuzu `practice.csv` (400). Hamısı insan gözü ilə yoxlanmalıdır.
- `study/typing_test.html`: oflayn yazı testi (versiya 1.1: sessiya 0-da testdən sonra 60 s məcburi fasilələrlə baza bloku, `phase: "baseline"`, `block: 1/2`). Şablonu `study/typing_test_template.html`-dir, faylı `make_typing_test.py` yaradır.
  - jsdom testi: `tests/e2e_typing_test.js`.
  - **Real Chrome testi:** `tests/browser_typing_test.js` (puppeteer-core). Düymələr CDP ilə göndərilir, fayl yükləmə real şəkildə yoxlanılır. Sessiya 0 və 3, səhv düzəltmə və düzülüş xəbərdarlığı — hamısı OK. Ekran görüntüləri: `docs/ethics/screenshots/`.
- `tests/validate_keylayout.py`: macOS faylını Apple-ın TN2056 DTD-sinə (`tests/KeyboardLayout_TN2056.dtd`) və qaydalarına qarşı yoxlayır — OK. Real Mac-də sınanmayıb.
- `analyze_study.py`: test məlumatının təhlili. `tests/test_analyze_study.py` onu süni məlumatla yoxlayır (`tests/simulate_study.py`).
  - **Bigram sinifləri:** A — SFB olmaqdan çıxır; B — yeni SFB olur; M — yerini dəyişən hərf var, SFB statusu dəyişmir; S — qalanlar.
  - A və B bigramlarının hamısında yerini dəyişən hərf var. Ona görə müqayisə qrupu M-dir (mətnin 72,43%-i), S deyil: belə olanda tanışsızlıq effekti ayrılır.
- `keyboards/README.md`: Windows, Linux və macOS üçün quraşdırma təlimatı.
- `paper/draft.md`: ingiliscə məqalə, **yeganə mənbə mətn** (v0.8, hədəf IJIE; jurnaldan asılı olmayan struktur: Highlights, Declarations, Appendix A/B).
- `paper/ijie/`: IJIE (Elsevier) versiyası. `build_ijie.py` draft.md-dən yığır (əl ilə redaktə etmə): `manuscript.tex/.pdf` (elsarticle, preprint 12pt, müəllif-il istinadları, elsarticle-harv; 35 səhifə, 37 istinad; fiqurlar mətndə; 9+ sütunlu cədvəllər `\scriptsize`; böyük Ə çevrilmiş və böyüdülmüş `e` ilə çəkilir, çünki T1 şriftində Ə yoxdur), `highlights.txt`, `highlights.docx`, `figures/Figure_1–5.pdf/.tif`, `ijie_submission.zip`; `cover_letter.md`, `submission_notes.md`. `run_all.py` onu yoxlayıcıdan əvvəl işə salır; yoxlayıcı hash ilə draft.md-nin cari halından yığıldığını yoxlayır.
- `paper/plos/`: PLOS ONE versiyası (arxiv, v0.5 anına aiddir; draft-da "Appendices" adı dəyişdiyi üçün `build_plos.py` artıq işləmir, köməkçi funksiyaları `build_ijie.py` istifadə edir). `build_plos.py` draft.md-dən yığır (əl ilə redaktə etmə): `manuscript.tex/.pdf` (19 səhifə), `figures/Fig1–5.tif`, `S1_Appendix.pdf`, `S2_Appendix.pdf`, `plos_submission.zip`. Şablon: `plos_latex_template.tex`, `plos2025.bst` (PLOS v3.8). `cover_letter.md` və `submission_form.md` (forma bəyanatları, TODO-lar müəllifə). Yoxlayıcı manuscript.tex-in draft.md-nin cari halından yığıldığını hash ilə yoxlayır.
- `paper/latex/main.tex`: köhnə, qısa IEEE konfrans versiyası (arxiv; 8 səhifə; hədəf deyil). `paper/overleaf_ieee.zip`: onun arxivi.
- `README.md`, `LICENSE` (kod MIT, data mənbə lisenziyaları ilə), `CITATION.cff`, `.gitignore` (`data/study/` heç vaxt əlavə edilmir).

## Ədəbiyyat (mütləq istinad)

- Abbasov A. M., Hajiyev A. H., Afandiyev G. J. (2009). Statistical approach for an optimal placement of the letters of different alphabets on a computer keyboard. *Applied and Computational Mathematics* 8, 36–41. (PÜŞUD-un elmi əsası)
- Yılmaz A.E., Çiçek E. (2016). Optimized Rearrangements of Turkish Q and F Keyboards… *Hittite J. Sci. Eng.* 3(1), 23–28. DOI 10.17350/HJSE19030000028. (minimal swap ideyası, Türk Q: orta sıra 43,9% → 60,6%)
- İşeri A., Ekşioğlu M. (2015). Estimation of digraph costs for keyboard layout optimization. *Int. J. Industrial Ergonomics* 48, 127–138. DOI 10.1016/j.ergon.2015.04.006. (ölçülmüş digraph xərcləri, Türk I-layout)
- Onsorodi A.H.H., Korhan O. (2020). Application of a genetic algorithm to the keyboard layout problem. *PLOS ONE* 15(1): e0226611.
- Nivasch K., Azaria A. (2023). Keyboard Layout Optimization and Adaptation. *Int. J. on AI Tools* 32(5). (300 nəfərlik adaptasiya təcrübəsi)
- Klein A. (2026). Optimizing Comfortable Keyboard Layouts Using Human Typing Preferences and Language-Dependent n-Grams: The Engram Study. *Int. J. Human–Computer Interaction*, 1–30 (onlayn 21.05.2026). DOI 10.1080/10447318.2026.2665409. Məlumat Crossref API-dən götürülüb, tam mətn oxunmayıb.
- Wagner et al. (2003), *J. Engineering Design* 14, 187–208 (Ant Colony); Malas et al. (2008), Arabic GA; Deshwal & Deb (2006), Hindi GA.
- Turkish F-keyboard (Yener, 1955) və Türk E-layout (2014).
- MacKenzie I.S., Soukoreff R.W. (2003), Phrase sets…, *CHI EA*; Soukoreff R.W., MacKenzie I.S. (2003), Metrics for text entry research…, *CHI* (istifadəçi testi üçün).

## Növbəti tapşırıqlar (prioritet sırası ilə)

1. [x] **Üçüncü korpus**: Vikipediya (CC BY-SA 4.0, 10 mln hərf). Xərc və SFB sıralaması 3 korpusda dəyişmir. İstəyə görə: xəbər korpusu.
2. [x] **Xərc modelini ölçülmüş data ilə yoxla**: İşeri–Ekşioğlu Table 6 ilə sıralama 3 korpusda və 2 variantda dəyişmir. Ölçülmüş xərclə SA aparıldı (142,80 ms) və ILS ilə təsdiqləndi (16/16).
3. [x] **Bootstrap / güvən intervalları**: bütün metriklər və cütləşmiş fərqlər üçün.
4. [x] **k dəyişmə əyrisi**: k = 0…12, model və ölçülmüş xərclə. Qrafik: `fig_kcurve`.
5. [x] **Qrafiklər**: `fig_kcurve`, `fig_sfb`, `fig_key_heatmap`, `fig_finger_load`. İstəyə görə: ölçülmüş xərc üçün də qrafik.
6. [x] **Draft** (ingiliscə): `paper/draft.md`. Növbəti addım: müəllifin yoxlaması, PÜŞUD tarixçəsi üçün mənbələr, sonra hədəf jurnalın şablonuna köçürmək.
7. [x] **İstifadəçi testi planı**: plan, stimullar, yazı testi proqramı, analiz skripti (testlərlə), etika sənədləri, OSF mətni hazırdır. Müəllifə qalan işlər `docs/MENIM_ISLERIM.md`-dədir.
8. [x] **Klaviatura faylları**: `keyboards/` (MSKLC `.klc`, xkb, macOS `.keylayout`). Hər platformanın öz aləti ilə yoxlanılıb:
   - **Windows:** `kbdutool` 3.40 ilə yoxlanılıb və DLL-ə yığılıb. Xəbərdarlıqlar orijinal KBDAZEL ilə eynidir. DLL cədvəlləri `tests/verify_kbd_dll.py` ilə oxunub. Nəzarət testi: orijinal DLL 12 hərfdə xəta verir.
   - **Linux:** `xkbcli` 1.7.0 ilə kompilyasiya olunub (Docker, Alpine 3.20) və `tests/verify_xkb_keymap.py` ilə yoxlanılıb: 32 hərf + 385 digər düymə.
   - **macOS:** TN2056 DTD-yə uyğundur.
   - **Windows quraşdırması (03.11.2026, müəllifin kompüteri):** müəllifin icazəsi ilə skriptlərlə quraşdırılıb.
     - Skriptlər: `keyboards/windows/install_system.ps1` (UAC ilə) və `install_user.ps1`; geri qaytarmaq üçün `uninstall_*`.
     - Qeydiyyat: KLID `a001042c`, Layout Id `00d6`, DLL-lər `build/amd64` və `build/wow64`-dədir.
     - Dil siyahısı əvvəl yalnız en-US idi. İndi en-US və az-Latn (Azeri Latin + QÜERTY+6) var. Ehtiyat nüsxə: `%LOCALAPPDATA%\QWERTY6\languages_before.json`.
     - `tests/verify_installed_layout.py` Windows API (ToUnicodeEx) ilə yoxlayıb — OK. Gidiş-dönüş testi də keçib.
     - PowerShell 5.1 xüsusiyyəti: `Get-WinUserLanguageList` boru ilə və ya `foreach ($x in <əmr>)` ilə elementlərə bölünmür. Siyahını əvvəlcə dəyişənə yazmaq lazımdır.
   - **Real yazı testi** (`tests/verify_typing_notepad.py`, müəllifin istəyi ilə). Notepad açılır və Win+Space ilə QÜERTY+6 seçilir, çünki Win11 Notepad-ı `WM_INPUTLANGCHANGEREQUEST`-i qəbul etmir. Sonra SendInput ilə skan-kodlar göndərilir.
     - Nəticə: cümlə hərfi-hərfinə düzgündür (Ə, İ, I, @, ₼ daxil); Ctrl+A (fiziki K) + Ctrl+C işləyir; Azeri Latin ilə nəzarət testi gözlənilən kimidir. OK.
     - Test sonda düzülüşü, panonu və Notepad-ı bərpa edir.
     - Qeyd: Win11 Notepad-ının avtomatik düzəlişi "azərbaycan" sözünü "Azərbaycan" edir, adi düzülüşdə də. Bu, düzülüşün xətası deyil.
9. [x] Model SA-nın v1 → v2 dəyişikliyini müəllif təsdiqlədi (04.11.2026). Məqalədə Optimal = v2-dir.
10. [x] **Ən yaxşı k-dəyişmə** (`kswap_optimal.py`, 12-ci tapıntı). Müəllif QÜERTY+6-nı saxlamağı seçdi. Məqaləyə §4.7 və Table 4 əlavə olundu.
11. [x] **Rəqəm yoxlayıcısı** (`tests/check_paper_numbers.py`, 22.12.2026-da 743 yoxlama). Tapdığı və düzəldilən səhvlər:
    - "bütün cütləşmiş fərqlər əhəmiyyətlidir" iddiası səhv idi: kitabda QÜERTY+6 − PÜŞUD sol əl fərqi CI [−0,04; 0,04];
    - SFB CI yarım-eni 0,08 deyil, 0,07-dir;
    - ölçülmüş k əyrisinin minimumu şərhdə k=9-dadır, "11 və 12-ci dəyişmələr artırır" ifadəsi dəqiqləşdirildi;
    - ən yaxşı 6-nın B xərci "eyni" deyil, "praktik olaraq eyni"dir (0,004 ms fərq);
    - LaTeX-də çeçələ fərqinin işarəsi draft ilə uyğunlaşdırıldı.
12. [x] **Sıfırdan təkrar** (03.11.2026): boş qovluqda yalnız mənbə fayllarla `run_all.py --prep`, 15 addımın hamısı OK, ~23 dəq.
    - Xam korpuslar bayt-bayt eyni yükləndi.
    - 43 çıxış faylı (data, CSV, stimullar, klaviatura faylları, yazı testi, PNG) bayt-bayt eynidir.
    - Fərqlər yalnız loglardakı qovluq yolunda və PDF-lərin `CreationDate` sahəsindədir. `kswap_best6.csv`-də B xərci 4 onluq rəqəmlə yazılır (yeni).
13. [x] **Stimul süzgəci**: xüsusi adlar, kitab lüğəti (≥3), həssas mövzular, türkcə sözlər; 22 916 → 2 313 namizəd. Plan, ön qeydiyyat, MENIM_ISLERIM yeniləndi. Brauzer testləri (Chrome və jsdom) yeni stimullarla keçdi, ekran görüntüləri yeniləndi. Müəllif yenə də bütün cümlələri oxumalıdır.

## Hədəf nəşrlər

- **Qərar (müəllif, 06.12.2026): konfrans yox, jurnal.** Müəllif "qəşəng elmi iş" istəyir; IEEE AICT və digər konfranslar ötürülür, səhifə limiti (IEEE versiyası 8 səhifə) artıq məhdudiyyət deyil. `paper/draft.md` əsas mətndir; `paper/latex/` (IEEE) jurnal seçiləndən sonra həmin jurnalın şablonuna köçürüləcək.
- **Köhnə 1-ci mərhələ variantları (ötürülür):** IEEE AICT (Bakı), Hittite J. Sci. Eng. / DergiPark, *Applied and Computational Mathematics*.
- **2-ci mərhələ (yazı testi ilə):** PLOS ONE, *Int. J. on Artificial Intelligence Tools*.
- **Q1 (Int. J. Industrial Ergonomics):** yalnız ölçülmüş xərclər və ciddi istifadəçi testi ilə realdır.
- **Ən uyğun namizədlər (06.11.2026, dördüncü rəy):** IJIE və IJHCI. Jurnalı tez seçmək lazımdır, çünki struktur, uzunluq və istinad üslubu ondan asılıdır.
- **Nəşr yolu: A, hədəf IJIE (06.12.2026).** Müəllif ödənişsiz jurnal istəyir, ona görə PLOS ONE (APC var) çıxarıldı. Hədəf *International Journal of Industrial Ergonomics*-dir: abunə yolu ödənişsizdir, cost B-nin mənbəyi (İşeri & Ekşioğlu 2015) oradadır. Ehtiyat variantlar (hamısı ödənişsiz): IJHCI, Behaviour & IT, IJAIT, Hittite JSE (diamond OA, ESCI; DergiPark-da yoxlanılıb). İstifadəçi testi ayrıca 2-ci məqalə olacaq. C (konfrans) çıxarıldı. Variantlar:
  - **A (Claude-un tövsiyəsi).** İndi simulyasiya məqaləsi PLOS ONE və ya IJAIT-ə göndərilir, istifadəçi testi isə ayrıca 2-ci məqalə olur və HCI/erqonomika jurnalına gedir. Bu yolda AICT ötürülür, ki "əvvəlcədən dərc" problemi yaranmasın.
    - Presedentlər: Onsorodi və Korhan (2020) simulyasiya ilə PLOS ONE-da çıxıb; Nivasch və Azaria (2023) IJAIT-də.
    - Lazım olanlar: PLOS formatı, Vancouver istinad üslubu, data availability bəyanatı, GitHub və Zenodo DOI, APC.
  - **B.** İstifadəçi testini gözləyib bir güclü məqalə (IJHCS, IJHCI, IJIE).
  - ~~**C.** Əvvəl AICT, sonra genişləndirilmiş jurnal versiyası.~~ (müəllif istəmir, 06.12.2026)
  - Yüksək səviyyəli HCI jurnallarının istifadəçi testi olmadan risk olmasının səbəbləri: yenidən öyrənmə və interferensiya ölçülməyib; iki xərc modelinin uyğunluğu ortadır (ρ = 0,55–0,69).

## Məhdudiyyətlər (rəyçi soruşacaq)

- Xərc modeli empirik kalibrasiya olunmayıb. SFB və sıra faizləri isə modeldən asılı olmayan xam ölçülərdir. Qismən cavab: ölçülmüş İşeri–Ekşioğlu xərcləri ilə də eyni sıralama alınır.
- İşeri–Ekşioğlu xərclərinin öz məhdudiyyətləri var:
  - 7 iştirakçı;
  - vuruş istiqaməti nəzərə alınmır (matris simmetrikdir);
  - alternasiya xərcləri ölçülməyib, Salthouse (1984) əsasında törədilib;
  - Table 6 ilə Table 3 arasında 10 xanada >5 ms uyğunsuzluq var.
- Optimal düzülüşlər "tapılmış ən yaxşı" düzülüşlərdir, qlobal optimum sübut olunmayıb (QAP, n = 32). Hər ikisi iki müstəqil metodla (SA və ILS, təsadüfi başlanğıclar) təkrar tapılıb.
- Bootstrap yalnız korpus daxilindəki seçim qeyri-müəyyənliyini ölçür. Kitab korpusunda kitab mənsubiyyəti itdiyi üçün vahid cümlədir, bu da CI-ni bir qədər dar göstərə bilər.
- Kiçiltmə qaydası (06.11.2026-dan): `kbd_eval.az_lower` Azərbaycan qaydasını tətbiq edir (I → ı, İ → i). Böyük `I` şərhlərdə hərflərin 0,072%-i, vikidə 0,088%-idir, kitabda yoxdur. Şərhlərdə `I` çox vaxt `İ` əvəzinə yazılır (ingilis klaviaturası); alternativ qayda (I → i) ilə ən böyük fərq 0,09 faiz bəndidir (`analysis.py` → `corpus_stats.csv`). Bu dəyişiklik kitab rəqəmlərinə təsir etmir, şərh və viki rəqəmləri 2-ci onluqda dəyişib.
- Vikipediya nümunəsi müəllif tərəfindən müəyyən edilmiş süzgəclərlə seçilib (bax: Data bölməsi).
- Rəqəmlər, durğu işarələri və Shift nəzərə alınmayıb.
- Mobil (baş barmaqla) yazı ayrıca problemdir və bu işin əhatəsinə daxil deyil.
- Hələlik istifadəçi testi aparılmayıb.
