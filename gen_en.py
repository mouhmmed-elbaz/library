#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the English edition of Elbaz Library under /library/en/."""
import json, os, re, html, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "_site")
EN = os.path.join(OUT, "en")
BASE = "https://mouhmmed-elbaz.github.io/library"
SITE = "Elbaz Library"

CATS = {
 "quran": ("Qur'an & Tafsir", "Commentaries on the Qur'an, from the earliest complete tafsir to modern readings, plus the sciences of the text."),
 "hadith": ("Hadith & Its Sciences", "The major collections and their commentaries, the criticism of chains, and the biographical dictionaries of narrators."),
 "fiqh": ("Fiqh (Islamic Law)", "The law of the schools: worship, transactions and family law, with the comparative manuals and the standard primers."),
 "usul": ("Usul al-Fiqh", "Legal theory: how rulings are derived from the sources, and the arguments over analogy, consensus and the aims of the law."),
 "aqida": ("Aqeedah (Creed)", "Statements of belief and the schools of theology, with the classic refutations and the literature on sects."),
 "sira": ("Seerah (Prophetic Biography)", "The life of the Prophet: the early biographies, the campaigns, and the devotional and modern retellings."),
 "history": ("History & Civilisation", "Chronicles and universal histories of the Islamic world, and the analysis of how states rise and fall."),
 "adab": ("Literature & Poetry", "Classical Arabic prose and belles-lettres: al-Jahiz, Ibn al-Muqaffa', the essay, the epistle and the anecdote."),
 "lugha": ("Arabic Language", "Grammar, morphology and rhetoric, and the great dictionaries of the Arabic tongue."),
 "falsafa": ("Philosophy & Logic", "The Arabic philosophical tradition: Ibn Sina, al-Farabi, logic, medicine and the dialogue with theology."),
 "tarajim": ("Biographies", "Biographical dictionaries of scholars, judges and notables, and the literature of generations and lineages."),
 "jughrafia": ("Geography & Travel", "Travel accounts and geographical dictionaries: the routes, cities and peoples of the medieval world."),
 "iqtisad": ("Economy & Accounting", "Economics and accounting in Arabic: the principles, the Islamic framework, and the university texts."),
 "uloom": ("Science & Medicine", "The Arabic sciences: astronomy, geodesy, mineralogy, medicine and the history of science."),
 "mawsoat": ("Encyclopedias", "Reference works and encyclopedias, including translated European references and the classical Arabic bibliographies."),
 "makhtutat": ("Manuscripts", "Manuscript studies and catalogues: codicology, library catalogues and the tools for identifying copies."),
}

UI = {
 "brand": "Elbaz Library",
 "tag": "Books &middot; Recitations &middot; Stories",
 "search_ph": "Search a book, an author, a subject…",
 "nav_books": "Books",
 "nav_cats": "Categories",
 "nav_recit": "Recitations",
 "nav_ar": "العربية",
 "hero_h1": "A free Arabic library you can read on any connection",
 "hero_p": "Classical and modern Arabic books, read straight from the Internet Archive, with the source and licence stated on every page. No ads, no account, no subscription.",
 "books": "Books",
 "cats": "Categories",
 "read": "Read now",
 "download": "Download PDF",
 "source": "Source page",
 "about": "About",
 "about_p": "Elbaz Library collects Arabic books that are free to read from the Internet Archive. We do not host the files: reading and downloading happen on the source page, which is linked from every book.",
 "licence": "Licence",
 "note": "This is the English edition. It covers the most important works first; the rest of the collection is being added in batches.",
 "empty": "No books match that search. Try a shorter word or an author's name.",
 "results": "results",
 "all_books": "All books",
 "back": "All books",
 "related": "More in",
 "meta_pages": "pages",
 "notfound": "Page not found",
}

PAL = [["#0e3b2e", "#1d6a4c"], ["#3a2b16", "#7a5c2a"], ["#1b2a4a", "#3c5a8a"], ["#4a1f22", "#8a3b3f"],
       ["#243b2f", "#4f6b4a"], ["#2b2440", "#514472"], ["#123c44", "#2b6b73"], ["#402a1c", "#7d5638"]]


