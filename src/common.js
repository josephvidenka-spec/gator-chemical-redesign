/* Shared on every page. SDSDATA ([{name,file,desc}]) is injected by build.py. */
const FILES = "https://www.gatorchemical.com/_files/ugd/";
const norm = s => s.toLowerCase().replace(/&/g, "and").replace(/[^a-z0-9]/g, "").replace(/allpurpose/g, "ap");
const SDSMAP = {};
SDSDATA.forEach(d => { SDSMAP[norm(d.name)] = FILES + d.file; });
function sdsFor(name) {
  const k = norm(name);
  if (SDSMAP[k]) return SDSMAP[k];
  const hit = Object.keys(SDSMAP).find(x => x.length >= 5 && (k.startsWith(x) || x.startsWith(k)));
  return hit ? SDSMAP[hit] : null;
}
/* Technical Data Sheets: TDSMAP (product key -> PDF) is injected by build.py */
const tdsKey = s => norm(s);
function tdsFor(name) { return (typeof TDSMAP !== "undefined" && TDSMAP[tdsKey(name)]) || null; }
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

/* SDS buttons on product cards: <a data-sds="Product Name"> */
document.querySelectorAll("[data-sds]").forEach(a => {
  const u = sdsFor(a.dataset.sds);
  if (u) { a.href = u; a.target = "_blank"; a.rel = "noopener"; } else a.remove();
});

/* mobile menu */
const burger = document.getElementById("burger"), mnav = document.getElementById("mnav");
function setMenu(open) { burger.setAttribute("aria-expanded", open); mnav.hidden = !open; document.body.style.overflow = open ? "hidden" : ""; }
burger.addEventListener("click", () => setMenu(mnav.hidden));
mnav.querySelectorAll("a").forEach(a => a.addEventListener("click", () => setMenu(false)));
addEventListener("keydown", e => { if (e.key === "Escape") { setMenu(false); document.activeElement && document.activeElement.blur(); } });

/* desktop dropdowns: open on hover (mouse), first tap (touch screens) or keyboard focus */
const dds = [...document.querySelectorAll(".menu-main .dd")];
const closeAll = except => dds.forEach(d => { if (d !== except) d.classList.remove("open"); });
dds.forEach(d => {
  let t;
  d.addEventListener("pointerenter", e => { if (e.pointerType === "mouse") { clearTimeout(t); closeAll(d); d.classList.add("open"); } });
  d.addEventListener("pointerleave", e => { if (e.pointerType === "mouse") t = setTimeout(() => d.classList.remove("open"), 180); });
  const top = d.querySelector(":scope > a");
  top.setAttribute("aria-haspopup", "true");
  top.addEventListener("click", e => {
    const touch = matchMedia("(hover: none)").matches || (e.pointerType && e.pointerType !== "mouse");
    if (touch && !d.classList.contains("open")) { e.preventDefault(); closeAll(d); d.classList.add("open"); }
  });
});
document.addEventListener("click", e => { if (!e.target.closest(".menu-main .dd")) closeAll(); });
/* close desktop dropdown after choosing an item */
document.querySelectorAll(".drop a").forEach(a => a.addEventListener("click", () => {
  a.blur(); const d = a.closest(".dd"); d.classList.remove("open"); d.classList.add("shut"); setTimeout(() => d.classList.remove("shut"), 400);
}));
document.querySelectorAll(".dd").forEach(d => d.addEventListener("mouseleave", () => d.classList.remove("shut")));

/* SDS search page */
const sdsl = document.getElementById("sdsl");
if (sdsl) {
  const q = document.getElementById("sdsq"), c = document.getElementById("sdsc");
  const all = [...SDSDATA].sort((a, b) => a.name.localeCompare(b.name));
  const render = () => {
    const k = norm(q.value);
    const list = all.filter(d => !k || norm(d.name + " " + d.desc).includes(k));
    sdsl.innerHTML = list.map(d => `<li><a href="${FILES}${d.file}" target="_blank" rel="noopener">${d.img ? `<img class="lthumb" src="${d.img}" alt="" width="45" height="60" loading="lazy">` : `<span class="lthumb none"></span>`}<span><b>${esc(d.name)}</b>${d.desc ? `<small>${esc(d.desc)}</small>` : ""}</span><em>PDF ↗</em></a></li>`).join("")
      || `<li class="none">No match. Call <a href="tel:+18002249199">1-800-224-9199</a> and we'll send it.</li>`;
    c.textContent = `${list.length} of ${all.length} sheets`;
  };
  q.addEventListener("input", render);
  const pre = new URLSearchParams(location.search).get("q"); if (pre) q.value = pre;
  render();
}

