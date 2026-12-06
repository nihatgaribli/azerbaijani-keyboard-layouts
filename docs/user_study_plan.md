# İstifadəçi testi planı: QÜERTY+6 düzülüşünün öyrənilməsi və yazı sürəti

*Layihə:* Azərbaycan dili üçün klaviatura düzülüşlərinin korpus əsaslı müqayisəsi
*Hazırlayan:* Nihat Garibli (BDU)
*Versiya:* qaralama, 24.11.2026 (yeddinci rəydən sonra: əsas test qarışıq modeldir, sessiya 0-da baza bloku, iki mərhələli ardıcıl dizayn 25/40). Məlumat toplanmazdan əvvəl OSF-də ön qeydiyyatdan (pre-registration) keçirilir.

## 1. Məqsəd

Simulyasiyanın nəticəsi belədir: adi QÜERTY-Az düzülüşündə 6 cüt hərf dəyişməsi (`f↔n, a↔k, j↔ə, m↔ü, e↔y, h↔i`) eyni barmaqla ardıcıl basmaların (SFB) payını 7,68%-dən 4,17%-ə endirir. Bu dəyişiklik ölçülmüş digraph xərcləri ilə (İşeri və Ekşioğlu, 2015) orta interkey vaxtını 170,5 ms-dən 153,8 ms-ə qədər qısaldır (kitab korpusu).

Test bu proqnozların real yazıda özünü göstərib-göstərmədiyini yoxlayır:

1. On barmaqla yazanlar QÜERTY+6-nı 5 sessiyada nə qədər öyrənə bilirlər?
2. SFB olmaqdan çıxan bigramlar həqiqətən daha sürətli yazılırmı? Bu, mexanizmin yoxlanmasıdır.
3. Yeni düzülüşü öyrənmək adi QÜERTY-də yazmağa mane olurmu (interferensiya)?

## 2. Fərziyyələr

- **H1 (mexanizm, əsas fərziyyə).** QÜERTY+6 ilə yazarkən **A sinfi** bigramların interkey intervalı (IKI) **M sinfi** bigramlarınkına nisbətən qısalır.
  - **A sinfi:** QÜERTY-Az-da SFB olub QÜERTY+6-da SFB olmayan bigramlar. 62 bigram, kitab mətninin 5,72%-i. Ən tez-tez rast gələnləri: `ki, un, aq, qa, ik, nu, ed, az`.
  - **M sinfi:** yerini dəyişən 12 hərfdən (`a e f h i j k m n y ü ə`) ən azı birini daxil edən, amma SFB statusu dəyişməyən bigramlar. 466 bigram, mətnin 72,43%-i.
  - **Niyə M?** A və B bigramlarının **hamısında** yerini dəyişən hərf var. Yeni yerin tanışsızlığı onları yavaşladır. M sinfi eyni tanışsızlığa malikdir, fərq yalnız SFB statusundadır. Ona görə A/M nisbəti SFB effektini tanışsızlıqdan ayırır. **Amma alternasiyadan ayırmır** (beşli rəy): A bigramlarında əl alternasiyası 0%-dən 90,18%-ə, M-də isə 50,51%-dən 77,49%-ə qalxır (`results/class_alternation.csv`), ona görə H1 SFB-nin aradan qalxması ilə alternasiyanın artımının birgə təsirini ölçür (§3e).
  - **Müqayisə (əsas test):** token səviyyəsində log(IKI) üzrə qarışıq modeldə sinif (A/M) × sessiya (S0/S5) əmsalı (§6). Eyni iştirakçının sessiya 0 (QÜERTY) və sessiya 5 (QÜERTY+6) nəticələri müqayisə olunur. İştirakçı səviyyəsində log(median IKI_A / median IKI_M) dəyişməsi (Δ) yalnız əlavə göstəricidir.
- **H1b.** **B sinfi** bigramlarda nisbi IKI (B/M) uzanır. B sinfi QÜERTY+6-da yeni SFB olan bigramlardır: 60 bigram, mətnin 2,21%-i, məsələn `ha, ah, fə, fi`. Bu, H1-in güzgü əksidir və eyni mexanizmi təsdiqləyir. H1b də əsas fərziyyədir: H1 ilə eyni analizdə və eyni hədlə yoxlanılır.
- Əlavə olaraq, yerini dəyişən hərfi olmayan bigramlarla (S sinfi: 379 bigram, mətnin 19,59%-i) müqayisə də hesabatda verilir. Bu müqayisə tanışsızlıqla qarışıqdır, ona görə əsas test deyil.
- **H2 (öyrənmə).** QÜERTY+6 ilə yazı sürəti (WPM) 1–5-ci sessiyalarda artır. Səhv dərəcəsi isə azalır.
- **H3 (interferensiya, kəşfiyyat xarakterli).** 6-cı sessiyada QÜERTY ilə yazı sürətinin bazadan (sessiya 0) fərqi qiymətləndirilir; istiqamətli proqnoz yoxdur, fərq və 95% CI verilir.

> H2-dən gözlənilən nəticə QÜERTY+6-nın 5 sessiyadan sonra QÜERTY-ni ötməsi deyil. İştirakçılar QÜERTY-dən illərdir istifadə edirlər. Məqsəd öyrənmə əyrisini və mexanizmi göstərməkdir.

## 3. İştirakçılar və nümunə ölçüsü

- BDU tələbələri. **İki mərhələli ardıcıl dizayn:** aralıq analiz sessiya 0 və 5-i etibarlı olan 25 iştirakçıdan sonra, yekun analiz 40-da (§3c).
- **Daxil olma şərtləri:** on barmaqla (toxunma üsulu ilə) yazmaq və QÜERTY-Az-da ən azı 25 WPM sürət. Bunlar sessiya 0-da yoxlanılır (WPM ölçülür, barmaq istifadəsini tədqiqatçı müşahidə edir). Simulyasiya toxunma üsulunu fərz edir, iki barmaqla yazanlarda SFB anlayışının mənası yoxdur.
- **Xaric olma şərtləri:** 18 yaşdan kiçik olmaq; son 6 ayda əl, bilək və ya çiyində ağrı və ya zədə; əvvəllər PÜŞUD və ya başqa alternativ düzülüşdə yazmış olmaq.

