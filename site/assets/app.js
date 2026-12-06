// 共用：資料載入、本機儲存（閱讀進度、已讀章節、書籤）、主題、頂部搜尋
const AP = (() => {
  const store = {
    get(key, fallback) {
      try { const v = localStorage.getItem('ap:' + key); return v === null ? fallback : JSON.parse(v); }
      catch { return fallback; }
    },
    set(key, value) {
      try { localStorage.setItem('ap:' + key, JSON.stringify(value)); } catch { /* 私密模式等情況 */ }
    },
  };

  const cache = {};
  async function json(path) {
    if (!cache[path]) cache[path] = fetch(path).then(r => { if (!r.ok) throw new Error(path + ' ' + r.status); return r.json(); });
    return cache[path];
  }
  const books = () => json('data/books.json');
  const glossary = () => json('data/glossary.json');

  function bookBy(list, key) { return list.find(b => b.slug === key || b.code === key); }

  // 已讀章節
  const readSet = slug => new Set(store.get('read:' + slug, []));
  function setRead(slug, n, on) {
    const s = readSet(slug); on ? s.add(n) : s.delete(n);
    store.set('read:' + slug, [...s].sort((a, b) => a - b));
  }
  function progress(b) {
    if (!b.chapters || !b.chapters.length) return 0;
    return readSet(b.slug).size / b.chapters.length;
  }

  // 頁碼 → 所在章節
  function locate(b, page) {
    let ch = null, sec = null;
    const all = [b.preface, ...(b.chapters || []), ...(b.appendix || [])].filter(Boolean);
    for (const c of all) if (c.p <= page) ch = c;
    if (ch) for (const s of ch.s || []) if (s.p <= page) sec = s;
    return { ch, sec };
  }
  function chapterLabel(c) { return c && c.n ? `第 ${c.n} 章 ${c.t}` : (c ? c.t : ''); }

  const readerUrl = (slug, p) => `read.html?b=${encodeURIComponent(slug)}${p ? '&p=' + p : ''}`;

  // 主題
  function applyTheme() {
    const t = store.get('theme', null) || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    document.documentElement.dataset.theme = t;
    document.querySelectorAll('[data-action=theme]').forEach(b => {
      b.textContent = t === 'dark' ? '☀' : '☾';
      b.title = t === 'dark' ? '切換到淺色' : '切換到深色';
      b.setAttribute('aria-label', b.title);
    });
  }
  function toggleTheme() {
    store.set('theme', document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
    applyTheme();
    document.dispatchEvent(new Event('themechange'));
  }

  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const norm = s => s.toLowerCase().replace(/\s+/g, '');

  // 頂部搜尋：章節標題＋詞彙
  function initSearch() {
    const box = document.querySelector('.search input');
    const out = document.querySelector('.search-results');
    if (!box || !out) return;
    let items = null, active = -1;
    async function load() {
      if (items) return items;
      const [bs, gl] = await Promise.all([books(), glossary().catch(() => [])]);
      const secs = [];
      for (const b of bs) {
        if (!b.pdf) continue;
        for (const c of [...(b.chapters || []), ...(b.appendix || [])]) {
          secs.push({ k: norm(c.t), t: c.t, sub: `《${b.title}》${c.n ? '第 ' + c.n + ' 章' : '附錄'}`, url: readerUrl(b.slug, c.p) });
          for (const s of c.s || []) secs.push({ k: norm(s.t), t: s.t, sub: `《${b.title}》${chapterLabel(c)}`, url: readerUrl(b.slug, s.p) });
        }
      }
      const terms = gl.map(([zh, en, code, ch, p]) => {
        const b = bookBy(bs, code);
        return { k: norm(zh) + '|' + en.toLowerCase(), t: `${zh}（${en}）`, sub: `《${b.title}》${ch === 'A' ? '附錄' : '第 ' + ch + ' 章'}，第 ${p} 頁`, url: readerUrl(b.slug, p) };
      });
      items = { secs, terms };
      return items;
    }
    function render(q) {
      const k = norm(q);
      if (!k) { out.hidden = true; return; }
      const pick = list => list.filter(x => x.k.includes(k)).slice(0, 8);
      const a = pick(items.secs), g = pick(items.terms);
      const row = x => `<a href="${x.url}">${esc(x.t)}<br><small>${esc(x.sub)}</small></a>`;
      out.innerHTML = (a.length ? '<h4>章節</h4>' + a.map(row).join('') : '') +
        (g.length ? '<h4>名詞</h4>' + g.map(row).join('') : '') +
        (!a.length && !g.length ? `<div class="empty">找不到「${esc(q)}」。可以試試英文，或在閱讀器內用全文搜尋。</div>` : '') +
        (g.length ? `<a href="glossary.html?q=${encodeURIComponent(q)}"><small>在詞彙表查看全部結果</small></a>` : '');
      out.hidden = false; active = -1;
    }
    box.addEventListener('focus', load, { once: true });
    box.addEventListener('input', async () => { await load(); render(box.value); });
    box.addEventListener('keydown', e => {
      const links = [...out.querySelectorAll('a')];
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        active = (active + (e.key === 'ArrowDown' ? 1 : -1) + links.length) % links.length;
        links.forEach((l, i) => l.classList.toggle('active', i === active));
      } else if (e.key === 'Enter' && links.length) {
        location.href = (links[active] || links[0]).href;
      } else if (e.key === 'Escape') { out.hidden = true; box.blur(); }
    });
    document.addEventListener('click', e => { if (!e.target.closest('.search')) out.hidden = true; });
    document.addEventListener('keydown', e => {
      if (e.key === '/' && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); box.focus(); }
    });
  }

  function init() {
    applyTheme();
    document.querySelectorAll('[data-action=theme]').forEach(b => b.addEventListener('click', toggleTheme));
    initSearch();
  }

  return { store, books, glossary, bookBy, readSet, setRead, progress, locate, chapterLabel, readerUrl, esc, norm, init };
})();

document.addEventListener('DOMContentLoaded', AP.init);
