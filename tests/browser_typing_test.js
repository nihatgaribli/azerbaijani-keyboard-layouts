// Yazı testi proqramının REAL brauzerdə (Chrome/Edge) uçdan-uca yoxlaması.
// Düymələr Chrome-un daxili giriş sistemi (CDP Input.dispatchKeyEvent) ilə göndərilir:
// hər simvol düzülüşə uyğun fiziki düymə kodu ilə (məs. QÜERTY+6-da "ə" → KeyJ).
// Fayl yükləmə real şəkildə yoxlanılır; ekran görüntüləri çəkilir.
//
// Quraşdırma (bir dəfə):  npm install puppeteer-core@23.11.1
// İşə salmaq:
//   node tests/browser_typing_test.js <brauzer.exe> study/typing_test.html <çıxış_qovluğu> [ekran_qovluğu]
// Gözlənilən: bütün sətirlər "OK"; çıxış qovluğunda P90_S0_*.json və P90_S3_*.json.
const fs = require("fs");
const path = require("path");
const puppeteer = require("puppeteer-core");

const [browserPath, htmlPath, outDir, shotDir] = process.argv.slice(2);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let seed = 12345;
const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);   // sabit seed

async function session(browser, sess, typeLayout, opts = {}) {
  const page = await browser.newPage();
  await page.setViewport({ width: 1100, height: 720 });
  const cdp = await page.createCDPSession();
  await cdp.send("Browser.setDownloadBehavior", { behavior: "allow", downloadPath: path.resolve(outDir) });
  await page.goto("file:///" + path.resolve(htmlPath).replace(/\\/g, "/"));
  const CFG = await page.evaluate("CONFIG");
  const codeOf = {};
  for (const [code, ch] of Object.entries(CFG.layouts[typeLayout])) codeOf[ch] = code;
  const shot = async (name) => { if (shotDir && opts.shots) await page.screenshot({ path: path.join(shotDir, name) }); };

  async function key(k, code, text) {
    if (text) {
      await cdp.send("Input.dispatchKeyEvent", { type: "keyDown", key: k, code, text, unmodifiedText: text });
    } else {
      const vk = { Enter: 13, Backspace: 8 }[k];
      await cdp.send("Input.dispatchKeyEvent", { type: "rawKeyDown", key: k, code, windowsVirtualKeyCode: vk });
    }
    await cdp.send("Input.dispatchKeyEvent", { type: "keyUp", key: k, code });
    await sleep(70 + rnd() * 40);                         // 70–110 ms: inandırıcı sürət
  }
  async function typeSentence(s, withError) {
    for (let i = 0; i < s.length; i++) {
      if (withError && i === 2) { await key("x", codeOf["x"], "x"); await key("Backspace", "Backspace"); }
      const ch = s[i];
      if (ch === " ") await key(" ", "Space", " ");
      else await key(ch, codeOf[ch], ch);
    }
    await key("Enter", "Enter");
  }
  const target = () => page.$eval("#target", (e) => e.textContent);
  const bannerVisible = () => page.$eval("#layout-banner", (e) => !e.classList.contains("hidden"));

  await page.type("#pid", "P90");
  await page.select("#session", String(sess));
  await shot("1_qurulum.png");
  await page.click("#btn-start");
  await shot("2_telimat.png");
  await page.click("#btn-go");
  await page.focus("#typing");
  const plan = CFG.sessions[sess];
  let banner = false;
  const nPre = plan.practiceMin ? (opts.practiceN ?? 2) : plan.warmup.length;
  for (let i = 0; i < nPre; i++) {
    const t = await target();
    if (opts.stopAfterBanner && i === 1) {             // yarım cümlə yazıb xəbərdarlığı yoxla
      for (const ch of t.slice(0, 25)) await key(ch, ch === " " ? "Space" : codeOf[ch], ch);
      banner = await bannerVisible();
      await shot("5_sehv_duzulus_xeberdarligi.png");
      await page.close();
      return { banner };
    }
    await typeSentence(t, false);
  }
  if (plan.practiceMin) await page.click("#btn-skip");
  await page.click("#btn-go");
  await page.focus("#typing");
  const set = CFG.sets[plan.set];
  for (let i = 0; i < set.length; i++) {
    const t = await target();
    if (t !== set[i]) throw new Error(`sessiya ${sess}: cümlə ${i + 1} gözləniləndən fərqlidir`);
    if (i === 1) {
      for (const ch of t.slice(0, 20)) await key(ch, ch === " " ? "Space" : codeOf[ch], ch);
      await shot("3_yazi.png");
      await page.$eval("#typing", (e) => { e.value = ""; });   // görüntüdən sonra cümləni yenidən yaz
      await typeSentence(t, false);
    } else {
      await typeSentence(t, true);                         // hər cümlədə 1 səhv + Backspace
    }
    banner ||= await bannerVisible();
  }
  let breakOk = true;
  for (const [k, block] of (plan.baseline || []).entries()) {        // sessiya 0: fasilə + baza hissələri
    await page.waitForSelector("#s-intro:not(.hidden)");
    const t0 = await page.$eval("#btn-go", (e) => [e.disabled, e.textContent]);
    await sleep(2200);
    const t1 = await page.$eval("#btn-go", (e) => [e.disabled, e.textContent]);
    breakOk &&= t0[0] && t1[0] && t0[1] !== t1[1];                   // düymə bağlıdır, sayğac real işləyir
    if (k === 0 && shotDir) await page.screenshot({ path: path.join(shotDir, "6_fasile.png") });
    await page.$eval("#btn-go", (e) => { e.disabled = false; });       // testdə 60 s gözləmirik
    await page.click("#btn-go");
    await page.focus("#typing");
    for (let i = 0; i < block.length; i++) {
      const t = await target();
      if (t !== block[i]) throw new Error(`sessiya ${sess}: baza ${k + 1}.${i + 1} gözləniləndən fərqlidir`);
      await typeSentence(t, false);
    }
  }
  await page.waitForSelector("#s-done:not(.hidden)");
  await sleep(1500);
  await shot("4_son.png");
  const summary = await page.$eval("#done-summary", (e) => e.textContent);
  await page.close();
  return { banner, summary, breakOk };
}