### 3a. Gözlənilən effekt və ən kiçik maraqlı effekt (SESOI)

- **Model proqnozu.** Təmizlənmiş C matrisi stimul setlərinə tətbiq edilib: median log(IKI_A/IKI_M) göstəricisinin küysüz proqnozu sessiya 0 → 5 üçün −0,101-dir (xam C −0,311, B −0,223). Protokolun tam simulyasiyasında (log-IKI küyü 0,55) bu proqnoz əsas testin (qarışıq model, test + məşq + blok) əmsalının ortasına uyğundur: −0,163. Bu rəqəmlər bərabər məşq şəraitinə aiddir; sessiya 5-də düzülüş hələ yenidir və hərfin yerini xatırlamaq effektin bir hissəsini örtə bilər.
- **SESOI = əsas testin əmsalı −0,05** (log vahidi): A bigramı M-ə nisbətən 10,9 ms sürətlənir (A sinfinin median IKI-si 222,9 ms; küysüz median proqnozu −0,1012-yə uyğun 21,5 ms başqa miqyasdadır və SESOI ilə müqayisə üçün istifadə olunmur), orta bigram başına 0,62 ms. Eyni miqyasda bu, simulyasiya olunmuş proqnozun 0,31 qatıdır (`results/sesoi_calibration.csv`). Əvvəl "proqnozun yarısı" yazılırdı (0,494 × −0,1012); bu, iki miqyası qarışdırırdı (müşahidə olunan −0,05 ilə küysüz proqnoz). SESOI praktik sürət fərqi kimi yox, mexanizm meyarı kimi seçilib. Güc simulyasiyalarında effekt elə miqyaslanır ki, əmsalın ortası −0,05 olsun (k = 0,3252; köhnə, median göstəricisi üzrə kalibrasiya: k = 0,3574, orada əmsalın ortası ≈ −0,056 idi).

### 3b. Əsas test niyə qarışıq modeldir

- **Effekt setin tərkibindən asılıdır, ölçüsündən yox (altıncı rəy; `results/stimulus_sampling.csv`).** Küysüz hesablamada (köhnə SESOI üçün miqyaslanmış matris, k = 0,3574; 1000 təsadüfi set cütü) median göstəricisinin ortası 15 və 30 cümlə ilə praktik olaraq eynidir (−0,0384 və −0,0375), yəni kiçik nümunədə medianın sistematik sürüşməsi yoxdur. Amma set cütləri arasında SD 0,012–0,013-dir. Düzülüş dəyişmədikdə (həqiqi Δ = 0) belə, yalnız setlərin fərqli olması SD 0,009–0,012 verir. Simulyasiyada (`results/power_h1_models.csv`, düzülüş dəyişmir, n = 25, 400 təkrar) median testi H0-ı 0,045–0,268 tezliklə rədd edir (bir təsadüfi 30 cümləlik set cütündə 0,268), qarışıq model isə 0,028–0,052. İki izah yoxlanılıb: kiçik nümunədə medianın sistematik sürüşməsi və setin tərkibi. İkincisi doğrudur: nəticə hansı bigramların setə düşməsindən asılıdır. Bigramın təsadüfi sessiya meyli olan qarışıq model bunu birbaşa modelləşdirir. Ona görə **əsas test qarışıq modeldir**.
- **Qarışıq model, məşq cümlələri və baza bloku ilə güc (sabit n, α = 0,05)** (köhnə kalibrasiya: median Δ ≈ −0,05, əmsal ≈ −0,055; cari setlər, τ_γ ∈ {0; 0,5}, 400 təkrar; H0 sütunu τ_γ = 0,5). Bu cədvəl testləri və məlumat variantlarını müqayisə edir; cari dizaynın gücü §3c-dədir:

| Məlumat | Test | Güc, n = 25 | Güc, n = 40 | H0-da rədd, n = 25 |
|---|---|---|---|---|
| yalnız test cümlələri | median | 0,29–0,34 | 0,50–0,54 | 0,050 |
| | qarışıq model, t(n − 1) | 0,28–0,29 | 0,41–0,44 | 0,033 |
| + sessiya 5 məşqinin ilk 25 cümləsi | median | 0,49–0,52 | 0,68–0,72 | 0,058 |
| | qarışıq model, t(n − 1) | 0,47–0,49 | 0,66 | 0,045 |
| + sessiya 0 baza bloku (25 cümlə) | median | 0,64–0,69 | 0,83–0,85 | 0,045 |
| | qarışıq model, t(n − 1) | 0,70–0,71 | 0,85–0,87 | 0,052 |

  Qarışıq modelin orta əmsalı −0,051 ilə −0,056 arasındadır, yəni median göstəricisi ilə eyni miqyasdadır. Wald statistikası normal paylanma ilə (z) H0-da 0,030–0,068 rədd edir, baza bloku ilə 0,068-ə qədər, yəni bir az liberaldır. t paylanması ilə (sərbəstlik dərəcəsi n − 1) isə 0,028–0,052. Ona görə əsas test t(n − 1) ilə aparılır. Proqnozlaşdırılan effektdə (Δ ≈ −0,10, `results/power_h1_predicted.csv`) bu testin gücü n = 25 ilə 0,83–0,84 (yalnız test), 0,99–1,00 (+ məşq) və 1,00 (+ məşq + blok).
  Nəticə: sessiya 5 məşqinin sabit ilk 25 cümləsi heç bir sessiyanı uzatmadan, sessiya 0 baza bloku isə yalnız sessiya 0-ı uzatmaqla (25 WPM ilə ≈ 11,2 dəq yazı + 2 dəq fasilə; sessiya 0 ≤ 45 dəq) gücü artırır; məşq sessiyaları (1–5) dəyişmir. Məşq cümlələri bütün iştirakçılar üçün eynidir (`make_typing_test.py`, məşq sırası sabitdir); 20 WPM ilə 15 dəqiqədə 26 cümləyə çatılır, ona görə 20 WPM-dən sürətli yazan hər kəs ilk 25-i yazır, daha yavaş yazan çatdığı cümlələrlə daxil olur.

