// ============================================================
// StudyPath — theory pages: language tabs, copy button, contents highlight
// ============================================================
(function () {
  const store = {
    get(key, fallback) { try { const v = localStorage.getItem(key); return v === null ? fallback : v; } catch (e) { return fallback; } },
    set(key, value) { try { localStorage.setItem(key, value); } catch (e) { /* ignore */ } },
  };

  // ---------- language tabs: one choice for the whole page, shared with the coding workspace ----------
  const blocks = [...document.querySelectorAll('.codeblock')];
  const known = new Set([...document.querySelectorAll('.lang-tab')].map(t => t.dataset.lang));

  function showLanguage(lang) {
    blocks.forEach(block => {
      block.querySelectorAll('.lang-tab').forEach(t => t.classList.toggle('active', t.dataset.lang === lang));
      block.querySelectorAll('.code-pane').forEach(p => { p.hidden = p.dataset.lang !== lang; });
    });
  }
  let lang = store.get('sp:lang', 'Python');
  if (!known.has(lang)) lang = 'Python';
  if (blocks.length) showLanguage(lang);

  document.addEventListener('click', e => {
    const tab = e.target.closest('.lang-tab');
    if (tab) {
      lang = tab.dataset.lang;
      store.set('sp:lang', lang);
      showLanguage(lang);
      return;
    }
    const copy = e.target.closest('.copy-btn');
    if (copy) {
      const pane = copy.closest('.codeblock').querySelector('.code-pane:not([hidden])');
      if (pane) copyText(pane.textContent, copy);
    }
  });

  function copyText(text, button) {
    const done = ok => {
      button.textContent = ok ? 'Copied' : 'Press Ctrl+C';
      setTimeout(() => { button.textContent = 'Copy'; }, 1500);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(() => done(true), () => done(false));
      return;
    }
    const ta = document.createElement('textarea');       // fallback for plain http
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { /* ignore */ }
    ta.remove();
    done(ok);
  }

  // ---------- highlight the section being read in "On this page" ----------
  const links = [...document.querySelectorAll('.toc a[data-target]')];
  if (links.length && 'IntersectionObserver' in window) {
    const byId = new Map(links.map(a => [a.dataset.target, a]));
    const visible = new Set();
    const obs = new IntersectionObserver(entries => {
      entries.forEach(en => { if (en.isIntersecting) visible.add(en.target.id); else visible.delete(en.target.id); });
      const heads = [...byId.keys()].map(id => document.getElementById(id));
      const current = heads.find(h => visible.has(h.id)) ||
                      [...heads].reverse().find(h => h.getBoundingClientRect().top < 0) || heads[0];
      links.forEach(a => a.classList.toggle('active', a === byId.get(current.id)));
    }, { rootMargin: '0px 0px -65% 0px' });
    byId.forEach((_, id) => { const h = document.getElementById(id); if (h) obs.observe(h); });
  }
})();