def esc(s):
    return html.escape(str(s or ""), quote=True)


def hue(s):
    h = 0
    for ch in str(s):
        h = (h * 31 + ord(ch)) % 9973
    return h % len(PAL)


def jacket(it, cat_name, cls=""):
    p = PAL[hue(it["id"])]
    return ('<span class="jacket %s" style="--c1:%s;--c2:%s"><span class="jt">%s</span>%s%s</span>'
            % (cls, p[0], p[1], esc(it["t"]),
               ('<span class="ja">%s</span>' % esc(it.get("a"))) if it.get("a") else "",
               ('<span class="jc">%s</span>' % esc(cat_name)) if cat_name else ""))


def head(title, desc, canonical, base, extra=""):
    return """<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<meta property="og:type" content="article">
<meta property="og:site_name" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#0e3b2e">
<link rel="manifest" href="%smanifest.webmanifest">
<link rel="icon" href="%sicon-192.png">
<link rel="apple-touch-icon" href="%sicon-192.png">
<link rel="stylesheet" href="%sstyle.css?v=2">
%s<script data-goatcounter="https://elbaz.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</head>
<body class="en">
""" % (esc(title), esc(desc), esc(canonical), SITE, esc(title), esc(desc), esc(canonical),
       base, base, base, base, extra)


def header(base, active=""):
    def t(key, label, href):
        cur = ' aria-current="page"' if key == active else ""
        return '<a href="%s" data-tab="%s"%s>%s</a>' % (href, key, cur, label)
    return """<header class="site">
  <div class="wrap">
    <div class="hd">
      <a class="logo" href="%sindex.html"><span class="mark">E</span><span>%s<small>%s</small></span></a>
      <form class="searchbox" action="%sindex.html" method="get" role="search">
        <span class="ico" aria-hidden="true"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></span>
        <input id="q" type="search" name="q" placeholder="%s" aria-label="Search the library">
      </form>
    </div>
    <nav class="tabs" id="tabs">
      %s
      %s
      %s
      %s
    </nav>
  </div>
</header>
""" % (base, UI["brand"], UI["tag"], base, UI["search_ph"],
       t("books", UI["nav_books"], base + "index.html"),
       t("cats", UI["nav_cats"], base + "categories.html"),
       t("recit", UI["nav_recit"], base + "index.html#recitations"),
       t("ar", UI["nav_ar"], base + "../index.html"))


def footer(base=""):
    return """<footer class="site">
  <div class="wrap">
    <h2>%s</h2>
    <p>%s</p>
    <p>We do not host copyrighted files. Every book page states its source and licence, and reading and downloading happen on the source page. If a work is yours and you want it removed, write to us and we will delete it.</p>
    <p class="credit">%s &middot; <a href="%sindex.html">Home</a> &middot; <a href="%scategories.html">Categories</a> &middot; <a href="%s../index.html">النسخة العربية</a></p>
  </div>
</footer>
<script>
if ('serviceWorker' in navigator) { window.addEventListener('load', function(){ navigator.serviceWorker.register('%ssw.js').catch(function(){}); }); }
</script>
</body>
</html>
""" % (UI["about"], UI["about_p"], SITE, base, base, base, base)


def lic_text(li):
    li = (li or "").strip()
    if not li or re.search(r"[\u0600-\u06FF]", li):
        return "Rights as stated on the source page"
    return li


def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def card(it, cat_name, base):
    return ('<article class="card" data-t="%s" data-a="%s" data-c="%s">'
            '<a class="cover" href="%sbook/%s.html">%s</a>'
            '<div class="body"><h3><a href="%sbook/%s.html">%s</a></h3>%s</div></article>'
            % (esc(it["t"].lower()), esc((it.get("a") or "").lower()), esc(cat_name.lower()),
               base, it["id"], jacket(it, cat_name),
               base, it["id"], esc(it["t"]),
               ('<p class="by">%s</p>' % esc(it.get("a"))) if it.get("a") else ""))