### 3c. Cari dizayn: iki mərhələli ardıcıl dizayn (`power_sim.sequential` → `results/power_sequential.csv`)

- Aralıq analiz 25 iştirakçıdan sonra (sessiya 0 və 5 etibarlı), yekun analiz 40-da. α Lan–DeMets O'Brien–Fleming tipli funksiya ilə bölüşdürülür: informasiya payı 25/40 = 0,625, nominal iki tərəfli p həddi aralıqda 0,0132, yekunda 0,0450 (kumulyativ α = 0,05). Aralıqda yalnız effektivlik üçün dayanılır (H1 əmsalı mənfi və p < hədd), boşluq (futility) üçün dayanma yoxdur; başqa nəticə "davam et" deməkdir.
- **İşə götürmə 40-a çatmasa:** yekun analiz çatılan n ilə aparılır; aralıqda faktiki istifadə olunan hədd saxlanılır, yekun hədd isə ümumi α = 0,05 olsun deyə həqiqi korrelyasiya √(25/n) ilə həll edilir (`analyze_study.seq_p_bound`; məs. n = 30-da 0,0486). 25 və ya daha az iştirakçıya çatılarsa, α = 0,05 ilə tək analiz aparılır.
- **Aralıq analiz zamanı artıq qoşulmuş iştirakçılar** bütün sessiyaları tamamlayır. Tədqiqat aralıqda dayanarsa, təsdiqedici qərar ilk 25 etibarlı iştirakçıya əsaslanır, qalanların məlumatı ayrıca verilir.
- **Simulyasiya** (eyni qarışıq model, test + məşq + blok; hər ssenari üçün 1000 təkrar, H0 üçün 2000; H0 τ_γ = 0,5, digərləri τ_γ ∈ {0; 0,5}; SESOI sətrində effekt əmsalın ortası −0,05 olacaq şəkildə miqyaslanıb, simulyasiyada yekun n-də orta əmsal −0,0507 … −0,0504):

| Ssenari | 25-də dayanma | Gözlənilən n | Dəstəklənir | Qeyri-müəyyən | Maraq doğuran effekt yoxdur | Sabit n = 25 | Sabit n = 40 |
|---|---|---|---|---|---|---|---|
| H0 (Δ = 0) | 0,006 | 39,9 | 0,023 | 0,000 | 0,977 | 0,044 | 0,047 |
| SESOI (əmsal = −0,05) | 0,296–0,326 | 35,1–35,6 | 0,779–0,816 | 0,174–0,197 | 0,010–0,024 | 0,609–0,643 | 0,797–0,829 |
| proqnoz (k = 1) | 0,978–0,985 | 25,2–25,3 | 1,000 | 0,000 | 0,000 | 1,000 | 1,000 |

  H0 sətrində "Dəstəklənir" yalnız mənfi istiqamətdə rəddir; iki tərəfli ümumi rədd 0,047-dür, yəni α qorunur. "Sabit n" sütunları eyni simulyasiyanın öz təkrarlarındandır (α = 0,05). Proqnozlaşdırılan effektdə tədqiqat demək olar həmişə 25-də dayanır. SESOI-də gözlənilən n 40-dan azdır, güc isə sabit n = 40-a yaxındır; o, 0,80 həddinə yaxındır (0,779–0,816), iştirakçılar arası həssaslıq fərqi olanda (τ_γ = 0,5) bir az aşağıdır. Bu qayda əvvəlcədən yazıldığı üçün "25-də dayandıq" sonradan verilmiş qərar kimi görünmür.

### 3d. Tarixi hesablamalar (köhnə dizayn: iştirakçı səviyyəsində median testi, yalnız test cümlələri, sabit n; yalnız müqayisə üçün)

- **İlkin güc analizi** (`power_analysis.py`, köhnə cütləşmiş t-testi, α = 0,05, iki tərəfli):

| Effekt (d_z) | Güc 0,80 üçün n | Güc 0,90 üçün n | n = 25 ilə güc |
|---|---|---|---|
| 0,5 | 34 | 44 | 0,67 |
| 0,6 | 24 | 32 | 0,82 |
| 0,8 | 15 | 19 | 0,97 |

Effekt ölçüləri fərziyyədir; bu cədvəl cari dizayna aid deyil.

**Simulyasiya əsaslı güc** (`power_sim.py`, 06.11.2026). d_z fərziyyəsini fiziki effektlə əlaqələndirir: β — SFB bigramının neçə dəfə yavaş yazılması (IKI × (1 + β)). Süni iştirakçılar real stimul setlərini yazır, sonra köhnə H1 analizi (median nisbəti, bir nümunəli t-testi, yalnız test cümlələri) aparılır (hər hal üçün 400 təkrar). Aşağıdakı cədvəl ehtiyatlı fərziyyələrlədir: bir basmanın log-IKI küyü 0,55 (136M Keystrokes datasında düymə cütü daxilində log(IKI)-nin SD-si ~0,55–0,59-dur) və iştirakçılar arası SFB effektinin SD-si τ = 0,1. Bütün variantlar (küy 0,25/0,55, τ = 0/0,05/0,1): `results/power_sim.csv`.

| Ssenari | β | n | Sessiyalar | Median d_z | d_z 10–90% | Güc |
|---|---|---|---|---|---|---|
| optimist | 0,25 | 6 | 0 → 2 | −1,33 | −2,5 … −0,67 | 0,7 |
| optimist | 0,25 | 25 | 0 → 5 | −1,28 | −1,73 … −1,0 | 1,0 |
| orta | 0,15 | 6 | 0 → 2 | −0,81 | −1,61 … −0,25 | 0,35 |
| orta | 0,15 | 25 | 0 → 5 | −0,83 | −1,17 … −0,54 | 0,97 |
| pessimist | 0,08 | 6 | 0 → 2 | −0,5 | −1,24 … 0,05 | 0,15 |
| pessimist | 0,08 | 25 | 0 → 5 | −0,51 | −0,77 … −0,24 | 0,67 |

