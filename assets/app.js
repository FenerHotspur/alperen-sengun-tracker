"use strict";
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } } };

const T = {
  en: {
    skip: "Skip to season", nSeason: "Season", nMiles: "Milestones", nCompare: "Compare", nCareer: "Career", nRecords: "Records", nLegends: "Legends", hLegends: "The legends before him", legSub: "Rockets greats, Turkish pioneers and the stars his game is measured against.", legMore: "Read the full heritage page",
    pts: "Points", reb: "Rebounds", ast: "Assists", stripHint: "Each bar is one game. Tap or slide across them.",
    win: "Win", loss: "Loss", home: "vs", away: "at", dnp: "Did not play", min: "min", fg: "shooting", avg: "average",
    dd: "Double-double", td: "Triple-double", next: "Next game", d: "days", h: "hours", m: "minutes", started: "Under way. The box score lands here after the game.",
    yours: "your time", ist: "in Türkiye", cal: "Add to calendar", noNext: "Upcoming games have not been added yet.", tbd: "Time to be confirmed",
    hSeason: "This season", seasonSub: (g, d) => `${g} games played, last one on ${d}. Below each average: his last five games.`, last5: "last five",
    tdS: "triple-doubles", ddS: "double-doubles", stl: "steals", blk: "blocks", mpg: "minutes", tov: "turnovers", fgp: "field goals", tpp: "three-pointers", ftp: "free throws", ts: "true shooting",
    hMiles: "What comes next", milesSub: "Career NBA regular season. The estimates assume he keeps this season’s averages.",
    mPts: "career points", mReb: "career rebounds", mAst: "career assists", mTd: (n) => `Triple-double no. ${n}`, togo: (n) => `${n} to go`, inG: (n) => `about ${n} ${n === 1 ? "game" : "games"} at this pace`, tdRate: (a, b) => `${a} in ${b} games this season`,
    hCompare: "Against the other big men", pg: "Per game", p36: "Per 36 min", player: "Player", cmpNote: "Şengün’s row follows the live game log. The other players are a snapshot from 20 December 2026. The best figure in each column is bold.",
    hCareer: "Season by season", careerSub: (c) => `${c.gp} games, ${c.pts} points, ${c.reb} rebounds, ${c.ast} assists and ${c.triple_doubles} triple-doubles in the NBA regular season.`,
    season: "Season", games: "Games", hRecords: (n) => `${n} records`, all: "All", more: (n) => `Show all ${n}`, cat: { NBA: "NBA", Rockets: "Rockets", "Türkiye": "Türkiye", Pace: "Pace" },
    hPhotos: "Photos", photoBy: "Photo", hShare: "Take the game with you", shareSub: "Pick any game at the top of the page. The card follows your choice.", dl45: "Save as post", dl916: "Save as story", cardAlt: "Share card preview",
    foot: (u) => `Box scores: ESPN public data, checked several times a day. Last checked ${u}. Anything the source does not provide is shown as a dash. Unofficial fan project, not affiliated with the NBA or the Houston Rockets.`,
    fHeritage: "Legends", fHumanity: "Humanity", fStatus: "Status", fControl: "Control center", err: "The statistics could not be loaded. Reload the page to try again.", title: "Alperen Şengün — 2026–27 season, game by game",
  },
  tr: {
    skip: "Sezona geç", nSeason: "Sezon", nMiles: "Eşikler", nCompare: "Kıyas", nCareer: "Kariyer", nRecords: "Rekorlar", nLegends: "Efsaneler", hLegends: "Ondan önceki efsaneler", legSub: "Rockets’ın büyükleri, Türk basketbolunun öncüleri ve oyununun izini taşıdığı yıldızlar.", legMore: "Efsaneler sayfasının tamamını aç",
    pts: "Sayı", reb: "Ribaund", ast: "Asist", stripHint: "Her çubuk bir maç. Dokun ya da üzerinde kaydır.",
    win: "Galibiyet", loss: "Mağlubiyet", home: "iç saha", away: "deplasman", dnp: "Oynamadı", min: "dk", fg: "şut", avg: "ortalama",
    dd: "Double-double", td: "Triple-double", next: "Sıradaki maç", d: "gün", h: "saat", m: "dakika", started: "Maç başladı. İstatistikler maçtan sonra burada olacak.",
    yours: "senin saatinle", ist: "Türkiye saatiyle", cal: "Takvime ekle", noNext: "Gelecek maçlar henüz eklenmedi.", tbd: "Saat kesinleşmedi",
    hSeason: "Bu sezon", seasonSub: (g, d) => `${g} maç oynadı, sonuncusu ${d}. Her ortalamanın altında son beş maçı var.`, last5: "son beş maç",
    tdS: "triple-double", ddS: "double-double", stl: "top çalma", blk: "blok", mpg: "dakika", tov: "top kaybı", fgp: "şut isabeti", tpp: "üçlük", ftp: "serbest atış", ts: "gerçek şut yüzdesi",
    hMiles: "Sırada ne var", milesSub: "NBA normal sezon kariyeri. Tahminler bu sezonki ortalamalarını koruyacağını varsayar.",
    mPts: "kariyer sayısı", mReb: "kariyer ribaundu", mAst: "kariyer asisti", mTd: (n) => `${n}. triple-double`, togo: (n) => `${n} kaldı`, inG: (n) => `bu tempoyla yaklaşık ${n} maç`, tdRate: (a, b) => `bu sezon ${b} maçta ${a}`,
    hCompare: "Diğer uzunların yanında", pg: "Maç başına", p36: "36 dakikada", player: "Oyuncu", cmpNote: "Şengün’ün satırı güncel maç kaydından gelir. Diğer oyuncuların verisi 20 Aralık 2026 tarihlidir. Her sütunun en iyisi kalın yazılıdır.",
    hCareer: "Sezon sezon", careerSub: (c) => `NBA normal sezonunda ${c.gp} maç, ${c.pts} sayı, ${c.reb} ribaund, ${c.ast} asist ve ${c.triple_doubles} triple-double.`,
    season: "Sezon", games: "Maç", hRecords: (n) => `${n} rekor`, all: "Hepsi", more: (n) => `${n} rekorun hepsini göster`, cat: { NBA: "NBA", Rockets: "Rockets", "Türkiye": "Türkiye", Pace: "Tempo" },
    hPhotos: "Fotoğraflar", photoBy: "Fotoğraf", hShare: "Maçı yanında götür", shareSub: "Sayfanın başından istediğin maçı seç, kart ona göre değişir.", dl45: "Gönderi olarak kaydet", dl916: "Hikâye olarak kaydet", cardAlt: "Paylaşım kartı önizlemesi",
    foot: (u) => `Maç istatistikleri: ESPN açık verisi, günde birkaç kez kontrol edilir. Son kontrol ${u}. Kaynağın vermediği değerler çizgiyle gösterilir. Resmî olmayan bir taraftar projesidir, NBA veya Houston Rockets ile bağlantısı yoktur.`,
    fHeritage: "Efsaneler", fHumanity: "İnsanlık", fStatus: "Durum", fControl: "Kontrol merkezi", err: "İstatistikler yüklenemedi. Tekrar denemek için sayfayı yenile.", title: "Alperen Şengün — 2026–27 sezonu, maç maç",
  },
};