(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  if (shotDir) fs.mkdirSync(shotDir, { recursive: true });
  const browser = await puppeteer.launch({ executablePath: browserPath, headless: true, args: ["--no-first-run"] });
  const out = [];
  try {
    const s0 = await session(browser, 0, "QÜERTY-Az");
    const s3 = await session(browser, 3, "QÜERTY+6", { shots: true });
    const bad = await session(browser, 3, "QÜERTY-Az", { stopAfterBanner: true, shots: true });
    const files = fs.readdirSync(outDir).filter((f) => f.endsWith(".json"));
    for (const [s, r] of [[0, s0], [3, s3]]) {
      const f = files.find((x) => x.startsWith(`P90_S${s}_`));
      if (!f) { out.push(`sessiya ${s}: XƏTA — fayl yüklənmədi`); continue; }
      const d = JSON.parse(fs.readFileSync(path.join(outDir, f), "utf8"));
      const test = d.trials.filter((t) => t.phase === "test");
      const okText = test.every((t) => t.transcribed === t.presented);
      const bs = test.filter((t) => t.events.some((e) => e[1] === "Backspace")).length;
      const schwa = test.flatMap((t) => t.events).find((e) => e[1] === "ə");
      const base = d.trials.filter((t) => t.phase === "baseline");
      const okBase = s !== 0 || (base.length === 25 && base.every((t) => t.transcribed === t.presented) &&
        base.filter((t) => t.block === 1).length === 13 && base.filter((t) => t.block === 2).length === 12 && r.breakOk);
      const ok = test.length === 15 && okText && d.layout_check.mismatches === 0 && !r.banner && bs === 14 && okBase;
      out.push(`sessiya ${s}: ${ok ? "OK" : "XƏTA"} — fayl ${f}; test ${test.length}; mətn eyni: ${okText}; ` +
               `Backspace olan cümlə ${bs}; "ə" düyməsi ${schwa ? schwa[2] : "-"}; ${r.summary}` +
               (s === 0 ? `; baza ${base.length} (fasilə sayğacı: ${r.breakOk})` : ""));
    }
    out.push(`səhv düzülüş xəbərdarlığı: ${bad.banner ? "OK" : "XƏTA"}`);
  } finally {
    await browser.close();
  }
  console.log(out.join("\n"));
  if (out.some((l) => l.includes("XƏTA"))) process.exit(1);
})();
