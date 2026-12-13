// Progressive enhancement only: the page is complete without this file.
(() => {
  // Console tabs (WAI-ARIA tabs pattern, manual activation on click, arrows move + activate).
  const tabs = [...document.querySelectorAll('.console [role="tab"]')];
  const select = (tab, focus) => {
    tabs.forEach(t => {
      const on = t === tab;
      t.setAttribute('aria-selected', on);
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).classList.toggle('is-active', on);
    });
    if (focus) tab.focus();
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => select(t));
    t.addEventListener('keydown', e => {
      const n = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (n === undefined) return;
      e.preventDefault();
      select(tabs[(n + tabs.length) % tabs.length], true);
    });
  });

  // Copy email: only shown when the Clipboard API exists.
  const status = document.querySelector('.copy-status');
  document.querySelectorAll('[data-copy]').forEach(b => {
    if (!navigator.clipboard) return;
    b.hidden = false;
    b.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(b.dataset.copy);
        status.textContent = `Copied ${b.dataset.copy}`;
      } catch {
        status.textContent = `Copy failed. The address is ${b.dataset.copy}`;
      }
      setTimeout(() => { status.textContent = ''; }, 4000);
    });
  });

  // Active section in the header nav.
  const links = new Map([...document.querySelectorAll('.nav [data-nav]')].map(a => [a.dataset.nav, a]));
  const sections = [...links.keys()].map(id => document.getElementById(id)).filter(Boolean);
  if (sections.length && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        links.forEach(a => a.removeAttribute('aria-current'));
        links.get(e.target.id).setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    sections.forEach(s => io.observe(s));
  }

  // Close the mobile menu after picking a link.
  document.querySelectorAll('.menu-panel a').forEach(a =>
    a.addEventListener('click', () => a.closest('details').removeAttribute('open')));

  // Print the full timeline.
  addEventListener('beforeprint', () => document.querySelectorAll('details.earlier').forEach(d => { d.open = true; }));
})();
