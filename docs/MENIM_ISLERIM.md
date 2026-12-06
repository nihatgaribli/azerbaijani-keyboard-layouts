# Mənim işlərim: müəllif üçün addım-addım siyahı

Kod, analiz, sənədlər və proqram hazırdır. Aşağıdakı işləri isə yalnız siz edə bilərsiniz: qərar vermək, imzalamaq, insanlarla işləmək, real kompüterdə sınamaq. İşləri sıra ilə edin. Hər addımın nəticəsini Claude-a yazsanız, sonrakı hissəni o hazırlayacaq.

---

## Mərhələ 1. Qərarlar və yoxlama (1–3 gün)

### 1. Yeni Optimal düzülüşü (v2) təsdiqləyin — ✅ edildi (04.11.2026)

Köhnə "Optimal" düzülüş optimum deyildi: sadə 2-opt belə onu yaxşılaşdırır. Bütün nəticələr yeni düzülüşlə (v2) hesablanıb. Ətraflı məlumat CLAUDE.md-də, 4-cü tapıntıdadır.

- Müəllif v2-ni təsdiqlədi. Məqalədə Optimal = v2 qalır.

### 2. Məqalədə yalnız sizin bildiyiniz məlumatları doldurun

`paper/draft.md` və `paper/latex/main.tex` fayllarında `[TODO]` ilə işarələnmiş yerlər:

- fakültə və kafedra, e-poçt;
- **Q. Əfəndiyev = G. Afandiyev** — ✅ müəllif təsdiqlədi (04.11.2026). Draft-dakı TODO silindi.
- **PÜŞUD-un istifadəsi.** Claude axtardı, amma heç bir istifadə statistikası və ya sorğu tapmadı. Mətn buna görə yumşaldıldı: "to our knowledge", "we know of no usage statistics". ✅ Müəllif də mənbə tapmadı (04.11.2026), indiki ifadə qalır.
- **Şərh korpusunun istinadı.** ⏸ Təxirə salındı (04.11.2026): nəşr qərarından sonra edilir, bax 15-ci addım. Hələlik GitHub repozitoriyasına istinad edilir.

### 2a. Simulyasiya edilmiş rəydən qalan iki qərar — ✅ edildi (04.11.2026)

- **Başlıq:** 06.11.2026-da müəllif "B variantı"nı seçdi: məqalənin mərkəzində QÜERTY+6 dayanır, PÜŞUD müqayisə kimi neytral tonda verilir. Yeni başlıq: "Six Swaps: A Minimal-Change Revision of the Azerbaijani QWERTY Keyboard". Sonra üçüncü rəyin təklifi ilə başlıq yenidən dəyişdi (CLAUDE.md, 21-ci tapıntı): "Minimal-Change Revisions of the Azerbaijani Keyboard: Gains, Relearning Burden, and the National Standard". Təsdiq 2c-dədir. Bundan başqa öyrənmə yükü analizi və "eyni əl +6" alternativi əlavə olundu (CLAUDE.md, 15-ci tapıntı). Draft-ı bir dəfə baştan-ayağa oxuyun.
- **Abbasov, Hajiyev, Afandiyev (2009):** müəllif tam mətni tapdı (`docs/sources/`, repoya düşmür). Məlum oldu ki, PÜŞUD-un dizaynında eyni barmaq meyarı (K₂+K₃) var idi. Ona görə köhnə iddia düzəldildi, mexanizm (sait–samit cütləri, 85,7%) və lər/lar düymələri ilə yoxlama məqaləyə əlavə olundu (CLAUDE.md, 14-cü tapıntı).

### 2b. İki xarici rəy tətbiq olundu — draft-ı oxuyun (06.11.2026)

Rəylərin tövsiyələri məqaləyə daxil edilib (CLAUDE.md, 16–20-ci tapıntılar). Mətn xeyli dəyişib, ona görə `paper/draft.md`-ni (indi v0.4) bir dəfə baştan-ayağa oxuyun. Əsas dəyişikliklər:

- **Yeni analizlər:** Pareto cəbhəsi, trigram metrikləri (SFS, rolls, redirects), üçüncü xərc modeli (C, 136M Keystrokes datası) və simulyasiya əsaslı güc analizi.
- **Yeni dürüst nəticələr:** QÜERTY+6 Pareto cəbhəsində deyil. SFS göstəricisi ən yüksəkdir. Xam C-də PÜŞUD ilə bərabərdir.
- **Mətndə yazıldı:** C-dəki məşq təmizlənməsinin nəticə görüldükdən sonra əlavə olunduğu.
- **Sizdən istənən (istəyə görə):** mobil yazının payı haqqında mənbəli bir statistika. Rəy motivasiya üçün bunu tövsiyə edir. Mənbəsiz rəqəm yazmırıq.