- **β-nın real aralığı** (136M datası, ingiliscə on barmaqla yazanlar, `results/power_sim_anchor.csv`): xam medianlarda SFB cütləri digər cütlərdən 43% yavaşdır, eyni əlin fərqli barmaqla basılan cütlərindən isə 28%. Sıra və sütun məsafəsi, düymə effektləri nəzərə alındıqdan sonra "eyni barmaq" əlavə olaraq cəmi 7% verir. Yəni β = 0,08–0,25 ssenariləri ağlabatan aralığı əhatə edir.
- **Nəticə (köhnə test):** n = 25 ilə β ≥ 0,15 olanda güc yüksək idi, β = 0,08 olanda orta səviyyədə. Pilotun (n = 6) gücü aşağıdır; pilot test deyil və onun effekt ölçüsü n üçün istifadə olunmur (§6a).
- **Köhnə model əsaslı güc:** təmizlənmiş C ilə köhnə median testi n = 25 üçün 0,97–0,99 güc verirdi (`results/power_model_sim.csv`).
- **Maraq doğuran ən kiçik effekt, köhnə test (−0,05).** n = 25 ilə güc 0,35–0,37, n = 40 ilə 0,47–0,53; 0,80 güc üçün təxminən 71 iştirakçı lazım idi; n = 25 ilə 0,80 güclə aşkarlanan ən kiçik effekt təxminən |Δ| = 0,087 idi (`results/power_min_effect.csv`). Məhz bu boşluq qarışıq modelə, məşq cümlələrinə, baza blokuna və ardıcıl dizayna keçməyin səbəbi oldu.
- **Zənginləşdirilmiş setlər (beşinci rəy, köhnə median testi ilə; `results/power_enriched.csv`).** Ardıcıl dizayndan əvvəl alternativ kimi baxılıb, indi istifadə olunmur. Cari setlərdə Δ = −0,05 verən eyni miqyaslanmış C matrisi istifadə olunub, set 0 və 5 isə stimul hovuzundan təsadüfi seçilmiş cümlələrlə əvəz edilib (400 təkrar). Hər setdə 15 cümlə saxlayıb yalnız ≥ 3–4 A bigramı olan cümlələri götürəndə (|Δ| = 0,051–0,057) güc n = 25 ilə 0,46–0,56, n = 40 ilə 0,68–0,75 olur. Setdə 30 cümlə və cümlədə ≥ 2–4 A bigramı olanda (|Δ| = 0,047–0,055) güc n = 25 ilə 0,66–0,72, n = 40 ilə 0,89–0,91 olur. Yəni yalnız zənginləşdirmə 0,80-ə çatdırmır, cümlə sayını artırmaq daha çox kömək edir, n = 25 ilə isə heç bir variant 0,80-ə çatmır. Diqqət: təsadüfi seçilmiş, zənginləşdirilməmiş setlərdə də |Δ| dəyişir (0,030–0,033 15 cümlə ilə, 0,078–0,079 30 cümlə ilə), yəni effekt setin konkret tərkibindən asılıdır. Ona görə yeni setlər də indiki setlər kimi balanslaşdırılmalıdır, M sinfi ilə müqayisə saxlanılır. Zənginləşdirilmiş setlər mətni daha az təbii edir, 30 cümlə isə test hissəsini təxminən iki dəfə uzadır (sessiya ≤ 30 dəqiqə şərti yoxlanmalıdır).

### 3e. Əsas testin qarışıqlığı: əl alternasiyası (beşli rəy, `study_design_checks.py` → `results/study_design_checks.csv`)

- **Problem.** A sinfi bigramlar SFB statusundan başqa əl alternasiyasını da dəyişir: QÜERTY-Az-da 0% (tərifə görə, SFB eyni əldir), QÜERTY+6-da 90,18%. M sinfində alternasiya 50,51%-dən 77,49%-ə qalxır, B sinfində 94,5%-dən 0%-ə düşür (kitab, `results/class_alternation.csv`). Alternasiya özü yazını sürətləndirir, ona görə SFB-nin heç bir xüsusi təsiri olmasa belə H1 "dəstəklənə" bilər.
- **Simulyasiya** (hər ssenari üçün 1000 təkrar; protokol, iştirakçılar və stimullar `power_sim.py`-dəki kimi; t(n − 1), iki tərəfli α = 0,05 və mənfi işarə; ardıcıl hədlər yox, sabit n). **Real sıfır:** təmizlənmiş C matrisi, amma "eyni barmaq" əmsalı 1-ə bərabərdir (alternasiya, sıra və düymə effektləri qalır; iki əl xanalarının ortası eyni əl xanalarının ortasının 0,8351-i); tanışsızlıq yerini dəyişən hərf sayına mütənasib və ya ikili. **Kovariatlı model:** əsas model + bigram həmin sessiyanın düzülüşündə iki əllə yazılırmı + yerini dəyişən hərf sayı × sessiya (§6, həssaslıq (iii)).

| Ssenari | n | Model | Orta əmsal | Rədd (p < 0,05, əmsal < 0) |
|---|---|---|---|---|
| real sıfır (tanışsızlıq: say) | 25 | əsas | −0,1144 | 0,802 |
| | 25 | kovariatlı | −0,0036 | 0,000 |
| | 40 | əsas | −0,1153 | 0,923 |
| | 40 | kovariatlı | −0,0053 | 0,000 |
| real sıfır (tanışsızlıq: ikili) | 25 | əsas | −0,1066 | 0,777 |
| | 25 | kovariatlı | −0,0041 | 0,000 |
| | 40 | əsas | −0,1070 | 0,914 |
| | 40 | kovariatlı | −0,0052 | 0,000 |
| SESOI | 25 | əsas | −0,0492 | 0,602 |
| | 25 | kovariatlı | −0,0160 | 0,083 |
| | 40 | əsas | −0,0497 | 0,810 |
| | 40 | kovariatlı | −0,0145 | 0,101 |
| proqnoz (k = 1) | 25 | əsas | −0,1607 | 0,999 |
| | 25 | kovariatlı | −0,0584 | 0,184 |
| | 40 | əsas | −0,1623 | 1,000 |
| | 40 | kovariatlı | −0,0603 | 0,301 |