let lang = store.get("as_lang");
if (!T[lang]) lang = /^tr/i.test(navigator.language || "") ? "tr" : "en";
let t = T[lang], S, sched = [], recTr = {}, photos = [], legends = [], stat = {}, games = [], sel = 0, metric = "pts", per = "pg", cat = "all", allRecs = false;

const loc = () => (lang === "tr" ? "tr-TR" : "en-GB");
const num = (v, d) => (v == null || Number.isNaN(v) ? "—" : Number(v).toLocaleString(loc(), d == null ? {} : { minimumFractionDigits: d, maximumFractionDigits: d }));
const pct = (v) => (v == null ? "—" : lang === "tr" ? "%" + num(v, 1) : num(v, 1) + "%");
const day = (iso, long) => new Date(iso + "T12:00:00Z").toLocaleDateString(loc(), { day: "numeric", month: long ? "long" : "short", timeZone: "UTC" });
const mean = (a) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : null);
const tens = (g) => ["pts", "reb", "ast", "stl", "blk"].filter((k) => (g[k] || 0) >= 10).length;
const played = () => games.filter((g) => !g.dnp && g.min > 0);
const seg = (el, items, cur, fn) => {
  el.innerHTML = items.map(([k, l]) => `<button data-k="${esc(k)}" aria-pressed="${k === cur}">${esc(l)}</button>`).join("");
  el.onclick = (e) => { const b = e.target.closest("button"); if (b) fn(b.dataset.k); };
};
const oppText = (g) => (lang === "tr" ? `${g.opponent} (${g.home ? t.home : t.away})` : `${g.home ? t.home : t.away} ${g.opponent}`);
const result = (g) => {
  const m = /^([WL])\s*(.+)$/.exec(g.score || "");
  return m ? `${m[1] === "W" ? t.win : t.loss} ${m[2]}` : g.score || "—";
};