SEARCH_JS = """<script>
(function(){
  var q = new URLSearchParams(location.search).get('q');
  var box = document.getElementById('q');
  if (q) { box.value = q; run(q); }
  box.addEventListener('input', function(){ run(box.value); });
  function run(v){
    v = (v||'').trim().toLowerCase();
    var cards = document.querySelectorAll('.grid .card');
    var n = 0;
    cards.forEach(function(c){
      var hit = !v || c.dataset.t.indexOf(v) >= 0 || c.dataset.a.indexOf(v) >= 0 || c.dataset.c.indexOf(v) >= 0;
      c.style.display = hit ? '' : 'none';
      if (hit) n++;
    });
    var out = document.getElementById('search-count');
    if (out) out.textContent = v ? (n + ' ' + out.dataset.unit) : '';
  }
})();
</script>
"""


def main():
    cat = json.load(open(os.path.join(ROOT, "data", "catalog.json"), encoding="utf-8"))
    det = json.load(open(os.path.join(ROOT, "data", "details.json"), encoding="utf-8"))
    en = json.load(open(os.path.join(ROOT, "data", "en_books.json"), encoding="utf-8"))
    idx = {b["id"]: b for b in cat["books"]}

    items = []
    for bid, e in en.items():
        b = idx.get(bid)
        if not b:
            continue
        items.append({"id": bid, "t": e["t"], "a": e.get("a", ""), "c": b["c"],
                      "d": e.get("d", ""), "v": e.get("v", 1),
                      "p": b.get("p"), "mb": b.get("mb"), "y": b.get("y"), "li": b.get("li", "")})
    items.sort(key=lambda x: (list(CATS).index(x["c"]) if x["c"] in CATS else 99, x["t"]))

    os.makedirs(EN, exist_ok=True)
    for f in ["style.css", "icon-192.png", "icon-512.png"]:
        shutil.copy(os.path.join(OUT, f), os.path.join(EN, f))

    # ---------- home ----------
    chips = "".join('<a class="chip" href="cat/%s.html">%s</a>' % (k, esc(v[0])) for k, v in CATS.items() if any(i["c"] == k for i in items))
    grid = "".join(card(i, CATS.get(i["c"], ("", ""))[0], "") for i in items)
    home = head("Elbaz Library — a free Arabic library in English",
                "A free Arabic digital library: %d classical and modern books with English titles, read straight from the Internet Archive." % len(items),
                BASE + "/en/", "",
                '<link rel="alternate" hreflang="ar" href="%s/">\n<link rel="alternate" hreflang="en" href="%s/en/">\n' % (BASE, BASE)) + header("") + """
<main class="wrap">
<section class="hero" id="hero">
  <h1>%s</h1>
  <p>%s</p>
</section>
<section id="view-books">
  <div class="shead"><h2>%s</h2><span class="cnt" id="search-count" data-unit="%s">%d</span></div>
  <div class="chips">%s</div>
  <div class="grid" id="books-grid">%s</div>
  <p class="note">%s</p>
</section>
<section id="recitations">
  <div class="shead"><h2>%s</h2></div>
  <p class="note">The Qur'an recitations are Arabic audio by 190 reciters, streamed from mp3quran. The section itself is in Arabic.</p>
  <div class="acts"><a class="btn" href="../index.html#recitations">Open the recitations</a> <a class="btn alt" href="../mushaf.html">Listen to the whole Qur'an</a></div>
</section>
</main>
""" % (UI["hero_h1"], UI["hero_p"], UI["books"], UI["results"], len(items), chips, grid, UI["note"], UI["nav_recit"]) + SEARCH_JS + footer("")
    write("en/index.html", home)

    # ---------- categories ----------
    catcards = ""
    for k, (name, intro) in CATS.items():
        n = sum(1 for i in items if i["c"] == k)
        if not n:
            continue
        catcards += ('<article class="card"><div class="body"><h3><a href="cat/%s.html">%s</a></h3>'
                     '<p class="by">%d books</p><p class="note">%s</p></div></article>' % (k, esc(name), n, esc(intro)))
    write("en/categories.html", head("Categories — %s" % SITE, "The sixteen sections of the library: Qur'an, hadith, law, history, language, philosophy and more.",
                                     BASE + "/en/categories.html", "",
                                     '<link rel="alternate" hreflang="ar" href="%s/categories.html">\n<link rel="alternate" hreflang="en" href="%s/en/categories.html">\n' % (BASE, BASE))
          + header("", "cats") + '<main class="wrap"><div class="shead"><h2>%s</h2></div><div class="grid">%s</div></main>' % (UI["cats"], catcards) + footer(""))

    # ---------- category pages ----------
    for k, (name, intro) in CATS.items():
        sub = [i for i in items if i["c"] == k]
        if not sub:
            continue
        url = "%s/en/cat/%s.html" % (BASE, k)
        body = header("../", "cats") + """<main class="wrap">
<div class="shead"><h2>%s</h2><span class="cnt">%d</span></div>
<p class="note">%s</p>
<div class="grid">%s</div>
<p><a class="btn alt" href="../categories.html">%s</a></p>
</main>""" % (esc(name), len(sub), esc(intro), "".join(card(x, name, "../") for x in sub), UI["back"]) + footer("../")
        write("en/cat/%s.html" % k, head("%s — %s" % (name, SITE), intro[:155], url, "../",
                                         '<link rel="alternate" hreflang="ar" href="%s/cat/%s.html">\n<link rel="alternate" hreflang="en" href="%s">\n' % (BASE, k, url)) + body)

    # ---------- book pages ----------
    for it in items:
        name = CATS.get(it["c"], ("", ""))[0]
        d = det.get(it["id"], {})
        url = "%s/en/book/%s.html" % (BASE, it["id"])
        ar_url = "%s/book/%s.html" % (BASE, it["id"])
        pdf = "https://archive.org/download/%s/%s" % (it["id"], d.get("pf", ""))
        src = "https://archive.org/details/%s" % it["id"]
        read = "../reader.html?id=%s&t=%s&pdf=%s" % (it["id"], it["t"], pdf)
        meta = []
        if it.get("p"):
            meta.append("%s %s" % (it["p"], UI["meta_pages"]))
        if it.get("mb"):
            meta.append("%s MB" % (int(round(float(it["mb"]))) if it["mb"] else ""))
        meta.append(name)
        ld = {"@context": "https://schema.org", "@type": "Book", "name": it["t"], "inLanguage": "ar",
              "url": url, "description": it["d"], "bookFormat": "https://schema.org/EBook",
              "isAccessibleForFree": True, "mainEntityOfPage": url,
              "publisher": {"@type": "Organization", "name": "Internet Archive", "url": "https://archive.org"}}
        if it.get("a"):
            ld["author"] = {"@type": "Person", "name": it["a"]}
        rel = [x for x in items if x["c"] == it["c"] and x["id"] != it["id"]][:6]
        relhtml = ""
        if rel:
            relhtml = '<div class="shead"><h2>%s %s</h2></div><div class="grid">%s</div>' % (
                UI["related"], esc(name), "".join(card(x, name, "../") for x in rel))
        body = header("../") + """<main class="wrap">
<div class="detail">
  <div><div class="bigcover jacket-wrap">%s</div></div>
  <div>
    <h1>%s</h1>
    %s
    <div class="meta">%s</div>
    <div class="acts">
      <a class="btn" href="%s">%s</a>
      <a class="btn alt" href="%s" rel="noopener">%s</a>
      <a class="btn alt" href="%s" rel="noopener">%s</a>
    </div>
    <div class="panel"><h2>About this book</h2><p>%s</p></div>
    <div class="panel src"><h2>Source &amp; licence</h2>
      <p>Source: Internet Archive (archive.org) — <a href="%s" rel="noopener">book page</a></p>
      <p>%s: %s</p>
      <p class="note">We do not host the files; reading and downloading happen on the Internet Archive. Check the source page before any commercial use.</p>
      <p class="note">This page in Arabic: <a href="%s" hreflang="ar">%s</a></p>
    </div>
  </div>
</div>
%s
</main>
""" % (jacket(it, name, "lg"), esc(it["t"]),
       ('<p class="sub">%s</p>' % esc(it["a"])) if it.get("a") else "",
       "".join("<span>%s</span>" % esc(m) for m in meta),
       esc(read), UI["read"], esc(pdf), UI["download"], esc(src), UI["source"],
       esc(it["d"]), esc(src), UI["licence"], esc(lic_text(it.get("li", ""))),
       ar_url, "النسخة العربية", relhtml) + footer("../")
        page = head("%s — %s | %s" % (it["t"], it.get("a") or name, SITE), (it["d"] or "")[:155], url, "../",
                    '<script type="application/ld+json">%s</script>\n<link rel="alternate" hreflang="ar" href="%s">\n<link rel="alternate" hreflang="en" href="%s">\n'
                    % (json.dumps(ld, ensure_ascii=False), ar_url, url)) + body
        write("en/book/%s.html" % it["id"], page)

    # ---------- reader ----------
    write("en/reader.html", head("Read — %s" % SITE, "Read a book from Elbaz Library.", BASE + "/en/reader.html", "") + header("") + """<main class="wrap">
<div class="shead"><h2 id="rt">Read</h2></div>
<iframe id="pdf" style="width:100%;height:78vh;border:1px solid var(--line);border-radius:12px;background:#fff" src="" title="Book PDF"></iframe>
<p class="note">The PDF is served by the Internet Archive. <a id="dl" href="#" rel="noopener">Download instead</a> · <a href="index.html">All books</a></p>
</main>
<script>
(function(){
  var p = new URLSearchParams(location.search);
  var t = p.get('t') || 'Read';
  document.getElementById('rt').textContent = t;
  document.title = t + ' — Elbaz Library';
  var pdf = p.get('pdf') || '';
  if (pdf) { document.getElementById('pdf').src = 'https://docs.google.com/viewer?embedded=true&url=' + encodeURIComponent(pdf); document.getElementById('dl').href = pdf; }
})();
</script>
""" + footer(""))

    # ---------- offline ----------
    write("en/offline.html", head("No connection — %s" % SITE, "This page is not available offline.", BASE + "/en/offline.html", "") +
          '<main class="wrap"><div class="shead"><h2>No connection</h2></div><p class="note">This page is not available offline. Books you opened before stay cached.</p><p><a class="btn" href="index.html">Home</a></p></main></body></html>')

    # ---------- manifest + sw ----------
    manifest = {"name": "Elbaz Library — English", "short_name": "Elbaz EN", "lang": "en", "dir": "ltr",
                "start_url": "./index.html", "scope": "./", "display": "standalone",
                "background_color": "#f7f4ec", "theme_color": "#0e3b2e",
                "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                          {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]}
    write("en/manifest.webmanifest", json.dumps(manifest, ensure_ascii=False, indent=1))
    sw = """const V = 'elbaz-en-v2';
const SHELL = ['./', './index.html', './categories.html', './style.css', './offline.html', './icon-192.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(V).then(c => Promise.all(SHELL.map(u => c.add(u).catch(() => null)))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  e.respondWith(fetch(req).then(r => { const cp = r.clone(); caches.open(V).then(c => c.put(req, cp)); return r; }).catch(() => caches.match(req).then(m => m || caches.match('./offline.html'))));
});
"""
    write("en/sw.js", sw)

    # ---------- sitemap ----------
    urls = [(BASE + "/en/", "1.0"), (BASE + "/en/categories.html", "0.8")]
    for k in CATS:
        if any(i["c"] == k for i in items):
            urls.append((BASE + "/en/cat/%s.html" % k, "0.8"))
    for it in items:
        urls.append((BASE + "/en/book/%s.html" % it["id"], "0.7"))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, p in urls:
        sm.append("<url><loc>%s</loc><changefreq>weekly</changefreq><priority>%s</priority></url>" % (u, p))
    sm.append("</urlset>")
    write("sitemap-en.xml", "\n".join(sm))
    print("en items:", len(items), "pages:", 2 + len([k for k in CATS if any(i['c'] == k for i in items)]) + len(items))


if __name__ == "__main__":
    main()