- **Nəticə.** Real sıfırda əsas modelin əmsalı SESOI-nin (−0,05) təxminən iki qatıdır və test sıfırı 78–92% hallarda rədd edir. Deməli, H1 yazıldığı kimi "SFB-nin aradan qalxması sürətləndirir" iddiasını alternasiyadan ayıra bilmir. Kovariatlı model bu qarışıqlığı aradan qaldırır (orta əmsal ≈ 0, rədd yoxdur, yəni konservativdir), amma kovariatlar effektin çox hissəsini də udur: güc SESOI-də 0,08–0,10, proqnozda 0,18–0,30-dur. Proqnozda (təmizlənmiş C) əmsalın −0,16-sından yalnız ≈ −0,06-sı kovariatlardan sonra qalır, yəni proqnozlaşdırılan effektin çoxu elə alternasiyadan gəlir.
- **Hazırkı qərar (müəllifin təsdiqini gözləyir).** Əsas test dəyişmir, amma H1-in şərhi daraldılır: H1 A bigramlarının M-ə nisbətən altı dəyişmənin gətirdiyi hər hansı səbəbdən (əsasən SFB-nin aradan qalxması və alternasiyanın artması) sürətlənməsini yoxlayır; sürətlənməni yalnız SFB-yə aid etmək olmaz. Kovariatlı model həssaslıq analizi kimi verilir. H1b yalnız H1 dəstəklənəndə təsdiqedici test kimi yoxlanılır (gatekeeping). Alternativlər: (a) kovariatlı modeli əsas test etmək — n = 40-da güc proqnozda belə 0,30-dur, ona görə nümunə xeyli böyüməlidir (lazım olan n hələ hesablanmayıb); (b) sinifləri yenidən qurmaq, məsələn, A bigramlarını alternasiyası eyni dəyişən M bigramları ilə tutuşdurmaq.

## 4. Dizayn və proseduru

Bütün iştirakçılar eyni ardıcıllıqla bütün sessiyalardan keçir (subyekt daxili dizayn). Sessiyalar arasında ən azı 1, ən çox 3 gün olmalıdır, bütün proses 2–3 həftə çəkir.

| Sessiya | Düzülüş | Məzmun | Stimul seti | Müddət |
|---|---|---|---|---|
| 0 | QÜERTY-Az | Razılıq forması, anket, isinmə, **baza testi**, fasilələrlə **baza bloku** (13 + 12 cümlə) | set 0 + blok | ≤ 45 dəq (pilotda ölçülür) |
| 1–5 | QÜERTY+6 | 15 dəq məşq + **test** | set 1–5 | ~30 dəq |
| 6 | QÜERTY-Az | **Son test** (interferensiya) + qısa sorğu | set 6 | ~15 dəq |

- **Stimullar** (`make_stimuli.py`, `docs/stimuli/stimuli.csv`): Vikipediyadan seçilmiş 7 set × 15 cümlə, setlər bir-biri ilə kəsişmir. Cümlələr kiçik hərflə və durğu işarəsiz verilir (MacKenzie və Soukoreff, 2003 üslubu). Setlər bigram paylanmasına görə kitab korpusuna yaxındır (JS divergensiyası 0,116–0,131 bit). Setlər SFB baxımından da balanslaşdırılıb: QÜERTY-Az-da SFB 7,57–8,21%, QÜERTY+6-da 4,05–4,31%. Hər setdə 37–49 A sinfi və 13–18 B sinfi bigram var (`docs/stimuli/sets_summary.csv`).
- **Baza bloku (sessiya 0, altıncı–yeddinci rəy; `make_baseline_block.py` → `docs/stimuli/baseline_block.csv`).** Test setindən sonra 25 sabit cümlə QÜERTY-Az ilə yazılır: 1 dəqiqəlik məcburi fasilə, 13 cümlə, yenə 1 dəqiqəlik fasilə, 12 cümlə. Test setinin yeri dəyişmir, ona görə sessiya 6 ilə müqayisə (H3) əvvəlki kimi qalır. Seçim qaydaları:
  - namizədlər test setlərinə və məşq hovuzuna daxil olmayan cümlələrdir (1808). Sessiya 5 cümlələri ilə 4 və daha çox hərfli ortaq sözü olanlar atılır, ki sözlər fərqli olsun (613 namizəd qalır); bigram tiplərinin oxşarlığı növbəti addımda təmin olunur. Eyni cümlə təkrarlanmır;
  - məqsəd: sessiya 0 məlumatının (set 0 + blok) A və M bigram tiplərinin paylanması sessiya 5 məlumatına (set 5 + məşqin ilk 25 cümləsi) yaxın olsun. JS(A) + JS(M) yalnız set 0 ilə 0,1951 bitdir, seçilmiş blokla 0,0522 bit. Təsadüfi blokla median 0,1527 bit olardı (1000 blokun 2,5%-i: 0,1233). A tokenləri: sessiya 0 109, sessiya 5 109. Sessiya 5-in A tokenlərinin 100,0%-nin tipi sessiya 0-da da var;
  - iki hissə tərkibcə balanslaşdırılıb (A tokenləri 31 / 29), ki yorğunluq yoxlaması tərkib fərqi ilə qarışmasın;
  - qrammatik cəhətdən qüsurlu 3 cümlə əl ilə atılıb (`EXCLUDE`). Müəllif bütün blok cümlələrini oxumalıdır.
- **Sessiya 0-ın müddəti:** 25 WPM ilə (daxil olma şərtinin alt həddi) test 8,1 dəqiqə, blok 11,2 dəqiqə çəkir, üstəlik 2 dəqiqə fasilə. Razılıq və anketlə birlikdə sessiya 0 30 dəqiqəni keçə bilər. Etika müraciətində sessiya 0 üçün ≤ 45 dəqiqə yazılıb, anket sessiyadan əvvəl onlayn da doldurula bilər. Real müddət pilotda ölçülür.
- **Stimulların avtomatik süzgəci** (`make_stimuli.py`; test setləri, məşq hovuzu və baza bloku üçün eyni). Uzunluq və sözsayı süzgəcindən keçən 22 916 cümlədən aşağıdakılar atılıb:
    - xüsusi ad olan cümlələr (cümlənin ortasında böyük hərflə başlayan söz) — 10 588;
    - kitab korpusunda 3 dəfədən az rast gələn sözü olan cümlələr — 9 069;
    - həssas mövzulu cümlələr (ölüm, müharibə, din, siyasi münaqişə və s. üzrə söz kökləri) — 943;
    - türkcə sözlü cümlələr — 3.
    Qalan namizəd sayı 2 313-dür.