### 2c. Üçüncü–yeddinci rəylər və son dizayn (06–24.11.2026) — oxuyun və təsdiqləyin

- **Başlıq:** təsdiqləyin və ya geri qaytarın (21-ci tapıntı).
- **İstifadəçi testinin son dizaynı** (plan §3, §6; ön qeydiyyat): əsas test qarışıq modeldir (median testi əlavə); sessiya 0-da 25 cümləlik baza bloku; sessiya 5 məşqinin ilk 25 cümləsi H1 məlumatına daxildir; iki mərhələli ardıcıl dizayn: aralıq analiz 25, yekun 40 iştirakçı (p həddi 0,0132 / 0,0450); nəticənin üç ssenarisi əvvəlcədən yazılıb.
- **Draft-ın bərpası (24.11.2026):** 06.11-də `paper/draft.md` redaktorda Undo ilə köhnə versiyaya qayıtmışdı; sessiya tarixçəsindən bərpa olundu (CLAUDE.md, 32-ci tapıntı). VS Code-da draft açıqdırsa, köhnə buferi saxlamayın: faylı diskdən yenidən açın.

### 3. Stimul cümlələrini oxuyun

- `docs/stimuli/stimuli.csv`: 105 test cümləsi.
- `docs/stimuli/practice.csv`: 400 məşq cümləsi.
- `docs/stimuli/baseline_block.csv`: sessiya 0-ın 25 baza cümləsi (06.11.2026, altıncı rəy). Qüsurlu cümlə görsəniz, `make_baseline_block.py`-dəki `EXCLUDE` siyahısına əlavə olunur və blok yenidən seçilir (artıq 3 cümlə atılıb).

Cümlələr Vikipediyadan avtomatik seçilib (03.11.2026-da yeniləndi). Seçimdən əvvəl avtomatik süzgəc xüsusi adlı, nadir sözlü, həssas mövzulu və türkcə sözlü cümlələri atır: 22 916 cümlədən 2 313-ü qalıb. Köhnə 105 test cümləsinin heç biri yeni setlərdə yoxdur. Süzgəc hər şeyi tuta bilməz, ona görə yenə də hamısını oxuyun. **Faylları əl ilə redaktə etməyin**, çünki setlərin balansı pozulur. Uyğun olmayan cümlələrin nömrələrini Claude-a yazın, o, süzgəci düzəldib setləri yenidən yaradacaq.

### 4. Klaviaturanı əllə sınayın

QÜERTY+6 **sizin kompüterinizə artıq quraşdırılıb** (03.11.2026) və Windows API-si ilə yoxlanılıb. Dil siyahınızda indi iki dil var:

- **İngilis:** ABŞ klaviaturası, əvvəlki kimi;
- **Azərbaycan:** Azeri Latin və QÜERTY+6.

Real yazı testi də aparılıb (`tests/verify_typing_notepad.py`). Notepad-a fiziki klaviaturanın göndərdiyi skan-kodlar göndərildi. Nəticədə cümlə hərfi-hərfinə düzgün yazıldı (Ə, İ, I, @, ₼ daxil), Ctrl+A və Ctrl+C də işlədi.

1. **İstəyə görə:** `Win+Space` ilə "Azerbaijani QWERTY+6 (experimental)" düzülüşünü seçib bir az özünüz yazın. Bu, rahatlıq hissi üçündür, texniki yoxlama artıq tamamlanıb.
2. Notepad "azərbaycan" sözünü avtomatik olaraq "Azərbaycan" edir. Bu, Notepad-ın avtomatik düzəlişidir, düzülüşün xətası deyil.
3. **Laboratoriya kompüterləri üçün:** `keyboards/README.md` faylındakı A bölməsini izləyin. Lazım olan iki skriptdir: administrator kimi `install_system.ps1`, adi istifadəçi kimi `install_user.ps1`.
4. **Silmək istəsəniz:** əvvəlcə `uninstall_user.ps1`, sonra administrator kimi `uninstall_system.ps1`.

### 5. Yazı testi proqramını özünüz sınayın

Proqram real Chrome-da avtomatik yoxlanılıb: tam sessiyalar, fayl yükləmə, səhv düzəltmə, düzülüş xəbərdarlığı. Ekran görüntüləri `docs/ethics/screenshots/` qovluğundadır. Avtomatik test isə real insanın yazısını əvəz etmir: oxunaqlılıq, rahatlıq, təlimatların aydınlığı. Ona görə bir dəfə özünüz keçin:

