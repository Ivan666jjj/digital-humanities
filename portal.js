(() => {
  'use strict';
  document.documentElement.classList.add('js');

  const nav = document.getElementById('nav');
  const onScroll = () => nav.classList.toggle('scrolled', window.scrollY > 12);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  const items = Array.from(document.querySelectorAll('[data-reveal]'));
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-in');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach((el) => io.observe(el));
  } else {
    items.forEach((el) => el.classList.add('is-in'));
  }

  // ---- theme (dark / light) ----
  const root = document.documentElement;
  const metaTheme = document.querySelector('meta[name="theme-color"]');
  const mq = window.matchMedia('(prefers-color-scheme: dark)');
  const storedTheme = () => {
    try { return localStorage.getItem('dh-theme'); } catch (e) { return null; }
  };
  const syncTheme = () => {
    const dark = root.dataset.theme === 'dark';
    document.querySelectorAll('.theme-toggle').forEach((b) => b.setAttribute('aria-pressed', String(dark)));
    if (metaTheme) metaTheme.setAttribute('content', dark ? '#131118' : '#F6F2E9');
  };
  const setTheme = (t, save) => {
    if (t === 'dark') root.dataset.theme = 'dark';
    else delete root.dataset.theme;
    try { if (save) localStorage.setItem('dh-theme', t); } catch (e) {}
    syncTheme();
  };
  document.querySelectorAll('.theme-toggle').forEach((b) => {
    b.addEventListener('click', () => setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark', true));
  });
  if (mq.addEventListener) {
    mq.addEventListener('change', (e) => { if (!storedTheme()) setTheme(e.matches ? 'dark' : 'light', false); });
  }
  syncTheme();

  // ---- stats computed from DOM (no hand-maintained counts) ----
  const pad = (n) => String(n).padStart(2, '0');
  const setStat = (k, v) => document.querySelectorAll('[data-stat="' + k + '"]').forEach((el) => { el.textContent = v; });
  // 首页「汉简卷」为 .feature（01），其余项目为 .card（02–12）
  const entryCount = document.querySelectorAll('.card, .feature').length;
  const dirCount = document.querySelectorAll('.group').length;
  setStat('projects', pad(entryCount));
  setStat('entries', String(entryCount));
  setStat('directions', pad(dirCount));
  const lm = new Date(document.lastModified);
  if (!isNaN(lm.getTime())) setStat('updated', lm.getFullYear() + '-' + pad(lm.getMonth() + 1));

  document.querySelectorAll('a[href^="#"]').forEach((a) => {
    a.addEventListener('click', (e) => {
      const id = a.getAttribute('href');
      if (id.length < 2) return;
      const target = document.querySelector(id);
      if (!target) return;
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      history.replaceState(null, '', id);
    });
  });
})();
