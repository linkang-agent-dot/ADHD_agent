

const views = document.querySelectorAll(".view");
const TAB_LABELS = window.__TAB_LABELS__ || {};
function activateTab(t) {
  const tab = typeof t === "string" ? t : t.dataset.tab;
  views.forEach(x => x.classList.toggle("active", x.dataset.view === tab));
  document.querySelectorAll(".sb-tab").forEach(x => x.classList.toggle("active", x.dataset.tab === tab));
  document.querySelectorAll(".sb-group").forEach(x => x.classList.toggle("active", x.dataset.group === tab));
  const bcTab = document.getElementById("bcTab");
  if (bcTab) bcTab.textContent = TAB_LABELS[tab] || tab;
  localStorage.setItem(window.__STORAGE_KEY__ + "-tab", tab);
  updateSidebarCurrent();
}
document.querySelectorAll(".sb-tab").forEach(t => t.addEventListener("click", () => {
  activateTab(t.dataset.tab);
  window.scrollTo({top: 0, behavior: "smooth"});
}));
const saved = localStorage.getItem(window.__STORAGE_KEY__ + "-tab");
if (saved && TAB_LABELS[saved]) activateTab(saved);

function activeViewSections() {
  const av = document.querySelector(".view.active");
  return av ? Array.from(av.querySelectorAll("section[id]")) : [];
}
function scrollToEl(el) {
  const y = el.getBoundingClientRect().top + window.scrollY - 76;
  window.scrollTo({top: y, behavior: "smooth"});
}
function currentSectionIdx() {
  const secs = activeViewSections(); if (!secs.length) return -1;
  const probe = window.scrollY + 120;
  let idx = 0;
  for (let i=0; i<secs.length; i++) {
    const top = secs[i].getBoundingClientRect().top + window.scrollY - 76;
    if (top <= probe) idx = i;
  }
  return idx;
}
function updateSidebarCurrent() {
  const activeTab = document.querySelector(".sb-tab.active");
  if (!activeTab) return;
  const tab = activeTab.dataset.tab;
  const secs = activeViewSections();
  const idx = currentSectionIdx();
  const currentSec = secs[idx];
  document.querySelectorAll(`.sb-sections a[data-tab="${tab}"]`).forEach(a => {
    const href = a.getAttribute("href").slice(1);
    const on = currentSec && currentSec.id === href;
    a.classList.toggle("current", on);
    if (on) {
      const bcSec = document.getElementById("bcSection");
      if (bcSec) bcSec.textContent = a.dataset.sec || "";
    }
  });
  if (window.scrollY < 100) {
    const bcSec = document.getElementById("bcSection");
    if (bcSec) bcSec.textContent = "概览";
  }
}
const btnTop = document.getElementById("btnTop");
const btnPrev = document.getElementById("btnPrev");
const btnNext = document.getElementById("btnNext");
if (btnTop) btnTop.addEventListener("click", () => window.scrollTo({top:0,behavior:"smooth"}));
if (btnPrev) btnPrev.addEventListener("click", () => {
  const secs = activeViewSections(); if (!secs.length) return;
  scrollToEl(secs[Math.max(0, currentSectionIdx()-1)]);
});
if (btnNext) btnNext.addEventListener("click", () => {
  const secs = activeViewSections(); if (!secs.length) return;
  scrollToEl(secs[Math.min(secs.length-1, currentSectionIdx()+1)]);
});
let scrollTicking = false;
window.addEventListener("scroll", () => {
  if (scrollTicking) return;
  scrollTicking = true;
  requestAnimationFrame(() => { updateSidebarCurrent(); scrollTicking = false; });
}, {passive: true});
document.addEventListener("keydown", (e) => {
  if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const k = e.key.toLowerCase();
  const tabKeys = window.__TAB_KEY_MAP__ || {};
  if (k === "g" && btnTop) { e.preventDefault(); btnTop.click(); }
  else if (k === "j" && btnNext) { e.preventDefault(); btnNext.click(); }
  else if (k === "k" && btnPrev) { e.preventDefault(); btnPrev.click(); }
  else if (tabKeys[k]) { e.preventDefault(); activateTab(tabKeys[k]); window.scrollTo({top:0,behavior:"smooth"}); }
});
// theme toggle
const themeBtn = document.getElementById("themeToggle");
const themeLabel = document.getElementById("themeLabel");
if (themeBtn) {
  const themes = ["auto","light","dark"];
  const labels = {auto:"Auto",light:"Light",dark:"Dark"};
  let cur = localStorage.getItem(window.__STORAGE_KEY__ + "-theme") || "auto";
  const applyTheme = (t) => {
    if (t === "auto") document.documentElement.removeAttribute("data-theme");
    else document.documentElement.setAttribute("data-theme", t);
    if (themeLabel) themeLabel.textContent = labels[t];
  };
  applyTheme(cur);
  themeBtn.addEventListener("click", () => {
    cur = themes[(themes.indexOf(cur)+1)%3];
    applyTheme(cur);
    localStorage.setItem(window.__STORAGE_KEY__ + "-theme", cur);
  });
}
updateSidebarCurrent();