1. `study/typing_test.html` faylını Chrome və ya Edge brauzerində açın.
2. Kod olaraq `P00` yazın, sessiya 1-i seçin. Klaviaturanı QÜERTY+6-ya keçirin.
3. Bir neçə məşq cümləsi yazın və "Məşqi bitir" düyməsini basın. Sonra 15 test cümləsini yazın.
4. Yüklənən JSON faylını `data/study/` qovluğuna köçürün və bu əmri işə salın: `python -X utf8 analyze_study.py --stage yekun` (`--stage` məcburidir; sınaq məlumatında qərar sətrinin mənası yoxdur). Bu sınaq məlumatıdır, sonra silin.
5. Səhv düzülüşlə (adi QÜERTY-də) yazanda qırmızı xəbərdarlıq çıxırmı, yoxlayın.
6. Nə qəribə görünürsə (dizayn, mətnlər, sürət), Claude-a yazın.

---

## Mərhələ 2. Etika, ön qeydiyyat, repozitoriya (2–6 həftə, komitədən asılıdır)

### 6. BDU etika komitəsinə müraciət edin

1. Komitənin müraciət qaydasını və formasını öyrənin. Rəsmi forması varsa, Claude-a göndərin, mətni ona uyğunlaşdıracaq.
2. `docs/ethics/*.docx` fayllarında `[…]` ilə işarələnmiş yerləri doldurun: əlaqə məlumatı, tarixlər, kompensasiya.
3. Göndərməzdən əvvəl yoxlayın: iştirakçı sayı (25–40 + pilot 5–8) və sessiya 0-ın müddəti (≤ 45 dəq) plan və ön qeydiyyatla eynidir.
4. Müraciət paketi bunlardan ibarətdir: `4_etika_muracieti_xulase.docx` və əlavələr (`1_…`, `2_…`, `3_…`, `user_study_plan.docx`), üstəlik yazı testinin ekran görüntüləri (`docs/ethics/screenshots/`, artıq hazırdır).

### 7. OSF ön qeydiyyatı

1. osf.io saytında hesab açın və yeni layihə yaradın.
2. **Registrations → OSF Preregistration** formasını açın. `docs/preregistration.md` faylının bölmələrini formaya köçürün, `[date]` yerini doldurun.
3. **Qeydiyyatı etika icazəsindən sonra, ilk iştirakçıdan əvvəl təsdiqləyin.** Ardıcıllıq vacibdir: əvvəl qeydiyyat, sonra məlumat.

### 8. GitHub repozitoriyası — ✅ edildi (06.12.2026)

Repo public-dir: https://github.com/nihatgaribli/azerbaijani-keyboard-layouts. Göndəriş versiyası v0.7 Zenodo-da arxivləşdirilib: https://doi.org/10.5281/zenodo.24892363 (v0.6: 10.5281/zenodo.24887171). Məqalədə v0.7 və bütün versiyaların DOI-si (10.5281/zenodo.24887170) yazılıb.

---

## Mərhələ 3. İstifadəçi testi (etika icazəsindən sonra)

### 9. Laboratoriyanı hazırlayın

- Bütün sessiyalarda eyni kompüter və eyni ANSI klaviatura modeli olmalıdır.
- QÜERTY+6-nı quraşdırın (4-cü addım).
- QÜERTY+6 sessiyaları üçün dəyişən 12 düymənin üzərinə etiket yapışdırın: `a e f h i j k m n y ü ə`. QÜERTY sessiyaları (0 və 6) üçün ikinci, etiketsiz klaviatura ən rahat həll yoludur.

### 9a. Pilot (əsas testdən əvvəl)

5–8 nəfər, 3 sessiya: sessiya 0 QÜERTY-Az ilə (baza bloku daxil), sessiya 1–2 QÜERTY+6 ilə (`docs/user_study_plan.md` §6a). Məqsəd test deyil: protokolu, sessiya 0-ın müddətini və seçim nisbətini yoxlamaq. Pilotun effekt ölçüsü n üçün istifadə edilmir, n ardıcıl dizaynla müəyyəndir (25, lazım olsa 40). Pilot məlumatını `python -X utf8 analyze_study.py --stage yekun --post 2 --data data/pilot` ilə təhlil edin və `results/study/`-ni Claude-a göstərin: o, dispersiya komponentləri ilə ardıcıl dizaynın gücünü yenidən hesablayacaq (`power_sim.sequential`).

