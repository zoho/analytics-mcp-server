(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  /* ---- Theme toggle ---- */
  var root = document.documentElement;
  var saved = store.get('za-theme');
  if (saved) root.setAttribute('data-theme', saved);
  var themeBtn = $('#theme-btn');
  if (themeBtn) themeBtn.addEventListener('click', function () {
    var dark = root.getAttribute('data-theme') === 'dark' ||
      (!root.getAttribute('data-theme') && matchMedia('(prefers-color-scheme: dark)').matches);
    var next = dark ? 'light' : 'dark';
    root.setAttribute('data-theme', next); store.set('za-theme', next);
  });

  /* ---- Mobile menu ---- */
  var menuBtn = $('#menu-btn');
  if (menuBtn) menuBtn.addEventListener('click', function () { document.body.classList.toggle('menu-open'); });

  /* ---- Site navigation (left rail) and Previous / Next links, driven by assets/nav.js ---- */
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }
  var page = location.pathname.split('/').pop() || 'index.html';
  var sidebar = $('#sidebar');
  var flat = [];
  if (sidebar && window.SITE_NAV) {
    var nav = el('nav', 'side-nav');
    window.SITE_NAV.forEach(function (sec) {
      var group = el('div', 'side-group');
      group.appendChild(el('h4', '', sec.section));
      sec.items.forEach(function (item) {
        function link(p, extra) {
          var a = el('a', extra || '', p.title);
          a.href = p.href;
          if (p.href === page) { a.classList.add('active'); a.setAttribute('aria-current', 'page'); }
          flat.push({ title: p.title, href: p.href, parent: item.children ? item.title : '' });
          return a;
        }
        if (!item.children) { group.appendChild(link(item)); return; }
        var folder = el('details', 'side-folder');
        var sum = el('summary', '', item.title);
        folder.appendChild(sum);
        var kids = el('div', 'side-children');
        item.children.forEach(function (c) { kids.appendChild(link(c)); });
        folder.appendChild(kids);
        folder.open = item.children.some(function (c) { return c.href === page; });
        group.appendChild(folder);
      });
      nav.appendChild(group);
    });
    sidebar.appendChild(nav);
    var tocBox = el('div', 'side-group sidebar-toc');
    tocBox.appendChild(el('h4', '', 'On this page'));
    var tocNav = el('nav', 'toc'); tocNav.id = 'toc-mobile';
    tocBox.appendChild(tocNav);
    sidebar.appendChild(tocBox);
  }

  var pn = $('#page-nav');
  if (pn) {
    var i = flat.map(function (f) { return f.href; }).indexOf(page);
    function pnLink(f, dir) {
      var a = el('a', dir === 'next' ? 'next' : '');
      a.href = f.href;
      a.appendChild(el('small', '', dir === 'next' ? 'Next →' : '← Previous'));
      a.appendChild(document.createTextNode((f.parent ? f.parent + ' · ' : '') + f.title));
      return a;
    }
    if (i > 0) pn.appendChild(pnLink(flat[i - 1], 'prev')); else pn.appendChild(el('span'));
    if (i >= 0 && i < flat.length - 1) pn.appendChild(pnLink(flat[i + 1], 'next'));
  }

  /* ---- Build "On this page" TOC (right rail on wide screens, inside the drawer on narrow ones) ---- */
  var tocs = $$('.toc');
  var heads = $$('main h2, main h3[id]').filter(function (h) { return h.id; });
  var links = [];
  heads.forEach(function (h) {
    var anchors = tocs.map(function (toc) {
      var a = document.createElement('a');
      a.href = '#' + h.id;
      a.textContent = h.getAttribute('data-toc') || h.textContent;
      if (h.tagName === 'H3') a.className = 'sub';
      a.addEventListener('click', function () { document.body.classList.remove('menu-open'); });
      toc.appendChild(a);
      return a;
    });
    links.push({ el: h, anchors: anchors });
  });
  if (!links.length) tocs.forEach(function (t) { var box = t.parentNode; box.style.display = 'none'; });

  /* ---- Scroll spy ---- */
  function keepVisible(a) {
    var box = a.closest('.toc-aside, .sidebar');
    if (!box || !box.offsetParent) return;
    var top = a.getBoundingClientRect().top - box.getBoundingClientRect().top;
    if (top < 40 || top > box.clientHeight - 60) box.scrollTop += top - box.clientHeight / 2;
  }
  function spy() {
    var cur = links[0], y = window.scrollY + 120;
    links.forEach(function (l) { if (l.el.offsetTop <= y) cur = l; });
    if (window.innerHeight + window.scrollY >= document.body.offsetHeight - 4) cur = links[links.length - 1];
    links.forEach(function (l) { l.anchors.forEach(function (a) { a.classList.toggle('active', l === cur); }); });
    if (cur) cur.anchors.forEach(keepVisible);
  }
  if (links.length) { window.addEventListener('scroll', spy, { passive: true }); spy(); }

  /* ---- Tabs (grouped by data-group so the host choice syncs across a page) ---- */
  function activate(tabs, key) {
    var btns = $$('[role=tab]', tabs), found = false;
    btns.forEach(function (b) { if (b.dataset.tab === key) found = true; });
    if (!found) return;
    btns.forEach(function (b) {
      var on = b.dataset.tab === key;
      b.setAttribute('aria-selected', on);
      var p = document.getElementById(b.getAttribute('aria-controls'));
      if (p) p.hidden = !on;
    });
  }
  $$('.tabs').forEach(function (tabs, i) {
    $$('[role=tab]', tabs).forEach(function (b, j) {
      b.id = b.id || 'tab-' + i + '-' + j;
      var panel = $$('.tab-panel', tabs)[j];
      panel.id = panel.id || 'panel-' + i + '-' + j;
      b.setAttribute('aria-controls', panel.id);
      b.dataset.tab = b.dataset.tab || b.textContent.trim().toLowerCase().replace(/\s+/g, '-');
      b.addEventListener('click', function () {
        var key = b.dataset.tab;
        $$('.tabs').forEach(function (t) { activate(t, key); });
        store.set('za-host', key);
      });
    });
    var first = $('[role=tab]', tabs);
    activate(tabs, first.dataset.tab);
  });
  var host = store.get('za-host');
  if (host) $$('.tabs').forEach(function (t) { activate(t, host); });

  /* ---- Copy buttons ---- */
  $$('.code').forEach(function (box) {
    var btn = document.createElement('button');
    btn.className = 'copy'; btn.type = 'button'; btn.textContent = 'Copy';
    btn.addEventListener('click', function () {
      var text = $('pre', box).innerText.replace(/\n$/, '');
      var done = function () { btn.textContent = 'Copied'; btn.classList.add('done');
        setTimeout(function () { btn.textContent = 'Copy'; btn.classList.remove('done'); }, 1600); };
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(done);
      else { var t = document.createElement('textarea'); t.value = text; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); done(); }
    });
    box.appendChild(btn);
  });

  /* ---- Data-centre picker: rewrites URL placeholders in code blocks ---- */
  var DCS = {
    us: ['accounts.zoho.com', 'analyticsapi.zoho.com', 'mcp.zoho.com'],
    eu: ['accounts.zoho.eu', 'analyticsapi.zoho.eu', 'mcp.zoho.eu'],
    in: ['accounts.zoho.in', 'analyticsapi.zoho.in', 'mcp.zoho.in'],
    au: ['accounts.zoho.com.au', 'analyticsapi.zoho.com.au', 'mcp.zoho.com.au'],
    jp: ['accounts.zoho.jp', 'analyticsapi.zoho.jp', 'mcp.zoho.jp'],
    ca: ['accounts.zohocloud.ca', 'analyticsapi.zohocloud.ca', null],
    sa: ['accounts.zoho.sa', 'analyticsapi.zoho.sa', null],
    cn: ['accounts.zoho.com.cn', 'analyticsapi.zoho.com.cn', null]
  };
  function applyDC(k) {
    var d = DCS[k] || DCS.us;
    $$('[data-dc]').forEach(function (el) {
      var v = d[{ accounts: 0, api: 1, mcp: 2 }[el.dataset.dc]];
      if (v) el.textContent = el.dataset.dc === 'mcp' ? 'https://' + v : 'https://' + v;
    });
    $$('.dc-note').forEach(function (n) { n.hidden = !!d[2]; });
    $$('.dc-select').forEach(function (s) { s.value = k; });
  }
  $$('.dc-select').forEach(function (s) {
    s.addEventListener('change', function () { store.set('za-dc', s.value); applyDC(s.value); });
  });
  applyDC(store.get('za-dc') || 'us');
})();