function drawGame() {
  const g = games[sel], big = $("#big"), v = g[metric];
  big.textContent = g.dnp ? "—" : v ?? "—";
  big.classList.toggle("dnp", !!g.dnp);
  const n = tens(g), tag = n >= 3 ? t.td : n === 2 ? t.dd : "";
  const parts = [`<strong>${esc(oppText(g))}</strong>`, `<span>${esc(day(g.date, true))}</span>`, `<span>${esc(result(g))}</span>`];
  if (g.dnp) parts.push(`<span>${t.dnp}</span>`);
  else {
    parts.push(`<span>${["pts", "reb", "ast"].map((k) => `${num(g[k])} ${t[k].toLocaleLowerCase(loc())}`).join(", ")}</span>`, `<span class="dim">${num(g.min)} ${t.min}, ${num(g.fgm)}/${num(g.fga)} ${t.fg}</span>`);
    if (tag) parts.push(`<span class="tag">${tag}</span>`);
  }
  $("#line").innerHTML = parts.join("");
  document.querySelectorAll("#strip button").forEach((b, i) => b.setAttribute("aria-pressed", i === sel));
  drawCard($("#card"), 1080, 1350);
}

function drawStrip() {
  const max = Math.max(...played().map((g) => g[metric] || 0)) * 1.06;
  const up = upcoming().slice(0, 12);
  const avg = mean(played().map((g) => g[metric] || 0));
  $("#strip").innerHTML = games.map((g, i) => `<button class="${g.dnp ? "dnp" : ""}" style="--h:${(((g[metric] || 0) / max) * 100).toFixed(1)}%;--i:${i}" data-i="${i}" tabindex="${i === sel ? 0 : -1}" aria-label="${esc(`${day(g.date)}, ${g.opponent}: ${g.dnp ? t.dnp : num(g[metric]) + " " + t[metric]}`)}"></button>`).join("")
    + up.map((g, i) => `<i class="${i ? "" : "nx"}" title="${esc(g.opponent)}"></i>`).join("")
    + `<div class="avg" style="bottom:${((avg / max) * 100).toFixed(1)}%"><span>${num(avg, 1)} ${t.avg}</span></div>`;
  $("#axis").innerHTML = `<span>${esc(day(games[0].date))}</span>` + (up.length ? `<span>${esc(new Date(up[up.length - 1].tipoff).toLocaleDateString(loc(), { day: "numeric", month: "short" }))}</span>` : `<span>${esc(day(games[games.length - 1].date))}</span>`);
}