Pilotda bunları mütləq qeyd edin (altıncı rəy):

- **Sessiya 0-ın müddəti:** razılıq, anket, test və baza bloku ayrı-ayrılıqda (saatla). 45 dəqiqəni keçirsə, anketi sessiyadan əvvəl onlayn doldurtdurun.
- **Seçim nisbəti:** neçə namizədlə əlaqə saxlanıldı, neçəsi on barmaqla yazır, neçəsi sessiya 0-da ≥ 25 WPM yazır. Bu nisbət n = 40-ın real olub-olmadığını göstərir.
- Xaric olunanların səbəbini yazın, ad yox, yalnız say.

Rəyə görə, istifadəçi datası olmadan HCI jurnallarında rədd riski yüksəkdir.

### 10. İştirakçıları cəlb edin

Hədəf: aralıq analiz üçün 25, lazım olsa 40 etibarlı iştirakçı (sessiya 0 və 5-i etibarlı), üstəlik çıxanlar üçün ehtiyat. 25-də H1 effektivlik həddi (p < 0,0132) keçilsə, toplama dayanır (ön qeydiyyat, Stopping rule). Elanı, etika müraciətini və vaxt planını 40 nəfərə görə hazırlayın. Elanda bunları qeyd edin:

- on barmaqla yazmaq lazımdır;
- 7 sessiya: birincisi 45 dəqiqəyə qədər, qalanları 30 dəqiqəyə qədər;
- 2–3 həftə.

### 11. Hər sessiyada

1. **Yalnız sessiya 0-da:** razılıq forması imzalanır, ilkin anket doldurulur, daxil olma şərtləri yoxlanılır (anketin sonundakı tədqiqatçı bölməsi).
2. Klaviaturanı lazımi düzülüşə keçirin, `typing_test.html` faylını açın, kodu və sessiyanı daxil edin. Sessiya 0-da testdən sonra baza blokunu (13 + 12 cümlə, hər hissədən əvvəl 60 s fasilə) tam yazdırın. Sessiya 5-də "Məşqi bitir (tədqiqatçı üçün)" düyməsini basmayın: məşqin ilk 25 cümləsi əsas testin (H1) məlumatıdır.
3. Sessiyadan sonra JSON faylını dərhal `data/study/` qovluğuna köçürün və ikinci yerdə ehtiyat nüsxəsini saxlayın.
4. Kod ilə ad cədvəlini ayrıca, şifrəli saxlayın. Bu cədvəl repozitoriyaya düşməməlidir.

### 12. Məlumat toplandıqdan sonra

1. **Aralıq analiz:** sessiya 0 və 5-i etibarlı 25 iştirakçı olanda `python -X utf8 analyze_study.py --stage aralıq` əmrini işə salın. H1 "dəstəklənir" (p < 0,0132) olarsa toplama dayanır: artıq qoşulmuş iştirakçılar bütün sessiyalarını tamamlayır, amma təsdiqedici qərar ilk 25 etibarlı iştirakçıya əsaslanır (aralıq analizin nəticəsini saxlayın, sonrakı iştirakçıların məlumatı ayrıca verilir). Əks halda toplama 40 etibarlı iştirakçıya qədər davam edir; 40-cı etibarlı iştirakçıdan sonra qoşulmuş olanlar da sessiyalarını tamamlayır, yekun analiz ilk 40-la aparılır.
   **Yekun analiz:** `python -X utf8 analyze_study.py --stage yekun` (hədd çatılan n-ə görə avtomatik hesablanır).
2. `results/study/` qovluğunu Claude-a göstərin. O, nəticələri məqaləyə əlavə edəcək: yeni "User study" bölməsi, qrafiklər və müzakirə.

---

## Mərhələ 4. Nəşr

### 13. Hədəf: International Journal of Industrial Ergonomics (ödənişsiz, 06.12.2026)

PLOS ONE-da nəşr haqqı (APC) var, siz isə ödənişsiz jurnal istədiniz. Ona görə hədəf IJIE-dir (Elsevier). Abunə yolu ilə nəşr ödənişsizdir; open access seçməyin, yoxsa APC tələb olunur. Cost B-nin mənbəyi (İşeri & Ekşioğlu 2015) də bu jurnaldadır. Ehtiyat variantlar, hamısı ödənişsiz: IJHCI, Behaviour & Information Technology, IJAIT, Hittite Journal of Science and Engineering (diamond OA). Jurnal versiyası hazırdır: `paper/ijie/` (`python paper/ijie/build_ijie.py` draft.md-dən yenidən yığır). Göndərişdən əvvəl sizə qalanlar:

