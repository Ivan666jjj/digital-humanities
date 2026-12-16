(() => {
  try {
    var t = localStorage.getItem('dh-theme');
    if (!t) t = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    if (t === 'dark') document.documentElement.dataset.theme = 'dark';
  } catch (e) {}
})();