const pick = (i) => { if (i === sel || !games[i]) return; sel = i; drawGame(); };
function bindStrip() {
  const s = $("#strip"); let down = false;
  const at = (x) => { const r = s.querySelectorAll("button"); if (!r.length) return; const a = r[0].getBoundingClientRect().left, b = r[r.length - 1].getBoundingClientRect().right; pick(Math.max(0, Math.min(r.length - 1, Math.floor(((x - a) / (b - a)) * r.length)))); };
  s.addEventListener("pointerdown", (e) => { down = true; at(e.clientX); });
  addEventListener("pointerup", () => { down = false; }); addEventListener("pointercancel", () => { down = false; });
  s.addEventListener("pointermove", (e) => { if (down || e.pointerType === "mouse") at(e.clientX); });
  s.addEventListener("click", (e) => { const b = e.target.closest("button"); if (b && e.detail === 0) pick(+b.dataset.i); });
  s.addEventListener("keydown", (e) => {
    const d = { ArrowLeft: -1, ArrowRight: 1, Home: -999, End: 999 }[e.key]; if (!d) return;
    e.preventDefault(); pick(Math.max(0, Math.min(games.length - 1, sel + d)));
    const b = s.querySelectorAll("button"); b.forEach((x, i) => { x.tabIndex = i === sel ? 0 : -1; }); b[sel].focus();
  });
}

