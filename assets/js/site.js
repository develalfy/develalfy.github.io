// Progressive enhancement only: the page is complete without this file.
(() => {
  // Console tabs (WAI-ARIA tabs pattern, manual activation on click, arrows move + activate).
  // Roles are set here so the no-JS page has no orphan tabpanel.
  const tabs = [...document.querySelectorAll('.console-tabs button')];
  const tablist = document.querySelector('.console-tabs');
  tablist?.setAttribute('role', 'tablist');
  tablist?.setAttribute('aria-label', 'Demonstrations');
  tabs.forEach(t => {
    t.setAttribute('role', 'tab');
    const panel = document.getElementById(t.getAttribute('aria-controls'));
    panel.setAttribute('role', 'tabpanel');
    panel.setAttribute('aria-labelledby', t.id);
    panel.tabIndex = 0;
  });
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
  let clearTimer;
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
      clearTimeout(clearTimer);
      clearTimer = setTimeout(() => { status.textContent = ''; }, 4000);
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
  document.addEventListener('keydown', e => {
    const m = document.querySelector('.menu[open]');
    if (e.key === 'Escape' && m) { m.open = false; m.querySelector('summary').focus(); }
  });

  // Tap outside the open mobile menu closes it.
  document.addEventListener('click', e => {
    const m = document.querySelector('.menu[open]');
    if (m && !m.contains(e.target)) m.open = false;
  });

  // Falcon light pulse: once after load so it never competes with first paint; CSS replays it on hover.
  const art = document.querySelector('.hero-art');
  if (art) addEventListener('load', () => setTimeout(() => art.classList.add('is-pulsing'), 250));

  // Idempotency demo (synthetic): a callback's business effect is applied once; a repeat of its id changes nothing.
  const demo = document.querySelector('.idem');
  if (demo) {
    const $ = s => demo.querySelector(s);
    const log = $('.idem-log'), replayBtn = $('[data-idem="replay"]');
    const layers = [...demo.querySelectorAll('.layers li')];
    let applied, stats, last, seq;
    const render = () => {
      for (const k in stats) $(`[data-stat="${k}"]`).textContent = stats[k];
      replayBtn.disabled = !last;
    };
    const flow = stopAt => {
      demo.classList.remove('is-flowing'); void demo.offsetWidth; demo.classList.add('is-flowing');
      layers.forEach((l, i) => { l.classList.toggle('is-hit', i <= stopAt); l.classList.toggle('is-stop', i === stopAt); });
    };
    const write = (cls, text) => {
      const li = document.createElement('li'); li.className = cls; li.textContent = text;
      log.prepend(li); while (log.children.length > 4) log.lastChild.remove();
    };
    const reset = () => {
      applied = new Map(); stats = { received: 0, applied: 0, ignored: 0, state: 'pending' }; last = null; seq = 0;
      log.replaceChildren(); $('.idem-burst').replaceChildren(); layers.forEach(l => l.classList.remove('is-hit', 'is-stop')); render();
    };
    // The whole idea in one function. ponytail: a Map stands in for a unique key claimed inside the transaction;
    // in a real system the claim and the change commit together, so a second claim fails and changes nothing.
    const receive = id => {
      stats.received++;
      if (applied.has(id)) { stats.ignored++; flow(1); write('dup', `${id} repeat → already applied, no second effect (${applied.get(id)})`); }
      else {
        const result = `period ${++stats.applied} renewed`;
        applied.set(id, result); stats.state = 'active'; flow(2); write('new', `${id} received → applied, ${result}`);
      }
      render();
    };
    demo.addEventListener('click', e => {
      const a = e.target.closest('[data-idem]')?.dataset.idem;
      if (a === 'send') receive(last = `evt_${(0x7f3a + ++seq * 0x1d).toString(16)}`);
      if (a === 'replay' && last) receive(last);
      if (a === 'reset') reset();
      if (a === 'burst') {  // educational: the dedupe check is the same whichever delivery wins the race
        reset();
        const id = last = `evt_${(0x9b10 + ++seq * 0x1d).toString(16)}`;
        const burst = $('.idem-burst');
        burst.replaceChildren(...Array.from({ length: 10 }, (_, i) => {
          receive(id);
          const li = document.createElement('li'); li.style.setProperty('--i', i); if (!i) li.className = 'won'; return li;
        }));
        log.replaceChildren(); write('burst', `fresh run: 10 concurrent deliveries of ${id} → 1 applied, 9 ignored`);
      }
    });
    reset();
  }

  // Scroll progress (gold hairline under the header).
  const bar = document.querySelector('.progress');
  if (bar) {
    let ticking = false;
    const update = () => {
      const max = document.documentElement.scrollHeight - innerHeight;
      bar.style.transform = `scaleX(${max > 0 ? scrollY / max : 0})`; ticking = false;
    };
    addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  }

  // Print the full timeline.
  addEventListener('beforeprint', () => document.querySelectorAll('details.earlier').forEach(d => { d.open = true; }));
})();
