{
  const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const waUrl = (msg) => `https://wa.me/${CFG.wa}?text=${encodeURIComponent(msg)}`;

  // Abierto ahora / cerrado, con el horario del JSON en hora de España
  const H = CFG.horario, DIAS = ["domingo","lunes","martes","miercoles","jueves","viernes","sabado"];
  const ahora = new Date(new Date().toLocaleString("en-US", { timeZone: "Europe/Madrid" }));
  const min = (t) => { const [h, m] = t.split(":").map(Number); return h * 60 + m; };
  const tramos = (d) => (H[d] || "").split(",").filter(Boolean).map((t) => t.split("-").map(min));
  const m = ahora.getHours() * 60 + ahora.getMinutes();
  const hoy = DIAS[ahora.getDay()], ayer = DIAS[(ahora.getDay() + 6) % 7];
  let abierto = null;
  for (const [a, b] of tramos(hoy)) { const fin = b <= a ? b + 1440 : b; if (m >= a && m < fin) abierto = fin; }
  for (const [a, b] of tramos(ayer)) { if (b <= a && m < b) abierto = b; }
  const fmt = (x) => `${String(Math.floor(x / 60) % 24).padStart(2, "0")}:${String(x % 60).padStart(2, "0")}`;
  const est = $("#estado");
  if (est) {
    if (abierto !== null) { est.classList.add("on"); est.lastElementChild.textContent = `Abierto ahora · cierra a las ${fmt(abierto)}`; }
    else { const sig = tramos(hoy).find(([a]) => a > m); est.lastElementChild.textContent = sig ? `Cerrado · abrimos a las ${fmt(sig[0])}` : "Cerrado ahora"; }
  }
  const fila = $(`tr[data-dia="${(ahora.getDay() + 6) % 7}"]`); if (fila) fila.classList.add("hoy");

  // Citas: elegir un hueco cambia el botón principal y el mensaje de WhatsApp
  const cta = $("#ctaHero"), href0 = cta && cta.href;
  $$(".slot").forEach((s) => s.addEventListener("click", () => {
    const ya = s.getAttribute("aria-pressed") === "true";
    $$(".slot").forEach((x) => x.setAttribute("aria-pressed", "false"));
    if (!cta) return;
    if (ya) { cta.textContent = cta.dataset.base; cta.href = href0; return; }
    s.setAttribute("aria-pressed", "true");
    cta.href = waUrl(s.dataset.msg);
    cta.textContent = `Pedir cita: ${s.querySelector("span").textContent}`;
    cta.classList.remove("listo"); void cta.offsetWidth; cta.classList.add("listo");
  }));

  // Buscador: se escribe solo al principio y luego filtra de verdad lo que escribas
  const bu = $("#busca");
  if (bu) {
    const lis = $$("#resultados li[data-q]"), nada = $("#resultados .nada"), enlace = nada.querySelector("a");
    const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9 ]/g, " ");
    const filtra = () => {
      const q = norm(bu.value).split(" ").filter(Boolean);
      let n = 0;
      lis.forEach((li) => { const ok = q.every((w) => norm(li.dataset.q).includes(w)); li.hidden = !ok || n >= 4; if (ok) n++; });
      nada.hidden = n > 0;
      enlace.href = waUrl(`${decodeURIComponent(enlace.dataset.base.split("text=")[1] || "")} ${bu.value}`.trim());
    };
    bu.addEventListener("input", filtra);
    const demo = bu.dataset.demo; let tocado = false;
    bu.addEventListener("focus", () => { tocado = true; });
    if (demo && !quieto) { let k = 0; const w = () => { if (tocado) return; bu.value = demo.slice(0, ++k); filtra(); if (k < demo.length) setTimeout(w, 85); }; setTimeout(w, 700); }
    else if (demo) { bu.value = demo; filtra(); }
  }

  // Novedades: carrusel que avanza solo, se para al pasar el ratón o con el teclado
  const nov = $(".novedades");
  if (nov) {
    const sl = $$(".sl", nov), dots = $$(".pdots button", nov), barra = $(".barra", nov);
    let i = 0, t = null; const DUR = 3500; barra.style.setProperty("--dur", DUR + "ms");
    const ver = (k) => {
      i = (k + sl.length) % sl.length;
      sl.forEach((s, j) => { s.classList.toggle("on", j === i); s.setAttribute("aria-hidden", j !== i); });
      dots.forEach((d, j) => d.setAttribute("aria-current", j === i));
      barra.classList.remove("va"); void barra.offsetWidth; if (t) barra.classList.add("va");
    };
    const play = () => { if (quieto || t) return; t = setInterval(() => ver(i + 1), DUR); ver(i); };
    const stop = () => { clearInterval(t); t = null; barra.classList.remove("va"); };
    dots.forEach((d, j) => d.addEventListener("click", () => { stop(); ver(j); }));
    nov.addEventListener("mouseenter", stop); nov.addEventListener("mouseleave", play);
    nov.addEventListener("focusin", stop);
    play();
  }

  // Antes / después
  $$(".ad").forEach((ad) => { const r = $("input", ad); const f = () => ad.style.setProperty("--x", r.value + "%"); r.addEventListener("input", f); f(); });

  // Lista por pestañas (con teclado)
  const tabs = $$("[role=tab]");
  const sel = (t) => { tabs.forEach((x) => { const on = x === t; x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1; document.getElementById(x.getAttribute("aria-controls")).hidden = !on; }); t.focus(); };
  tabs.forEach((t, i) => { t.addEventListener("click", () => sel(t)); t.addEventListener("keydown", (ev) => { if (ev.key === "ArrowRight") sel(tabs[(i + 1) % tabs.length]); if (ev.key === "ArrowLeft") sel(tabs[(i - 1 + tabs.length) % tabs.length]); }); });

  // Galería
  const g = $("#gal");
  if (g) { const paso = () => g.clientWidth * 0.8; $("#gNext").onclick = () => g.scrollBy({ left: paso(), behavior: "smooth" }); $("#gPrev").onclick = () => g.scrollBy({ left: -paso(), behavior: "smooth" }); }

  // Aparición al hacer scroll + contador de opiniones
  const io = new IntersectionObserver((es) => es.forEach((x) => { if (!x.isIntersecting) return; x.target.classList.add("vis"); io.unobserve(x.target); }), { threshold: 0.12 });
  $$(".rev").forEach((x) => io.observe(x));
  $$("[data-contar]").forEach((el) => {
    if (quieto) return; const fin = +el.dataset.contar; el.textContent = "0";
    const co = new IntersectionObserver(([x]) => { if (!x.isIntersecting) return; co.disconnect(); const t0 = performance.now();
      const f = (t) => { const p = Math.min(1, (t - t0) / 1200); el.textContent = Math.round(fin * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); });
    co.observe(el);
  });
}
