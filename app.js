/* مكتبة الباز — منطق الصفحة الرئيسية */
(function () {
  'use strict';
  var DATA = { books: null, kids: null, reciters: null, docs: null };
  var state = { tab: 'books', cat: 'all', sort: 'dl', shown: 24, kidsShown: 24, q: '', rec: null, surah: null };
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var aud = $('#aud');

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }
  function ar(n) { return String(n).replace(/[0-9]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[d]; }); }
  function norm(s) {
    return String(s || '').replace(/[\u064B-\u0652\u0670\u0640\u06D6-\u06ED]/g, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي')
      .replace(/[^\p{L}\p{N}]+/gu, ' ').replace(/\s+/g, ' ').trim().toLowerCase();
  }
  var CATALOG = null;
  function loadCatalog() {
    if (CATALOG) return Promise.resolve(CATALOG);
    return fetch('catalog.json', { cache: 'force-cache' }).then(function (r) {
      if (!r.ok) throw new Error('catalog'); return r.json();
    }).then(function (j) {
      CATALOG = j;
      DATA.books = { cats: j.cats, books: j.books };
      DATA.kids = { kids: j.kids };
      DATA.docs = j.docs; DATA.reciters = j.reciters;
      return j;
    });
  }
  function getJSON(name) { return loadCatalog().then(function () { return DATA[name]; }); }
  function mb(x) { return x ? (x >= 1 ? Math.round(x) + ' م.ب' : Math.round(x * 1024) + ' ك.ب') : ''; }

  /* ---------- cards ---------- */
  var PAL = [["#0e3b2e","#1d6a4c"],["#3a2b16","#7a5c2a"],["#1b2a4a","#3c5a8a"],["#4a1f22","#8a3b3f"],["#243b2f","#4f6b4a"],["#2b2440","#514472"],["#123c44","#2b6b73"],["#402a1c","#7d5638"]];
  function hue(id) { var h = 0; for (var i = 0; i < id.length; i++) h = (h * 31 + id.charCodeAt(i)) % 9973; return h % PAL.length; }
  function jacket(it) {
    var p = PAL[hue(it.id || it.yt || it.t)];
    return '<span class="jacket" style="--c1:' + p[0] + ';--c2:' + p[1] + '">' +
      '<span class="jt">' + esc(it.t) + '</span>' +
      (it.a ? '<span class="ja">' + esc(it.a) + '</span>' : '') +
      (it.catName ? '<span class="jc">' + esc(it.catName) + '</span>' : '') + '</span>';
  }
  function itemURL(id, t) {
    var d = t === 'k' ? 'kid/' : (t === 'd' ? 'doc/' : 'book/');
    return d + encodeURIComponent(id) + '.html';
  }
  function card(it, type) {
    var meta = [];
    if (it.p) meta.push(ar(it.p) + ' صفحة');
    if (it.mb) meta.push(mb(it.mb));
    var t = type === 'k' ? 'k' : 'b';
    var href = itemURL(it.id, t);
    return '<article class="card"><a class="cover" href="' + href + '">' + jacket(it) + '</a>' +
      '<div class="body"><h3><a href="' + href + '">' + esc(it.t) + '</a></h3>' +
      (it.a ? '<p class="by">' + esc(it.a) + '</p>' : '') +
      '<p class="mt">' + esc(meta.join(' · ')) + '</p></div></article>';
  }

  /* ---------- books ---------- */
  function sortList(list) {
    var L = list.slice();
    if (state.sort === 'az') L.sort(function (a, b) { return a.t.localeCompare(b.t, 'ar'); });
    else if (state.sort === 'new') L.sort(function (a, b) { return (parseInt(b.y, 10) || 0) - (parseInt(a.y, 10) || 0); });
    else L.sort(function (a, b) { return (b.dl || 0) - (a.dl || 0); });
    return L;
  }
  function renderCats() {
    var cats = DATA.books.cats, html = '<button class="chip" data-cat="all" aria-pressed="' + (state.cat === 'all') + '">الكل</button>';
    Object.keys(cats).forEach(function (k) {
      if (k === 'kids') return;
      html += '<button class="chip" data-cat="' + k + '" aria-pressed="' + (state.cat === k) + '">' + esc(cats[k]) + '</button>';
    });
    $('#cats').innerHTML = html;
    $('#cats').querySelectorAll('.chip').forEach(function (b) {
      b.addEventListener('click', function () {
        state.cat = b.getAttribute('data-cat'); state.shown = 24; renderCats(); renderBooks();
      });
    });
  }
  function booksForView() {
    var L = DATA.books.books;
    if (state.cat !== 'all') L = L.filter(function (x) { return x.c === state.cat; });
    return sortList(L);
  }
  function renderBooks() {
    var L = booksForView();
    var cats = DATA.books.cats;
    var slice = L.slice(0, state.shown).map(function (x) {
      x = Object.assign({}, x); x.catName = cats[x.c] || ''; return card(x, 'b');
    });
    $('#books-grid').innerHTML = slice.join('') || '<p class="empty">لا توجد كتب في هذا التصنيف.</p>';
    $('#books-count').textContent = ar(L.length) + ' كتابًا';
    $('#more').classList.toggle('hidden', L.length <= state.shown);
  }
  function renderSort() {
    var sel = document.createElement('select');
    sel.className = 'chip';
    sel.setAttribute('aria-label', 'ترتيب');
    sel.style.marginInlineStart = 'auto';
    [['dl', 'الأكثر قراءة'], ['new', 'الأحدث'], ['az', 'أبجدي']].forEach(function (o) {
      var op = document.createElement('option'); op.value = o[0]; op.textContent = o[1]; sel.appendChild(op);
    });
    sel.addEventListener('change', function () { state.sort = sel.value; state.shown = 24; renderBooks(); });
    var head = $('#view-books .shead');
    head.appendChild(sel);
  }

  /* ---------- kids ---------- */
  function renderKids() {
    var L = sortList(DATA.kids.kids);
    $('#kids-grid').innerHTML = L.slice(0, state.kidsShown).map(function (x) { return card(x, 'k'); }).join('') || '<p class="empty">لا توجد حكايات بعد.</p>';
    $('#kids-count').textContent = ar(L.length) + ' حكاية';
    $('#kids-more').classList.toggle('hidden', L.length <= state.kidsShown);
  }

  /* ---------- docs ---------- */
  function renderDocs() {
    var L = DATA.docs || [];
    $('#docs-grid').innerHTML = L.map(function (d) {
      return '<article class="card"><a class="cover" href="' + itemURL(d.yt, 'd') + '" style="aspect-ratio:16/9">' +
        '<img src="https://i.ytimg.com/vi/' + encodeURIComponent(d.yt) + '/hqdefault.jpg" alt="" loading="lazy" decoding="async" onerror="this.remove()">' +
        '</a><div class="body"><h3><a href="item.html?id=' + encodeURIComponent(d.yt) + '&t=d">' + esc(d.t) + '</a></h3>' +
        '<p class="by">' + esc(d.ch) + '</p><p class="mt">وثائقي</p></div></article>';
    }).join('') || '<p class="empty">لا توجد وثائقيات بعد.</p>';
    $('#docs-count').textContent = ar(L.length) + ' وثائقي';
  }

  /* ---------- reciters ---------- */
  var SURAHS = ['الفاتحة','البقرة','آل عمران','النساء','المائدة','الأنعام','الأعراف','الأنفال','التوبة','يونس','هود','يوسف','الرعد','إبراهيم','الحجر','النحل','الإسراء','الكهف','مريم','طه','الأنبياء','الحج','المؤمنون','النور','الفرقان','الشعراء','النمل','القصص','العنكبوت','الروم','لقمان','السجدة','الأحزاب','سبأ','فاطر','يس','الصافات','ص','الزمر','غافر','فصلت','الشورى','الزخرف','الدخان','الجاثية','الأحقاف','محمد','الفتح','الحجرات','ق','الذاريات','الطور','النجم','القمر','الرحمن','الواقعة','الحديد','المجادلة','الحشر','الممتحنة','الصف','الجمعة','المنافقون','التغابن','الطلاق','التحريم','الملك','القلم','الحاقة','المعارج','نوح','الجن','المزمل','المدثر','القيامة','الإنسان','المرسلات','النبأ','النازعات','عبس','التكوير','الانفطار','المطففين','الانشقاق','البروج','الطارق','الأعلى','الغاشية','الفجر','البلد','الشمس','الليل','الضحى','الشرح','التين','العلق','القدر','البينة','الزلزلة','العاديات','القارعة','التكاثر','العصر','الهمزة','الفيل','قريش','الماعون','الكوثر','الكافرون','النصر','المسد','الإخلاص','الفلق','الناس'];
  function renderReciters(filter) {
    var L = DATA.reciters, f = norm(filter || '');
    if (f) L = L.filter(function (r) { return norm(r.n).indexOf(f) > -1 || norm(r.m).indexOf(f) > -1; });
    $('#rec-list').innerHTML = L.map(function (r, i) {
      return '<button class="ritem" data-i="' + i + '" data-name="' + esc(r.n) + '"><b>' + esc(r.n) + '</b><span>' + esc(r.m) + '</span></button>';
    }).join('') || '<p class="empty">لا يوجد قارئ بهذا الاسم.</p>';
    $('#rec-count').textContent = ar(L.length) + ' قارئًا';
    $('#rec-list').querySelectorAll('.ritem').forEach(function (b) {
      b.addEventListener('click', function () {
        var name = b.getAttribute('data-name');
        state.rec = DATA.reciters.filter(function (r) { return r.n === name; })[0];
        $('#rec-list').querySelectorAll('.ritem').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
        openReciter();
      });
    });
  }
  function openReciter() {
    var r = state.rec; if (!r) return;
    $('#rec-panel').classList.remove('hidden');
    $('#rec-title').textContent = r.n + ' — ' + r.m;
    $('#surah-grid').innerHTML = SURAHS.map(function (s, i) {
      var n = i + 1;
      return '<button class="sbtn" data-n="' + n + '">' + s + '<small>' + ar(n) + '</small></button>';
    }).join('');
    $('#surah-grid').querySelectorAll('.sbtn').forEach(function (b) {
      b.addEventListener('click', function () { play(parseInt(b.getAttribute('data-n'), 10)); });
    });
    $('#rec-panel').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function play(n) {
    var r = state.rec; if (!r) return;
    var file = ('00' + n).slice(-3) + '.mp3';
    state.surah = n;
    aud.src = r.s + file;
    $('#player').classList.remove('hidden');
    $('#player-title').textContent = SURAHS[n - 1];
    $('#player-sub').textContent = r.n;
    $('#surah-grid').querySelectorAll('.sbtn').forEach(function (b) {
      b.setAttribute('aria-current', b.getAttribute('data-n') === String(n));
    });
    aud.play().catch(function () { });
  }
  aud.addEventListener('ended', function () { if (state.surah && state.surah < 114) play(state.surah + 1); });
  $('#player-close').addEventListener('click', function () { aud.pause(); $('#player').classList.add('hidden'); });

  /* ---------- search ---------- */
  var t = null;
  $('#q').addEventListener('input', function (e) {
    var v = e.target.value.trim();
    clearTimeout(t);
    t = setTimeout(function () { state.q = v; doSearch(); }, 130);
  });
  function doSearch() {
    var q = state.q;
    if (norm(q).length < 2) { showTab(state.tab); return; }
    if (state.tab === 'recitations') { renderReciters(q); return; }
    Promise.all([getJSON('books'), getJSON('kids'), getJSON('docs')]).then(function () {
      var f = norm(q);
      var cats = DATA.books.cats;
      var books = DATA.books.books.filter(function (x) { return norm(x.t + ' ' + x.a).indexOf(f) > -1; });
      var kids = DATA.kids.kids.filter(function (x) { return norm(x.t + ' ' + x.a).indexOf(f) > -1; });
      var docs = DATA.docs.filter(function (x) { return norm(x.t + ' ' + x.ch).indexOf(f) > -1; });
      var html = '';
      if (books.length) html += '<div class="shead"><h2>كتب</h2><span class="cnt">' + ar(books.length) + '</span></div><div class="grid">' +
        books.slice(0, 30).map(function (x) { var y = Object.assign({}, x); y.catName = cats[x.c] || ''; return card(y, 'b'); }).join('') + '</div>';
      if (kids.length) html += '<div class="shead"><h2>حكايات أطفال</h2><span class="cnt">' + ar(kids.length) + '</span></div><div class="grid">' +
        kids.slice(0, 12).map(function (x) { return card(x, 'k'); }).join('') + '</div>';
      if (docs.length) html += '<div class="shead"><h2>وثائقيات</h2><span class="cnt">' + ar(docs.length) + '</span></div><div class="grid">' +
        docs.map(function (d) { return '<article class="card"><a class="cover" href="' + itemURL(d.yt, 'd') + '" style="aspect-ratio:16/9"><img src="https://i.ytimg.com/vi/' + encodeURIComponent(d.yt) + '/hqdefault.jpg" alt="" loading="lazy"></a><div class="body"><h3><a href="' + itemURL(d.yt, 'd') + '">' + esc(d.t) + '</a></h3><p class="by">' + esc(d.ch) + '</p></div></article>'; }).join('') + '</div>';
      $('#search-results').innerHTML = html || '<p class="empty">لا نتائج عن «' + esc(q) + '». جرّب كلمة أقصر أو اسم المؤلف.</p>';
      $('#search-count').textContent = ar(books.length + kids.length + docs.length) + ' نتيجة';
      showView('view-search');
    });
  }

  /* ---------- tabs ---------- */
  function showView(id) {
    ['view-books', 'view-recit', 'view-kids', 'view-docs', 'view-search'].forEach(function (v) {
      $('#' + v).classList.toggle('hidden', v !== id);
    });
  }
  function showTab(tab) {
    state.tab = tab;
    var hero = $('#hero'); if (hero) hero.classList.toggle('compact', tab !== 'books');
    $('#tabs').querySelectorAll('a').forEach(function (a) {
      if (a.getAttribute('data-tab') === tab) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
    if (tab === 'books') { showView('view-books'); renderBooks(); }
    else if (tab === 'kids') { showView('view-kids'); getJSON('kids').then(renderKids); }
    else if (tab === 'docs') { showView('view-docs'); getJSON('docs').then(renderDocs); }
    else if (tab === 'recitations') { showView('view-recit'); getJSON('reciters').then(function () { renderReciters(''); }); }
  }
  $('#tabs').querySelectorAll('a').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var tab = a.getAttribute('data-tab');
      if (location.hash !== '#' + tab) history.replaceState(null, '', '#' + tab);
      showTab(tab);
    });
  });
  $('#more').addEventListener('click', function () { state.shown += 24; renderBooks(); });
  (function () {
    var l = document.createElement('p');
    l.className = 'catlink';
    l.innerHTML = '<a href="categories.html">تصفّح كل التصنيفات ←</a>';
    var c = $('#cats');
    if (c && c.parentNode) c.parentNode.insertBefore(l, c.nextSibling);
  })();
  $('#kids-more').addEventListener('click', function () { state.kidsShown += 24; renderKids(); });

  /* ---------- boot ---------- */
  getJSON('books').then(function () {
    renderSort(); renderCats(); renderBooks();
    var cats = Object.keys(DATA.books.cats).filter(function (k) { return k !== 'kids'; }).length;
    $('#stats').innerHTML = '<div><b>' + ar(DATA.books.books.length) + '</b>كتابًا</div><div><b>' + ar(cats) + '</b>تصنيفًا</div>';
    return getJSON('reciters').then(function () {
      $('#stats').insertAdjacentHTML('beforeend', '<div><b>' + ar(DATA.reciters.length) + '</b>قارئًا</div>');
    }).catch(function () { });
  }).then(function () {
    return getJSON('kids').then(function () {
      $('#stats').insertAdjacentHTML('beforeend', '<div><b>' + ar(DATA.kids.kids.length) + '</b>حكاية أطفال</div>');
    });
  }).catch(function () {
    $('#books-grid').innerHTML = '<p class="empty">تعذّر تحميل الكتالوج. تأكد من الاتصال وأعد تحميل الصفحة.</p>';
  });
  var qp = new URLSearchParams(location.search).get('q');
  if (qp) { $('#q').value = qp; state.q = qp; setTimeout(doSearch, 300); }
  var h = (location.hash || '').replace('#', '');
  if (['books', 'kids', 'docs', 'recitations'].indexOf(h) > -1 && h !== 'books') showTab(h);
})();