/* product list filters: <input data-filter="#listId"> filters its <li data-text> */
document.querySelectorAll("[data-filter]").forEach(inp => {
  const list = document.querySelector(inp.dataset.filter), count = document.querySelector(inp.dataset.count || "#none");
  const items = [...list.children];
  const run = () => {
    const k = norm(inp.value); let n = 0;
    items.forEach(li => { const show = !k || norm(li.dataset.text || li.textContent).includes(k); li.hidden = !show; n += show; });
    if (count) count.textContent = `${n} of ${items.length} products`;
  };
  inp.addEventListener("input", run); run();
});

/* forms: if the form has a data-endpoint (a form service), submissions are posted there and the visitor
   sees a thank-you message. Otherwise, or if sending fails, the form opens a pre-filled email instead. */
function mailFallback(f) {
  const lines = [...f.elements].filter(el => el.name && el.dataset.label && el.value.trim()).map(el => `${el.dataset.label}: ${el.value.trim()}`);
  const subject = f.dataset.subject + (f.elements.company && f.elements.company.value ? ` – ${f.elements.company.value}` : "");
  location.href = `mailto:${f.dataset.mailto}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join("\n"))}`;
  f.querySelector(".sent.mail").hidden = false;
}
document.querySelectorAll("form[data-mailto]").forEach(f => f.addEventListener("submit", async e => {
  e.preventDefault();
  if (!f.reportValidity()) return;
  if (f.elements["bot-field"] && f.elements["bot-field"].value) return;          // spam trap filled in
  const endpoint = f.dataset.endpoint;
  if (!endpoint || !/^https?:/.test(location.protocol)) return mailFallback(f);
  const btn = f.querySelector("button[type=submit]");
  btn.disabled = true; const label = btn.textContent; btn.textContent = "Sending…";
  try {
    const r = await fetch(endpoint, { method: "POST", headers: { "Accept": "application/json" }, body: new FormData(f) });
    if (!r.ok) throw new Error(r.status);
    f.querySelectorAll(".fld,.fsub").forEach(el => el.hidden = true);
    f.querySelector(".sent.ok").hidden = false;
    f.querySelector(".sent.ok").scrollIntoView({ block: "center", behavior: "smooth" });
  } catch (err) {
    btn.disabled = false; btn.textContent = label;
    mailFallback(f);
  }
}));

/* soft "haptic" tick when the pointer moves onto an item. Browsers only allow sound after the visitor
   has clicked or tapped the page once. A vibration pulse is used on phones that support it.
   The footer button turns the sound on or off and the choice is remembered. */
(() => {
  const ITEMS = ".plist li,.card,a.doc,.sds-list a,.fcard";
  let on = true; try { on = localStorage.getItem("gc-sound") !== "off"; } catch (e) {}
  let ctx = null, last = 0;
  const unlock = () => { if (!ctx) { try { ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) {} } if (ctx && ctx.state === "suspended") ctx.resume(); };
  ["pointerdown", "keydown", "touchstart"].forEach(t => addEventListener(t, unlock, { once: true, passive: true }));
  function tick() {
    const now = performance.now(); if (!on || now - last < 70) return; last = now;
    if (navigator.vibrate && matchMedia("(pointer:coarse)").matches) { try { navigator.vibrate(8); } catch (e) {} }
    if (!ctx || ctx.state !== "running") return;
    // trackpad-style click: a soft low "thock" (quick falling sine) plus a tiny filtered-noise tap on top
    const t = ctx.currentTime, out = ctx.createGain();
    out.gain.value = 0.55; out.connect(ctx.destination);
    const body = ctx.createOscillator(), bg = ctx.createGain();
    body.type = "sine"; body.frequency.setValueAtTime(190, t); body.frequency.exponentialRampToValueAtTime(70, t + .028);
    bg.gain.setValueAtTime(0.0001, t); bg.gain.exponentialRampToValueAtTime(0.5, t + .002); bg.gain.exponentialRampToValueAtTime(0.0001, t + .03);
    body.connect(bg).connect(out); body.start(t); body.stop(t + .04);
    if (!tick.noise) { const n = ctx.createBuffer(1, ctx.sampleRate * .02, ctx.sampleRate), d = n.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 4); tick.noise = n; }
    const tap = ctx.createBufferSource(), bp = ctx.createBiquadFilter(), tg = ctx.createGain();
    tap.buffer = tick.noise; bp.type = "bandpass"; bp.frequency.value = 2400; bp.Q.value = 1.2; tg.gain.value = 0.22;
    tap.connect(bp).connect(tg).connect(out); tap.start(t);
  }
  document.addEventListener("pointerover", e => {
    const it = e.target.closest && e.target.closest(ITEMS);
    if (it && !(e.relatedTarget && it.contains(e.relatedTarget))) tick();
  });
  const btn = document.querySelector(".sndbtn");
  const label = () => { if (btn) btn.textContent = on ? "🔊 Sound on" : "🔇 Sound off"; };
  if (btn) { label(); btn.addEventListener("click", () => { on = !on; try { localStorage.setItem("gc-sound", on ? "on" : "off"); } catch (e) {} unlock(); label(); if (on) { last = 0; tick(); } }); }
})();