1. **Ödənişsiz yolu təsdiqləyin.** Brauzerdə jurnalın "Open access options" və "Guide for authors" səhifələrini açın: abunə yolunun ödənişsiz olduğunu və "Your Paper Your Way" (sərbəst format) qaydasını yoxlayın. Bu səhifələr avtomatik açılmadı.
2. ~~**Repozitoriyanı açın.**~~ Edildi (06.12.2026): repo public-dir, v0.6 Zenodo-da arxivləşdirilib: https://doi.org/10.5281/zenodo.24887171 (bütün versiyalar: 10.5281/zenodo.24887170). Draft, README və CITATION.cff yenilənib. Gələcəkdə yeni GitHub release yaradılanda Zenodo avtomatik yeni versiya DOI-si verəcək.
3. **Bəyanatları yoxlayın.** Draft-dakı "Declarations" (maraq toqquşması, maliyyə, data, generativ süni intellekt) və "Use of AI tools" bölmələrindəki TODO-ları təsdiqləyin.
4. **Cover letter.** `paper/ijie/cover_letter.md`: tarixi yazın, oxuyun, PDF-ə çevirin.
5. ~~**Aykaç-a yazın**~~ Göndərildi (06.12.2026); Aykaç cavab verdi, istədiyi istinad (IEEE Access 2026) əlavə olundu. İstəsəniz göndərişdən sonra əlyazmanı ona göndərə bilərsiniz (oxumağı təklif edib). Ekşioğlu-ya da (İşeri cədvəllərinin repoda saxlanması üçün icazə + 10 uyğunsuz xana) göndərildi. Ekşioğlu-nun cavabını gözləyirik; gələndə Claude-a göstərin.
5a. **Seçim tarixçəsini təsdiqləyin (ikinci rəydən sonra, 06.12.2026).** Draft-ın Methods bölməsində ("Selection history") yazılıb ki, 6 dəyişmə kitab korpusunda seçilib, amma k = 6 kitab və şərh korpusunun köhnə nüsxəsi təhlil olunandan sonra, əvvəlcədən qayda olmadan təyin edilib; ona görə şərhlərin nəticəsi k = 6 seçiminə təsir etmiş ola bilər. Əgər 6-da dayanmağı şərhlərə baxmazdan əvvəl qərara almısınızsa, Claude-a deyin: cümlə gücləndirilər. Rəyin cavab cədvəli: `docs/review/major_revision_2026-12-06.md`.
5b. **Göndərişdən dərhal əvvəl yeni release.** Rəydən sonrakı dəyişikliklər v0.7-də yoxdur. Göndərməzdən əvvəl Claude-a deyin, v0.8 release-i yaradılsın (məqalə concept DOI göstərdiyi üçün mətndə dəyişiklik lazım deyil).
6. **Göndərin.** Elsevier Editorial Manager: `manuscript.pdf`, `highlights.txt`, cover letter; ORCID. Ətraflısı: `paper/ijie/submission_notes.md`.
7. **İstəyə görə:** preprint-i arXiv-ə qoyun (pulsuzdur, görünürlüyü artırır). Elsevier buna icazə verir, amma jurnalın paylaşma qaydasını yoxlayın.

### 14. Süni intellekt istifadəsini açıqlayın

Elsevier generativ süni intellekt istifadəsinin ayrıca bəyanatını istəyir. Mətn draft-dadır: "Declarations" və "Use of AI tools" bölmələri; 13-cü addımın 3-cü bəndinə baxın.

### 15. Son yoxlama

- **Aykaç cavab verdi (06.12.2026).** İstifadə uyğundur; istədiyi istinad (Aykaç, Ozkan, Samet 2026, IEEE Access) draft-a və `references.bib`-ə əlavə olundu, ad "Aykaç" yazılır.
- Göndərməzdən əvvəl `python -X utf8 run_all.py` əmrini işə salın (~5 saat, əsasən `power_sim.py` və `study_design_checks.py`). Son addım (`tests/check_paper_numbers.py`) məqalədəki rəqəmləri `results/` qovluğundakı fayllarla avtomatik tutuşdurur. Hamısı "OK" olmalıdır.
- Mətni əl ilə dəyişmisinizsə və yeni rəqəm əlavə etmisinizsə, Claude-dan həmin rəqəmi yoxlayıcıya da əlavə etməsini istəyin.
