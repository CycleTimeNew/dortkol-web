// dortkol.app: the hub page. Store links live on each app's own site.
const $ = (id) => document.getElementById(id);

$("year").textContent = new Date().getFullYear();

// Language menu: remember the choice (the root page and the server honour it), then open that page
const langSelect = $("langSelect");
if (langSelect) {
  langSelect.addEventListener("change", () => {
    const opt = langSelect.selectedOptions[0];
    const lang = opt.dataset.lang;
    try { localStorage.setItem("lang", lang); } catch (e) {}
    document.cookie = `lang=${lang}; path=/; max-age=31536000; samesite=lax`;
    location.href = opt.value + location.hash;
  });
}
// Links under the menu: remember the choice, or "/" would send the visitor back to their country's language.
document.querySelectorAll(".lang-links a").forEach((link) => {
  link.addEventListener("click", () => {
    const lang = link.dataset.lang;
    try { localStorage.setItem("lang", lang); } catch (e) {}
    document.cookie = `lang=${lang}; path=/; max-age=31536000; samesite=lax`;
  });
});

// ---------- Scroll story ----------
(() => {
  const root = document.documentElement;
  const motion = root.classList.contains("motion");
  const bar = document.getElementById("scrollBar");
  const hero = document.getElementById("hero");
  const stage = document.querySelector(".story-stage");
  const chapters = [...document.querySelectorAll(".chapter")];
  const dots = [...document.querySelectorAll(".story-dots i")];
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const smooth = (t) => t * t * (3 - 2 * t);
  let active = -1;

  // One rAF per scroll frame. Only transform/opacity change, through CSS variables.
  const frame = () => {
    ticking = false;
    const y = window.scrollY, vh = window.innerHeight, max = root.scrollHeight - vh;
    if (bar) bar.style.transform = `scaleX(${max > 0 ? clamp(y / max, 0, 1) : 0})`;
    if (motion && hero && y < hero.offsetHeight) hero.style.setProperty("--hp", clamp(y / hero.offsetHeight, 0, 1).toFixed(3));
    if (!stage || !chapters.length) return;

    // Where is the middle of the screen, measured in chapters? 0 = first, 1.5 = halfway between 2nd and 3rd.
    const mid = vh / 2, centers = chapters.map((c) => { const r = c.getBoundingClientRect(); return r.top + r.height / 2; });
    let pos = 0;
    if (mid >= centers[centers.length - 1]) pos = centers.length - 1;
    else if (mid > centers[0]) {
      const k = centers.findIndex((c) => c > mid) - 1;
      pos = k + (mid - centers[k]) / (centers[k + 1] - centers[k]);
    }
    const k = Math.floor(pos), f = pos - k;
    // Dwell on each screen, then slide to the next one in the middle of the gap
    const eased = motion ? k + smooth(clamp((f - 0.3) / 0.4, 0, 1)) : Math.round(pos);
    stage.style.setProperty("--pos", eased.toFixed(4));
    stage.style.setProperty("--turn", motion ? Math.sin(clamp((f - 0.3) / 0.4, 0, 1) * Math.PI).toFixed(3) : 0);
    chapters.forEach((c, i) => {
      const d = i - pos;
      c.style.setProperty("--near", clamp(1 - Math.abs(d) * 1.7, 0, 1).toFixed(3));
      c.style.setProperty("--side", d < 0 ? -1 : 1);
    });
    const now = Math.round(pos);
    if (now !== active) {
      active = now;
      dots.forEach((d, i) => d.classList.toggle("is-on", i === now));
      chapters.forEach((c, i) => c.classList.toggle("is-active", i === now));
    }
  };
  let ticking = false;
  const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  window.addEventListener("load", onScroll);
  frame();

  // Reveal headings and cards once as they enter
  const reveal = [...document.querySelectorAll("[data-reveal]")];
  if (motion && "IntersectionObserver" in window) {
    document.querySelectorAll(".card-grid").forEach((g) =>
      [...g.children].forEach((c, i) => { c.style.transitionDelay = `${(i % 4) * 90}ms`; }));
    const ro = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("is-in"); ro.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    reveal.forEach((el) => ro.observe(el));
  } else {
    reveal.forEach((el) => el.classList.add("is-in"));
  }
})();