- **Testdən əvvəl** bütün cümlələr yenə də insan gözü ilə yoxlanmalıdır: süzgəc bütün halları tuta bilməz.
- **Məşq materialı:** stimul setlərinə daxil olmayan 400 Vikipediya cümləsi (`docs/stimuli/practice.csv`). Eyni süzgəcdən keçən 2 313 namizəd arasından seçilib.
- **Avadanlıq:** bütün sessiyalarda eyni model ANSI klaviatura. QÜERTY+6 üçün dəyişən 12 düymənin üzərinə etiket yapışdırılır. Düzülüş faylları `keyboards/` qovluğundadır. Sessiya 6-dan əvvəl etiketlər çıxarılır və ya ikinci, etiketsiz klaviatura istifadə olunur.
- **Proqram təminatı:** `study/typing_test.html`. Bu, brauzerdə açılan tək bir faylıdır, internet və ya server tələb etmir. Faylı `make_typing_test.py` stimullar əsasında yaradır.
  - Hər düymə basması 0,1 ms dəqiqliklə qeydə alınır: vaxt, simvol (`key`) və fiziki düymə (`code`).
  - Cümlə ekranda göstərilir, iştirakçı Enter basanda növbəti cümləyə keçilir. Backspace ilə səhvi düzəltmək olar. Mətni yapışdırmaq qadağandır.
  - **Düzülüş yoxlaması:** simvol ilə fiziki düymə uyğun gəlmirsə (yəni iştirakçı səhv düzülüşdə yazırsa), ekranda qırmızı xəbərdarlıq çıxır. Uyğunsuzluq sayı fayla yazılır.
  - Sessiyanın sonunda `P01_S3_….json` faylı yüklənir, ehtiyat nüsxə brauzerdə (localStorage) qalır.
  - **Versiya 1.1:** sessiya 0-da testdən sonra 60 s məcburi fasilələrlə 25 cümləlik baza bloku (`phase: "baseline"`, `block: 1/2`). Məşq cümlələrinin düymə basmaları da qeydə alınır (`phase: "practice"`), çünki sessiya 5 məşqinin ilk 25 cümləsi əsas testə daxildir. Sessiya 5-də tədqiqatçı "Məşqi bitir" düyməsini basmamalıdır.
  - Proqram jsdom (`tests/e2e_typing_test.js`) və real Chrome (`tests/browser_typing_test.js`) ilə uçdan-uca yoxlanılıb: tam sessiyalar, baza bloku və fasilə sayğacı, səhv düzəltmə və düzülüş xəbərdarlığı.

## 5. Ölçülər

- **WPM** = (|T| − 1) / S × 60 / 5. Burada |T| yazılmış mətnin uzunluğu, S isə ilk və son düymə basması arasındakı vaxtdır (saniyə).
- **Səhv dərəcəsi:** düzəldilmiş və düzəldilməmiş səhvlər üçün total error rate (Soukoreff və MacKenzie, 2003).
- **IKI:** söz daxilindəki hər bigram üçün iki düymə basması arasındakı vaxt. Səhvli sözlər və 2000 ms-dən uzun fasilələr çıxarılır. Analiz log(IKI) üzərində aparılır.
- **Subyektiv:** hər sessiyadan sonra rahatlıq və yorğunluq (7 ballıq Likert şkalası). Sessiya 6-da düzülüşə ümumi münasibət soruşulur.

## 6. Analiz planı

- **Proqram:** bütün analiz `analyze_study.py` skripti ilə aparılır: aralıq analiz `python analyze_study.py --stage aralıq --data data/study`, yekun analiz `--stage yekun` (arqument məcburidir).
  - Skript süni məlumatla yoxlanılıb (`tests/test_analyze_study.py`). Məlum SFB effekti olanda H1 və H1b aşkarlanır. Effekt olmayanda isə 10 seed üzrə orta effekt sıfırdan fərqlənmir.
- **H1/H1b (əsas test, altıncı rəydən sonra):** xətti qarışıq model (`lmm.py`, REML) `log(IKI) ~ sinif × sessiya + (1 + sinif + sessiya + sinif:sessiya || iştirakçı) + (1 + sessiya || bigram)`. H1 üçün yalnız A və M tokenləri (sinif = +½ / −½), H1b üçün B və M. Sessiya = −½ (S0) / +½ (S5). Məlumat: sessiya 0-ın test cümlələri və baza bloku (25 cümlə), sessiya 5-in test cümlələri və məşqinin ilk 25 cümləsi (sıra hamı üçün eynidir). Test: sinif × sessiya əmsalının Wald statistikası t paylanması ilə (sərbəstlik dərəcəsi n − 1; H0-da kalibrlənib, §3b), iki tərəfli, ardıcıl dizaynın nominal həddi ilə: aralıqda 0,0132, yekunda 0,0450 (§3c); H1b eyni analizdə və eyni hədlə, amma yalnız H1 dəstəkləndikdə təsdiqedici test kimi aparılır (sabit ardıcıllıq, gatekeeping; beşli rəy): bu, H1 və H1b üçün ümumi I növ səhvi ardıcıl dizaynın səviyyəsində saxlayır, H1 dəstəklənməsə, H1b-nin qiyməti yalnız təsviri verilir. H1 üçün əmsal < 0, H1b üçün > 0 gözlənilir. Bigramın təsadüfi sessiya meyli nəticəni konkret stimullara yox, bigramlar populyasiyasına ümumiləşdirir. Model həmişə 2 başlanğıc nöqtədən optimallaşdırılır və REML deviansı ən kiçik olan həll götürülür (`lmm.fit(starts=2)`); yığılma bayrağı hesabatda verilir. `lmm.py` statsmodels MixedLM ilə yoxlanılıb (`tests/test_lmm.py`).
- **Nəticənin şərhi (əvvəlcədən, yeddinci rəy).** H1 əmsalı üçün analizin dayandığı mərhələdə (`analyze_study.classify`):
  1. **Dəstəklənir:** əmsal mənfidir və p mərhələnin O'Brien–Fleming həddindən kiçikdir. 95% CI −0,05-dən tam aşağıdadırsa, effekt ən azı SESOI qədərdir. CI −0,05-i əhatə edirsə, effekt var, amma onun SESOI-yə nisbətən ölçüsü qeyri-müəyyəndir. CI tam −0,05 ilə 0 arasındadırsa, effekt var, amma SESOI-dən kiçikdir.
  2. **Qeyri-müəyyən:** qalan bütün hallar: dəstəklənmir və 3-cü şərt ödənmir (90% CI-nin aşağı həddi ≤ −0,05; adətən CI həm 0-ı, həm də −0,05-i əhatə edir). Bu, "effekt yoxdur" demək deyil.
  3. **Maraq doğuran effekt yoxdur:** dəstəklənmir və 90% CI-nin aşağı həddi −0,05-dən böyükdür (bir tərəfli α = 0,05 ilə ekvivalentlik, TOST). Əks istiqamətdə əhəmiyyətli effekt də bu sinfə düşür, ayrıca qeyd olunur.
