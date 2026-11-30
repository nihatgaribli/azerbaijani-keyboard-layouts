// Yazı testi proqramının uçdan-uca yoxlaması (jsdom). İşə salmaq:
//   npm install jsdom@24.1.3
//   node tests/e2e_typing_test.js study/typing_test.html <çıxış_qovluğu>
// Gözlənilən: 4 sətir "OK". "navigation not implemented" mesajları jsdom-un fayl yükləməni
// dəstəkləməməsindəndir (brauzerdə yoxdur); nəticə localStorage ehtiyat nüsxəsindən yoxlanılır.
const fs = require("fs");
const { JSDOM } = require("jsdom");
const html = fs.readFileSync(process.argv[2], "utf8");
const outDir = process.argv[3];
const CFG = JSON.parse(html.match(/const CONFIG = (\{.*?\});\n/s)[1]);

function run(session, typeWithLayout, opts = {}) {
  const dom = new JSDOM(html, { runScripts: "dangerously", url: "https://test.local/", pretendToBeVisual: true });
  const w = dom.window, d = w.document;
  let downloaded = null;
  w.URL.createObjectURL = (blob) => { downloaded = blob; return "blob:x"; };
  w.URL.revokeObjectURL = () => {};
  const inv = {};  // hərf → code
  for (const [code, ch] of Object.entries(CFG.layouts[typeWithLayout])) inv[ch] = code;
  const input = d.getElementById("typing");
  const key = (k, code) => input.dispatchEvent(new w.KeyboardEvent("keydown", { key: k, code, bubbles: true }));
  function typeSentence(s, withError) {
    for (let i = 0; i < s.length; i++) {
      const ch = s[i];
      if (withError && i === 3) { key("x", inv["x"]); input.value += "x"; key("Backspace", "Backspace"); input.value = input.value.slice(0, -1); }
      key(ch, ch === " " ? "Space" : inv[ch]); input.value += ch;
    }
    key("Enter", "Enter");
  }
  d.getElementById("pid").value = "p07";
  d.getElementById("session").value = String(session);
  d.getElementById("btn-start").click();
  const plan = CFG.sessions[session];
  let bannerSeen = false;
  if (plan.practiceMin) {
    d.getElementById("btn-go").click();
    for (let i = 0; i < 2; i++) typeSentence(d.getElementById("target").textContent, false);
    bannerSeen ||= !d.getElementById("layout-banner").classList.contains("hidden");
    d.getElementById("btn-skip").click();
  } else {
    d.getElementById("btn-go").click();
    for (let i = 0; i < plan.warmup.length; i++) typeSentence(d.getElementById("target").textContent, false);
  }
  if (d.getElementById("intro-title").textContent !== "Test") throw new Error("test təlimatı göstərilmədi");
  d.getElementById("btn-go").click();
  const set = CFG.sets[plan.set];
  for (let i = 0; i < set.length; i++) {
    if (d.getElementById("target").textContent !== set[i]) throw new Error(`cümlə ${i} uyğun deyil`);
    typeSentence(set[i], i === 0);
    if (i === 0) bannerSeen ||= !d.getElementById("layout-banner").classList.contains("hidden");
  }
  let breakLocked = true;
  for (const [k, block] of (plan.baseline || []).entries()) {       // sessiya 0: fasilə + baza hissələri
    if (!d.getElementById("intro-title").textContent.startsWith("Fasilə")) throw new Error(`baza hissəsi ${k + 1}: fasilə ekranı yoxdur`);
    const go = d.getElementById("btn-go");
    breakLocked &&= go.disabled;                                     // fasilə bitənə qədər düymə bağlı olmalıdır
    go.disabled = false; go.click();                                 // testdə 60 s gözləmirik
    for (let i = 0; i < block.length; i++) {
      if (d.getElementById("target").textContent !== block[i]) throw new Error(`baza ${k + 1}.${i} uyğun deyil`);
      typeSentence(block[i], false);
    }
  }
  if (d.getElementById("s-done").classList.contains("hidden")) throw new Error("son ekran göstərilmədi");
  const keys = Object.keys(w.localStorage);
  const json = JSON.parse(w.localStorage.getItem(keys[0]));
  return { json, downloaded: !!downloaded, bannerSeen, breakLocked, file: keys[0] };
}

const out = [];
// 1) düzgün düzülüş, sessiya 3 (məşq + test)
const a = run(3, "QÜERTY+6");
const test = a.json.trials.filter((t) => t.phase === "test");
const ok1 = a.json.participant === "P07" && a.json.session === 3 && a.json.layout === "QÜERTY+6" &&
  test.length === 15 && test.every((t, i) => t.presented === CFG.sets[3][i] && t.transcribed === t.presented) &&
  a.json.layout_check.mismatches === 0 && a.downloaded && !a.bannerSeen &&
  test[0].events.some((e) => e[1] === "Backspace") && test[0].events.at(-1)[1] === "Enter";
out.push(`1) sessiya 3, düzgün düzülüş: ${ok1 ? "OK" : "XƏTA"} (məşq ${a.json.trials.filter(t=>t.phase==="practice").length}, test ${test.length}, fayl ${a.file})`);
fs.writeFileSync(`${outDir}/P07_S3_jsdom.json`, JSON.stringify(a.json));
// 2) səhv düzülüş: sessiya 3-də QÜERTY-Az ilə yazılır → xəbərdarlıq görünməlidir
const b = run(3, "QÜERTY-Az");
const ok2 = b.bannerSeen && b.json.layout_check.mismatches > 0;
out.push(`2) səhv düzülüş xəbərdarlığı: ${ok2 ? "OK" : "XƏTA"} (uyğunsuz ${b.json.layout_check.mismatches}/${b.json.layout_check.checked})`);
// 3) sessiya 0 və 6 (isinmə + test, QÜERTY-Az)
for (const s of [0, 6]) {
  const c = run(s, "QÜERTY-Az");
  const base = c.json.trials.filter(t => t.phase === "baseline");
  const want = (CFG.sessions[s].baseline || []).flat();
  const okBase = base.length === want.length && base.every((t, i) => t.presented === want[i] && t.block === (i < CFG.sessions[s].baseline[0].length ? 1 : 2))
    && (s !== 0 || (want.length === 25 && c.breakLocked));
  const ok = c.json.trials.filter(t => t.phase === "warmup").length === 3 && c.json.trials.filter(t => t.phase === "test").length === 15 && c.json.layout_check.mismatches === 0 && okBase;
  out.push(`3) sessiya ${s}: ${ok ? "OK" : "XƏTA"} (baza ${base.length}${s === 0 ? `, fasilədə düymə bağlı: ${c.breakLocked}` : ""})`);
  fs.writeFileSync(`${outDir}/P07_S${s}_jsdom.json`, JSON.stringify(c.json));
}
console.log(out.join("\n"));
if (out.some((l) => l.includes("XƏTA"))) process.exit(1);