const upcoming = () => sched.filter((g) => new Date(g.tipoff).getTime() > Date.now() - 3 * 36e5);
let nextKey = "";
function drawNext() {
  const g = upcoming()[0], el = $("#next");
  if (!g) { el.innerHTML = `<p class="dim">${t.noNext}</p>`; return; }
  const tip = new Date(g.tipoff), left = tip - Date.now(), key = lang + g.tipoff + (left <= 0);
  if (key !== nextKey) {
    nextKey = key;
    const f = (tz) => tip.toLocaleString(loc(), { weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit", hour12: false, ...(tz ? { timeZone: tz } : {}) });
    const mine = f(), ist = tip.toLocaleString(loc(), { weekday: "short", hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "Europe/Istanbul" });
    const same = f("Europe/Istanbul") === mine;
    el.innerHTML = `<p class="dim">${t.next}</p><p class="opp">${esc(oppText(g))}</p>`
      + (left > 0 ? `<div class="clock"><div><b id="cd"></b><span>${t.d}</span></div><div><b id="ch"></b><span>${t.h}</span></div><div><b id="cm"></b><span>${t.m}</span></div></div>` : `<p>${t.started}</p>`)
      + (g.time_tbd ? `<p>${t.tbd}</p>` : `<p>${esc(mine)}${same ? "" : ` <span class="dim">(${t.yours})</span>`}</p>${same ? "" : `<p class="dim">${esc(ist)} ${t.ist}</p>`}`)
      + `<a class="cal" href="${icsUrl(g)}" download="rockets-${esc(g.abbr)}.ics">${t.cal}</a>`;
  }
  if (left > 0) { const m = Math.floor(left / 6e4); $("#cd").textContent = Math.floor(m / 1440); $("#ch").textContent = Math.floor((m % 1440) / 60); $("#cm").textContent = m % 60; }
}
function icsUrl(g) {
  const z = (d) => d.toISOString().replace(/[-:]|\.\d{3}/g, ""), a = new Date(g.tipoff);
  return "data:text/calendar;charset=utf-8," + encodeURIComponent(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//sengun tracker//EN", "BEGIN:VEVENT", `UID:${g.tipoff}-${g.abbr}@sengun-tracker`, `DTSTAMP:${z(new Date())}`, `DTSTART:${z(a)}`, `DTEND:${z(new Date(+a + 9e6))}`, `SUMMARY:${g.home ? `${g.opponent} @ Houston Rockets` : `Houston Rockets @ ${g.opponent}`}`, "END:VEVENT", "END:VCALENDAR"].join("\r\n"));
}

function drawSeason() {
  const c = S.current_season, p = played(), l5 = p.slice(-5);
  $("#seasonSub").textContent = t.seasonSub(num(c.gp), day(p[p.length - 1].date, true));
  $("#figs").innerHTML = [["pts", c.ppg], ["reb", c.rpg], ["ast", c.apg]].map(([k, v]) => `<div class="fig"><div class="n">${num(v, 1)}</div><div class="l">${t[k]}</div><div class="d"><b>${num(mean(l5.map((g) => g[k])), 1)}</b> ${t.last5}</div></div>`).join("");
  $("#minor").innerHTML = [[num(c.triple_doubles_season), t.tdS], [num(c.double_doubles), t.ddS], [pct(c.fg_pct), t.fgp], [pct(c.tp_pct), t.tpp], [pct(c.ft_pct), t.ftp], [pct(c.ts_pct), t.ts], [num(c.spg, 1), t.stl], [num(c.bpg, 1), t.blk], [num(c.mpg, 1), t.mpg]].map(([v, l]) => `<div><b>${v}</b>${l}</div>`).join("");
}

function drawMiles() {
  const c = S.career_totals_nba, s = S.current_season;
  const step = (v, by) => (Math.floor(v / by) + 1) * by;
  const rows = [["pts", 1000, s.ppg, t.mPts], ["reb", 500, s.rpg, t.mReb], ["ast", 500, s.apg, t.mAst]].map(([k, by, r, l]) => { const to = step(c[k], by); return { title: `${num(to)} ${l}`, f: 1 - (to - c[k]) / by, left: t.togo(num(to - c[k])), sm: t.inG(Math.ceil((to - c[k]) / r)) }; }).sort((a, b) => b.f - a.f);
  $("#mileList").innerHTML = rows.map((m) => `<div class="mile"><div class="t">${m.title}</div><div class="track"><b style="width:${(m.f * 100).toFixed(1)}%"></b></div><div class="r">${m.left}<br><span class="dim">${m.sm}</span></div></div>`).join("")
    + `<div class="mile"><div class="t">${t.mTd(c.triple_doubles + 1)}</div><div class="dim sm">${t.tdRate(s.triple_doubles_season, s.gp)}</div><div></div></div>`;
}

function drawCompare() {
  seg($("#per"), [["pg", t.pg], ["p36", t.p36]], per, (k) => { per = k; drawCompare(); });
  const full = S.comparison_players.filter((p) => ["gp", "mpg", "ppg", "rpg", "apg", "spg", "bpg", "fg_pct", "tp_pct", "ts_pct"].every((k) => p[k] != null));
  const cols = [["ppg", t.pts, 1], ["rpg", t.reb, 1], ["apg", t.ast, 1], ["spg", t.stl, 1], ["bpg", t.blk, 1], ["fg_pct", t.fgp], ["tp_pct", t.tpp], ["ts_pct", t.ts]];
  const val = (p, k, rate) => (rate && per === "p36" ? (p[k] * 36) / p.mpg : p[k]);
  const best = Object.fromEntries(cols.map(([k, , r]) => [k, Math.max(...full.map((p) => +val(p, k, r).toFixed(1)))]));
  $("#cmp").innerHTML = `<thead><tr><th scope="col">${t.player}</th>${cols.map((c) => `<th scope="col">${c[1]}</th>`).join("")}</tr></thead><tbody>` + full.map((p) => `<tr class="${p.name === S.player.name ? "me" : ""}"><th scope="row">${esc(p.name)}</th>${cols.map(([k, , r]) => { const v = val(p, k, r); return `<td class="${+v.toFixed(1) === best[k] ? "best" : ""}">${r ? num(v, 1) : pct(v)}</td>`; }).join("")}</tr>`).join("") + "</tbody>";
  $("#cmpNote").textContent = t.cmpNote;
}

function drawCareer() {
  const c = S.career_totals_nba;
  $("#careerSub").textContent = t.careerSub({ gp: num(c.gp), pts: num(c.pts), reb: num(c.reb), ast: num(c.ast), triple_doubles: num(c.triple_doubles) });
  const rows = [...S.seasons].reverse();
  $("#seasons").innerHTML = `<thead><tr>${[t.season, t.games, t.pts, t.reb, t.ast, t.fgp, t.tpp].map((h) => `<th scope="col">${h}</th>`).join("")}</tr></thead><tbody>` + rows.map((s, i) => `<tr class="${i ? "" : "cur"}"><th scope="row">${esc(s.season)}</th><td>${num(s.gp)}</td><td>${num(s.ppg, 1)}</td><td>${num(s.rpg, 1)}</td><td>${num(s.apg, 1)}</td><td>${pct(s.fg_pct)}</td><td>${pct(s.tp_pct)}</td></tr>`).join("") + "</tbody>";
}

function drawRecords() {
  const cats = [...new Set(S.records.map((r) => r.category))];
  seg($("#cats"), [["all", t.all], ...cats.map((c) => [c, t.cat[c] || c])], cat, (k) => { cat = k; drawRecords(); });
  const list = S.records.filter((r) => cat === "all" || r.category === cat).sort((a, b) => b.date.localeCompare(a.date));
  $("#hRecords").textContent = t.hRecords(list.length);
  const when = (d) => (/^\d{4}-\d\d-\d\d$/.test(d) ? new Date(d + "T12:00Z").toLocaleDateString(loc(), { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }) : /^\d{4}-\d\d$/.test(d) ? new Date(d + "-15T12:00Z").toLocaleDateString(loc(), { month: "long", year: "numeric", timeZone: "UTC" }) : d);
  const short = !allRecs && list.length > 8;
  $("#moreRecs").hidden = !short; $("#moreRecs").textContent = t.more(list.length);
  $("#recs").innerHTML = (short ? list.slice(0, 8) : list).map((r) => { const [a, b] = (lang === "tr" && recTr[r.title]) || [r.title, r.detail]; return `<li><time>${esc(when(r.date))}</time><b>${esc(a)}</b>${esc(b)}</li>`; }).join("");
}

function drawPhotos() {
  const ok = photos.filter((p) => p.src && p.author && p.license && p.source_url);
  $("#photos").hidden = !ok.length;
  $("#photoList").innerHTML = ok.map((p) => `<figure><img src="${esc(p.src)}" alt="${esc((lang === "tr" && p.alt_tr) || p.alt || S.player.name)}" loading="lazy"><figcaption>${t.photoBy}: <a href="${esc(p.source_url)}">${esc(p.author)}</a>, <a href="${esc(p.license_url || p.source_url)}">${esc(p.license)}</a></figcaption></figure>`).join("");
}

function drawLegends() {
  $("#legends").hidden = !legends.length;
  $("#legs").innerHTML = legends.map((l) => `<li><time>${esc(lang === "tr" ? l.era.replace("Present", "günümüz") : l.era)}</time><b>${esc(l.name)}</b>${esc(l["highlights_" + lang] || l.highlights_en)}</li>`).join("");
}

function drawCard(cv, W, H) {
  const g = games[sel], x = cv.getContext("2d"), F = (w, s, st = "normal") => { x.font = `${w} ${s}px Archivo, sans-serif`; try { x.fontStretch = st; } catch { /* older browsers */ } };
  cv.width = W; cv.height = H; const P = 84, story = H > 1600, top = story ? 300 : 96;
  x.fillStyle = "#111315"; x.fillRect(0, 0, W, H);
  x.fillStyle = "#eef0f1"; x.textBaseline = "alphabetic";
  F(700, 46); x.fillText("Alperen Şengün", P, top + 40);
  x.fillStyle = "#98a1a7"; F(400, 36); x.fillText(day(g.date, true) + ", 2026–27", P, top + 92);
  x.fillStyle = "#eef0f1"; const v = g.dnp ? "—" : String(g.pts ?? "—");
  let fs = 640; F(800, fs, "expanded"); while (x.measureText(v).width > W - P * 2 && fs > 200) { fs -= 10; F(800, fs, "expanded"); }
  const by = top + 150 + fs * 0.74; x.fillText(v, P - fs * 0.05, by);
  F(600, 48); x.fillText(t.pts.toLocaleLowerCase(loc()), P, by + 78);
  if (!g.dnp) [["reb", g.reb], ["ast", g.ast]].forEach(([k, n], i) => { const px = P + 330 + i * 300; F(800, 96); x.fillText(num(n), px, by + 118); F(400, 34); x.fillStyle = "#98a1a7"; x.fillText(t[k].toLocaleLowerCase(loc()), px, by + 166); x.fillStyle = "#eef0f1"; });
  const y = H - (story ? 470 : 250); F(700, 44); x.fillText(oppText(g), P, y); x.fillStyle = "#98a1a7"; F(400, 38); x.fillText(result(g), P, y + 54);
  if (tens(g) >= 2) { x.fillStyle = "#f2365f"; F(700, 38); x.textAlign = "right"; x.fillText(tens(g) >= 3 ? t.td : t.dd, W - P, y + 54); x.textAlign = "left"; }
  const sy = H - (story ? 300 : 84), sh = 84, bw = (W - P * 2) / games.length, mx = Math.max(...played().map((q) => q.pts));
  games.forEach((q, i) => { const h = q.dnp ? 3 : (q.pts / mx) * sh; x.fillStyle = i === sel ? "#f2365f" : "#545c62"; x.fillRect(P + i * bw + 2, sy - h, bw - 4, h); });
  cv.setAttribute("aria-label", `${t.cardAlt}: ${oppText(g)}, ${v} ${t.pts}`);
}
async function save(W, H) {
  const c = document.createElement("canvas"); drawCard(c, W, H);
  const blob = await new Promise((r) => c.toBlob(r, "image/png")), name = `sengun-${games[sel].date}${H > 1600 ? "-story" : ""}.png`, file = new File([blob], name, { type: "image/png" });
  if (matchMedia("(pointer:coarse)").matches && navigator.canShare?.({ files: [file] })) { try { await navigator.share({ files: [file] }); return; } catch (e) { if (e.name === "AbortError") return; } }
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5e3);
}

function render() {
  t = T[lang]; document.documentElement.lang = lang; document.title = t.title;
  document.querySelectorAll("[data-t]").forEach((e) => { e.textContent = t[e.dataset.t]; });
  document.querySelectorAll("#lang button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.l === lang));
  if (!S) return;
  const setM = (k) => { metric = k; seg($("#metric"), ["pts", "reb", "ast"].map((m) => [m, t[m]]), metric, setM); drawStrip(); drawGame(); };
  setM(metric); nextKey = ""; drawNext(); drawSeason(); drawMiles(); drawCompare(); drawCareer(); drawRecords(); drawLegends(); drawPhotos();
  $("#foot").textContent = t.foot(stat.last_successful_update ? new Date(stat.last_successful_update).toLocaleString(loc(), { day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" }) : "—");
}
$("#lang").onclick = (e) => { const b = e.target.closest("button"); if (b) { lang = b.dataset.l; store.set("as_lang", lang); render(); } };
$("#moreRecs").onclick = () => { allRecs = true; drawRecords(); };
$("#dl45").onclick = () => save(1080, 1350);
$("#dl916").onclick = () => save(1080, 1920);
render();

const load = (u, d) => fetch(u, { cache: "no-cache" }).then((r) => (r.ok ? r.json() : Promise.reject(new Error(u)))).catch((e) => { if (d === undefined) throw e; return d; });
Promise.all([load("data/stats.json"), load("data/schedule.json", { games: [] }), load("data/records_tr.json", {}), load("data/update_status.json", {}), load("data/photos.json", { photos: [] }), load("data/lineage.json", { legends: [] })])
  .then(([s, c, r, u, p, l]) => {
    S = s; sched = c.games || []; recTr = r; stat = u; photos = p.photos || []; legends = l.legends || [];
    games = [...s.recent_games].sort((a, b) => a.date.localeCompare(b.date));
    sel = games.length - 1; while (sel > 0 && games[sel].dnp) sel--;
    render(); bindStrip(); setInterval(drawNext, 15e3);
    document.fonts?.ready.then(() => drawCard($("#card"), 1080, 1350));
  })
  .catch((e) => { console.error(e); $("#line").textContent = t.err; });