- **Aralıq analiz və qiymətin şərhi:** Aralıq analizdə 1-ci ssenaridən başqa nəticə "davam et" deməkdir. Hesabatda adi (düzəlişsiz) qiymət və CI verilir. Aralıqda dayananda qiymət sıfırdan uzağa sürüşə və CI-nin örtüyü nominaldan aşağı ola bilər, ona görə "ən azı SESOI" nəticəsi bu halda ehtiyatla şərh olunur.
- **Həssaslıq:** (i) baza blokunun 2-ci hissəsi xaric; (ii) yalnız test cümlələri; (iii) iki token səviyyəsində kovariatla: bigram həmin sessiyanın düzülüşündə iki əllə yazılırmı (əl alternasiyası) və bigramdakı yerini dəyişən hərf sayı × sessiya (beşli rəy). (iii) əsas alternativ izahı yoxlayır: A bigramlarında əl alternasiyası M-dən xeyli çox artır, ona görə A-nın sürətlənməsi SFB-nin aradan qalxmasından yox, alternasiyadan da gələ bilər (§3e). Əsas nəticə (qərar) bu analizlərə görə dəyişdirilmir, onlar yalnız hesabatda verilir.
- **Yorğunluq yoxlaması (sessiya 0):** eyni qarışıq model sessiya əvəzinə hissə ilə: sinif × hissə (blok 2 − blok 1, həmçinin blok − test). Bigramın təsadüfi effekti hissələrin fərqli tərkibini udur. Median nisbətləri ilə sadə müqayisə hissələrin tərkib fərqinə həssasdır (süni datada yorğunluq olmadan belə fərq göstərmişdi), ona görə yoxlama qarışıq modellə aparılır; bu müqayisə avtomatik test dəstinə daxil deyil.
- **Əlavə (əvvəlki əsas test):** hər iştirakçı üçün Δ_A = log(IKI_A / IKI_M)_S5 − log(IKI_A / IKI_M)_S0 və eyni qayda ilə Δ_B (IKI medianlardır, yalnız test cümlələri), 0-a qarşı bir nümunəli t-testləri (α = 0,05, düzəlişsiz; təsviri, H1 təsnifatına daxil deyil). Simulyasiya bu testin stimul seçiminə həssas olduğunu göstərdiyi üçün (§3b) o, yalnız müqayisə üçün verilir.
- **IKI süzgəci:** IKI yalnız səhvsiz yazılmış sözlərdən götürülür: söz yazılarkən Backspace olmamalı və söz təqdim olunan sözlə eyni olmalıdır. Həmçinin 0 < IKI ≤ 2000 ms şərti tətbiq olunur.
- **Təsviri:** hər iştirakçı və sessiya üçün A, B, M və S siniflərinin median IKI-si (`participant_session.csv`).
- **Keyfiyyət süzgəcləri:**
  - düzülüş uyğunsuzluğu 5%-dən çox olan sessiya xaric edilir;
  - WPM-i 5–250 aralığından kənarda olan cümlə orta hesablamaya daxil edilmir;
  - hər iki halda hesabatda qeyd olunur.
- **H2:** hər iştirakçı üçün sessiya 1–5 üzrə WPM (və səhv dərəcəsi) meylinin ən kiçik kvadratlar qiyməti, sonra meyllərin 0-a qarşı bir nümunəli t-testi (ön qeydiyyat, `analyze_study.py`). Öyrənmə əyrisi güc qanunu ilə yalnız təsviri məqsədlə uyğunlaşdırılır.
- **H3 (kəşfiyyat):** cütləşmiş fərq WPM(S6) − WPM(S0) və onun 95% CI-si; istiqamətli proqnoz, hipotez testi və ekvivalentlik sərhədi yoxdur (ön qeydiyyat).
- **Müdaxilə səhvləri (kəşfiyyat, beşli rəy):** test cümlələrində basılan düymənin hədəf hərfin o biri düzülüşdəki yeri olduğu səhvlər (sessiya 1–5-də QÜERTY-Az, sessiya 6-da QÜERTY+6), yerini dəyişən hərflərə 1000 hədəf basma başına, sessiyalar üzrə; sessiya 0 belə düymələrin təsadüfi tezliyini verir. Yalnız yazılmış prefiks təqdim olunan mətnlə üst-üstə düşəndə sayılır (`analyze_study.intrusions` → `intrusions.csv`).
- **Simulyasiya ilə əlaqə:** hər iştirakçının ölçülmüş IKI-ləri ilə İşeri–Ekşioğlu Table 6 xərcləri arasındakı korrelyasiya hesablanır. Bu, xərc modelinin Azərbaycan dilində yazan insanlar üzərində yoxlanmasıdır.

## 6a. Pilot (əsas testdən əvvəl)

Məqsəd: protokolun işlədiyini yoxlamaq, sessiya 0-ın müddətini və seçim nisbətini ölçmək, qarışıq modelin dispersiya komponentlərini və səhvlər səbəbindən itən sözlərin payını qiymətləndirmək. Pilotun effekt ölçüsü yalnız təsviri verilir və n seçimində istifadə olunmur: n ardıcıl dizaynla əvvəlcədən müəyyəndir (25, lazım olsa 40). Rəy də göstərir ki, istifadəçi datası olmadan HCI jurnallarında rədd riski yüksəkdir.

- **İştirakçılar:** 5–8 nəfər, eyni daxil olma şərtləri ilə (on barmaq, QÜERTY-Az-da ≥ 25 WPM). Etika icazəsi pilota da aiddir, ona görə müraciətdə pilot ayrıca qeyd olunub. Pilot iştirakçıları əsas testə daxil edilmir.
- **Sessiyalar:** 3 sessiya. Sessiya 0 əsas protokoldakı kimidir (razılıq, anket, isinmə, 15 test cümləsi, iki 60 s fasilə və 25 cümləlik baza bloku); sessiya 1 və 2: 15 dəq məşq + 15 test cümləsi. Eyni proqram (`study/typing_test.html`, v1.1) və eyni stimul setləri. Pilotun gücü aşağıdır, ondan p-dəyəri gözlənilmir.
- **Analiz:** `python analyze_study.py --stage yekun --post 2 --data data/pilot` (pilot rejimi: sessiya 0 → 2, qərar verilmir). Hesabatda qarışıq modelin dispersiya komponentləri (iştirakçı, bigram, qalıq SD), iştirakçılar arası Δ-nın SD-si və itən sözlərin payı (analizdə qalan A və M bigramlarının sayı) verilir; log(median IKI_A / median IKI_M) fərqi və d_z yalnız təsviridir.
- **Pilotdan sonra:** bu rəqəmlər ardıcıl dizayn simulyasiyasına (`power_sim.sequential`) daxil edilir və 25/40 dizaynının SESOI-də gücü yenidən hesablanır (pilotdan əvvəl: 0,779–0,816). Pilotun effekt ölçüsü dizayna təsir etmir; 25/40 dizaynı saxlanılır, yalnız yenidən hesablanmış güc SESOI-də 0,80-dən xeyli aşağı çıxarsa, əsas test başlamazdan əvvəl dizayn barədə qərar verilir və ön qeydiyyat yenilənir.
- **Pilotda ölçülənlər:** sessiya 0-ın müddəti (razılıq, anket, test, blok ayrı-ayrılıqda) və seçim nisbəti: əlaqə saxlanılan namizədlərdən neçəsi on barmaqla, neçəsi ≥ 25 WPM yazır. Bu nisbət n = 40-ın real olub-olmadığını göstərir. İşə götürmə 40-a çatmasa, yekun analiz çatılan n ilə, yenidən hesablanmış hədlə aparılır (§3c).
- **Məqalədə:** pilot nəticəsi "pilot data" kimi ayrıca bölmədə verilir, təsviri statistika ilə.

## 7. Tövsiyə olunan genişlənmə: qruplar arası müqayisə

QÜERTY+6 ilə PÜŞUD arasında ədalətli müqayisə üçün hər iki düzülüş iştirakçılara eyni dərəcədə yeni olmalıdır. İştirakçılar təsadüfi olaraq iki qrupa bölünür. Hər qrup 5 sessiya ərzində bir düzülüşü öyrənir. Minimal dəyişiklikli düzülüşün milli standartla (PÜŞUD) ədalətli müqayisəsi üçün ən güclü dəlil budur.

Güc analizinə görə qrup başına lazım olan iştirakçı sayı (güc 0,80): d = 1,0 üçün 17, d = 0,8 üçün 26. Yəni 34–52 nəfər lazımdır. Ona görə bu genişlənmə 2-ci mərhələyə (PLOS ONE, IJAIT) saxlanılır.

## 8. Etika

- BDU etika komitəsinin icazəsi alınmalıdır. Hər iştirakçı yazılı razılıq forması imzalayır və istənilən vaxt testdən çıxmaq hüququna malikdir.
- Məlumatlar anonim saxlanılır: iştirakçı kodları (P01…) istifadə olunur. Düymə logları yalnız stimul mətnini əhatə edir və şəxsi məlumat daxil etmir.
- Sessiya 0 45 dəqiqədən, digər sessiyalar 30 dəqiqədən çox çəkmir. Sessiya 0-da iki məcburi 1 dəqiqəlik fasilə var, anket sessiyadan əvvəl onlayn doldurula bilər. Ağrı hiss edən iştirakçı dərhal dayandırılır.
- Kompensasiya (məsələn, sertifikat və ya kredit) etika komitəsi ilə razılaşdırılır.

## 9. Məhdudiyyətlər

- 5 sessiya illərlə formalaşmış QÜERTY vərdişi ilə müqayisədə çox qısadır. Mütləq sürət müqayisəsi əsas nəticə kimi təqdim olunmamalıdır.
- Hədəf qrup on barmaqla yazan tələbələrdir. Nəticələr iki barmaqla yazanlara və ya mobil yazıya aid edilə bilməz.
- Stimullar kiçik hərflə və durğu işarəsiz verilir. Shift, rəqəmlər və durğu işarələri test edilmir. Bu, simulyasiyanın əhatəsinə uyğundur.

## Ədəbiyyat

- İşeri A., Ekşioğlu M. (2015). Estimation of digraph costs for keyboard layout optimization. *Int. J. Industrial Ergonomics* 48, 127–138.
- MacKenzie I.S., Soukoreff R.W. (2003). Phrase sets for evaluating text entry techniques. *CHI '03 Extended Abstracts*.
- Soukoreff R.W., MacKenzie I.S. (2003). Metrics for text entry research: an evaluation of MSD and KSPC, and a new unified error metric. *Proc. CHI 2003*.
