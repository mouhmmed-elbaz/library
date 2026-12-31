#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد موقع «مكتبة الباز»: صفحات ثابتة لكل كتاب + خرائط الموقع + PWA."""
import json, os, re, html, shutil, sys, unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "_site")
BASE_URL = "https://mouhmmed-elbaz.github.io/library"
SITE = "مكتبة الباز"
VERIFY = ""

CAT_INTRO = {
 "quran": "كتب التفسير وعلوم القرآن: تفاسير كاملة مثل تفسير الطبري والزمخشري والمراغي والمنار، وكتب في التجويد وأسباب النزول وعلوم القرآن.",
 "hadith": "الحديث النبوي وعلومه: الصحيحان وشروحهما، والسنن والمسانيد، وكتب مصطلح الحديث ودراسة الأسانيد.",
 "fiqh": "الفقه الإسلامي بمذاهبه: كتب الشافعية والمالكية والحنفية والحنابلة، وكتب الفتاوى والأحكام العملية.",
 "usul": "أصول الفقه: كيف يُستنبط الحكم من النص، مع أمهات الكتب مثل الموافقات والمستصفى وشرح المنار.",
 "aqida": "العقيدة والتوحيد: كتب أسماء الله وصفاته، وشرح العقائد السنية، والمذاهب الكلامية.",
 "sira": "السيرة النبوية: سيرة النبي ﷺ والغزوات والشمائل والهجرة، وكتب الصحابة والخلفاء.",
 "history": "التاريخ والحضارة: تواريخ الأمم والدول الإسلامية، ومقدمة ابن خلدون، وقصة الحضارة، وتاريخ مصر والشام والمغرب.",
 "adab": "الأدب والشعر العربي: الجاحظ وابن المقفع والمنفلوطي والعقاد وطه حسين، ودواوين الشعر من المتنبي إلى شوقي.",
 "lugha": "اللغة العربية: النحو والصرف والبلاغة، ومعاجم العربية الكبرى، وكتب التصحيح اللغوي.",
 "falsafa": "الفلسفة والمنطق: ابن سينا والفارابي وابن رشد والغزالي، وتاريخ الفلسفة الإسلامية والغربية.",
 "tarajim": "التراجم والسير: طبقات العلماء والأعلام، ووفيات الأعيان، ومعاجم الأعلام والأنساب.",
 "jughrafia": "الجغرافيا والرحلات: رحلات ابن بطوطة وابن جبير، ومعجم البلدان، ووصف الأمصار والبلدان.",
 "iqtisad": "الاقتصاد والمحاسبة: مبادئ الاقتصاد، والمحاسبة المالية، والبنوك والمعاملات المالية.",
 "uloom": "العلوم والطب: الطب العربي القديم، وعلم النفس، وتاريخ العلوم، والرياضيات والفلك.",
 "mawsoat": "الموسوعات ودوائر المعارف: أعمال موسوعية عربية وأجنبية مترجمة تغطي المعرفة العامة والعلوم والآداب.",
 "makhtutat": "المخطوطات وفهارسها: دراسات في علم المخطوط، وفهارس الخزائن، ومعاجم مصطلحات المخطوط العربي.",
}

PAL = [["#0e3b2e", "#1d6a4c"], ["#3a2b16", "#7a5c2a"], ["#1b2a4a", "#3c5a8a"], ["#4a1f22", "#8a3b3f"],
       ["#243b2f", "#4f6b4a"], ["#2b2440", "#514472"], ["#123c44", "#2b6b73"], ["#402a1c", "#7d5638"]]


def esc(s):
    return html.escape(str(s or ""), quote=True)


def ar(n):
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def hue(s):
    h = 0
    for ch in str(s):
        h = (h * 31 + ord(ch)) % 9973
    return h % len(PAL)


def jacket(it, cat_name, cls=""):
    p = PAL[hue(it["id"])]
    return ('<span class="jacket %s" style="--c1:%s;--c2:%s"><span class="jt">%s</span>%s%s</span>'
            % (cls, p[0], p[1], esc(it["t"]),
               ('<span class="ja">%s</span>' % esc(it["a"])) if it.get("a") else "",
               ('<span class="jc">%s</span>' % esc(cat_name)) if cat_name else ""))


def mb(x):
    x = float(x or 0)
    return (str(int(round(x))) + " م.ب") if x >= 1 else (str(int(round(x * 1024))) + " ك.ب")


def head(title, desc, canonical, base, extra=""):
    return """<!doctype html>
<html lang="ar" dir="rtl">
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
<meta property="og:locale" content="ar_AR">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#0e3b2e">
<link rel="manifest" href="%smanifest.webmanifest">
<link rel="icon" href="%sicon-192.png">
<link rel="apple-touch-icon" href="%sicon-192.png">
%s<link rel="stylesheet" href="%sstyle.css?v=2">
%s<script data-goatcounter="https://elbaz.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</head>
<body>
""" % (esc(title), esc(desc), esc(canonical), SITE, esc(title), esc(desc), esc(canonical),
       base, base, base, VERIFY, base, extra)


def header(base, active="", lang_href=None):
    def t(key, label, href):
        cur = ' aria-current="page"' if key == active else ""
        return '<a href="%s" data-tab="%s"%s>%s</a>' % (href, key, cur, label)
    LANG = ('<a href="%s" data-tab="lang" hreflang="en" lang="en">English</a>' % lang_href) if lang_href else ""
    return """<header class="site">
  <div class="wrap">
    <div class="hd">
      <a class="logo" href="%sindex.html"><span class="mark">ب</span><span>مكتبة الباز<small>كتب · تلاوات · حكايات</small></span></a>
      <form class="searchbox" action="%sindex.html" method="get" role="search">
        <span class="ico" aria-hidden="true"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></span>
        <input id="q" type="search" name="q" placeholder="ابحث عن كتاب أو مؤلف أو قارئ…" aria-label="بحث في المكتبة">
      </form>
    </div>
    <nav class="tabs" id="tabs">
      %s
      %s
      %s
      %s
      %s
      %s
    </nav>
  </div>
</header>
""" % (base, base,
       t("books", "الكتب", base + "index.html#books"),
       t("recit", "التلاوات", base + "index.html#recitations"),
       t("mushaf", "استمع للقرآن كامل", base + "mushaf.html"),
       t("kids", "حكايات أطفال", base + "index.html#kids"),
       t("docs", "وثائقيات", base + "index.html#docs"),
       LANG)


def FOOTER(base=""):
    return """<footer class="site">
  <div class="wrap">
    <h2>عن المكتبة</h2>
    <p>مكتبة الباز تجمع كتبًا عربية متاحة للقراءة المجانية من <a href="https://archive.org" rel="noopener">أرشيف الإنترنت</a>، وتلاوات من <a href="https://mp3quran.net" rel="noopener">mp3quran</a>، ووثائقيات من قنواتها الأصلية على يوتيوب.</p>
    <p>لا نستضيف ملفات محفوظة الحقوق. كل كتاب يعرض مصدره وحالة رخصته، والقراءة والتحميل يتمّان من صفحة المصدر نفسها. إن كان عمل تخصك حقوقه وتريد إزالته، راسلنا ونحذفه فورًا.</p>
    <p class="credit">مكتبة الباز · <a href="%sindex.html">الرئيسية</a> · <a href="%scategories.html">التصنيفات</a> · <a href="%sall.html">كل الكتب</a> · بلا إعلانات وبلا اشتراك</p>
    <p class="credit">مواقع تانية: <a href="https://mohamed-elbaz-accountant.netlify.app/">محمد الباز · محاسب</a> · <a href="https://mouhmmed-elbaz.github.io/hesabat/">حاسبات مالية</a> · <a href="https://mouhmmed-elbaz.github.io/tools/">أدوات مجانية</a> · <a href="https://mouhmmed-elbaz.github.io/cinema/">سينما الباز</a></p>
  </div>
</footer>
<script>
if ('serviceWorker' in navigator) { window.addEventListener('load', function(){ navigator.serviceWorker.register('%ssw.js').catch(function(){}); }); }
</script>
</body>
</html>
""" % (base, base, base, base)


def short_desc(it, cat_name):
    d = (it.get("d") or "").strip()
    if len(d) > 30:
        d = re.sub(r"\s+", " ", d)
        return d[:155].rsplit(" ", 1)[0] + ("…" if len(d) > 155 else "")
    bits = ["كتاب «%s»" % it["t"]]
    if it.get("a"):
        bits.append("لـ" + it["a"])
    bits.append("من قسم " + cat_name)
    if it.get("p"):
        bits.append("%s صفحة" % it["p"])
    return " — ".join(bits) + ". اقرأه أو حمّله مجانًا من مكتبة الباز، والمصدر أرشيف الإنترنت."


def long_desc(it, cat_name):
    d = (it.get("d") or "").strip()
    if len(d) > 30:
        return re.sub(r"\s+", " ", d)
    parts = ["«%s»" % it["t"]]
    if it.get("a"):
        parts.append("من تأليف %s" % it["a"])
    parts.append("كتاب من قسم %s في مكتبة الباز" % cat_name)
    if it.get("p"):
        parts.append("يقع في %s صفحة" % ar(it["p"]))
    txt = "، ".join(parts) + ". "
    txt += "الكتاب متاح للقراءة أونلاين وللتحميل بصيغة PDF من أرشيف الإنترنت، مع بيان المصدر وحالة الرخصة في صفحة الكتاب."
    return txt


def jsonld(obj):
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(obj, ensure_ascii=False)


def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    global VERIFY
    vf = os.path.join(ROOT, "google-verification.txt")
    if os.path.exists(vf):
        code = open(vf, encoding="utf-8").read().strip()
        if code:
            VERIFY = '<meta name="google-site-verification" content="%s">\n' % esc(code)
    cat = json.load(open(os.path.join(ROOT, "data", "catalog.json"), encoding="utf-8"))
    det = json.load(open(os.path.join(ROOT, "data", "details.json"), encoding="utf-8"))
    en_ids = set()
    _ef = os.path.join(ROOT, "data", "en_books.json")
    if os.path.exists(_ef):
        en_ids = set(json.load(open(_ef, encoding="utf-8")).keys())
    cats = cat["cats"]
    books, kids, docs, reciters = cat["books"], cat["kids"], cat["docs"], cat["reciters"]
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    # ---- assets ----
    for f in ["icon-192.png", "icon-512.png"]:
        shutil.copy(os.path.join(ROOT, f), os.path.join(OUT, f))
    for f in ["style.css", "app.js", "catalog.json", "details.json", "mushaf.html", "reader.html"]:
        src = os.path.join(ROOT, f) if f not in ("catalog.json", "details.json") else os.path.join(ROOT, "data", f)
        shutil.copy(src, os.path.join(OUT, f))

    urls = []

    # ---- item pages ----
    def item_page(it, kind, cat_key=None):
        cat_name = cats.get(cat_key or it.get("c", ""), "")
        if kind == "doc":
            return doc_page(it)
        d = det.get(it["id"], {})
        title = "%s — %s | %s" % (it["t"], it["a"] or cat_name, SITE)
        desc = short_desc(dict(it, d=d.get("d")), cat_name)
        slug = ("book/" if kind == "book" else "kid/") + it["id"] + ".html"
        url = "%s/%s" % (BASE_URL, slug)
        pdf = "https://archive.org/download/%s/%s" % (it["id"], d.get("pf", ""))
        src = "https://archive.org/details/%s" % it["id"]
        read = "../reader.html?id=%s&t=%s&pdf=%s" % (it["id"], it["t"], pdf)
        meta = []
        if it.get("p"):
            meta.append(ar(it["p"]) + " صفحة")
        if it.get("mb"):
            meta.append(mb(it["mb"]))
        if it.get("y"):
            meta.append("سنة " + ar(it["y"]))
        meta.append(cat_name)
        ld = {
            "@context": "https://schema.org", "@type": "Book", "name": it["t"],
            "inLanguage": "ar", "url": url, "description": long_desc(dict(it, d=d.get("d")), cat_name),
            "bookFormat": "https://schema.org/EBook", "isAccessibleForFree": True,
            "publisher": {"@type": "Organization", "name": "أرشيف الإنترنت", "url": "https://archive.org"},
            "potentialAction": {"@type": "ReadAction", "target": url},
            "mainEntityOfPage": url,
        }
        if it.get("a"):
            ld["author"] = {"@type": "Person", "name": it["a"]}
        if it.get("p"):
            ld["numberOfPages"] = it["p"]
        if it.get("y"):
            ld["datePublished"] = it["y"]
        rel = [x for x in (books if kind == "book" else kids) if x.get("c") == it.get("c") and x["id"] != it["id"]][:6]
        relhtml = ""
        if rel:
            relhtml = '<div class="shead"><h2>كتب أخرى في %s</h2></div><div class="grid">%s</div>' % (
                esc(cat_name), "".join(
                    '<article class="card"><a class="cover" href="%s.html">%s</a><div class="body"><h3><a href="%s.html">%s</a></h3>%s</div></article>'
                    % (x["id"], jacket(x, cat_name), x["id"], esc(x["t"]),
                       ('<p class="by">%s</p>' % esc(x["a"])) if x.get("a") else "") for x in rel))
        _en = ("../en/book/%s.html" % it["id"]) if it["id"] in en_ids else None
        body = header("../", "", _en) + """<main class="wrap">
<div class="detail">
  <div><div class="bigcover jacket-wrap">%s</div></div>
  <div>
    <h1>%s</h1>
    %s
    <div class="meta">%s</div>
    <div class="acts">
      <a class="btn" href="%s">اقرأ الآن</a>
      <a class="btn alt" href="%s" rel="noopener">تحميل PDF</a>
      <a class="btn alt" href="%s" rel="noopener">صفحة المصدر</a>
    </div>
    <div class="panel"><h2>نبذة</h2><p>%s</p></div>
    <div class="panel src"><h2>المصدر والرخصة</h2>
      <p>المصدر: أرشيف الإنترنت (archive.org) — <a href="%s" rel="noopener">صفحة الكتاب</a></p>
      <p>الرخصة: %s%s</p>
      %s
      <p class="note">نحن لا نستضيف ملفات الكتب؛ القراءة والتحميل من أرشيف الإنترنت مباشرة. راجع صفحة المصدر قبل أي استخدام تجاري.</p>
    </div>
  </div>
</div>
%s
</main>
""" % (jacket(it, cat_name, "lg"), esc(it["t"]),
       ('<p class="sub">%s</p>' % esc(it["a"])) if it.get("a") else "",
       "".join("<span>%s</span>" % esc(m) for m in meta), esc(read), esc(pdf), esc(src),
       esc(long_desc(dict(it, d=d.get("d")), cat_name)), esc(src),
       esc(it.get("li", "")), (' — <a href="%s" rel="noopener">تفاصيل الرخصة</a>' % esc(d["u"])) if d.get("u") else "",
       ('<p>ملاحظة الحقوق كما وردت في المصدر: %s</p>' % esc(d.get("r"))) if d.get("r") else "",
       relhtml) + FOOTER("../")
        _hl = ('<link rel="alternate" hreflang="en" href="%s/en/book/%s.html">\n' % (BASE_URL, it["id"])) if it["id"] in en_ids else ""
        page = head(title, desc, url, "../", _hl +
                    jsonld(ld) + jsonld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": BASE_URL + "/"},
                        {"@type": "ListItem", "position": 2, "name": cat_name, "item": "%s/cat/%s.html" % (BASE_URL, it.get("c", ""))},
                        {"@type": "ListItem", "position": 3, "name": it["t"], "item": url}]})) + body
        write(slug, page)
        urls.append((url, "0.7"))

    def doc_page(d):
        title = "%s — وثائقي | %s" % (d["t"], SITE)
        desc = ("وثائقي «%s» من قناة %s. شاهده مباشرة داخل مكتبة الباز، مع رابط المصدر الأصلي على يوتيوب."
                % (d["t"], d["ch"]))[:160]
        url = "%s/doc/%s.html" % (BASE_URL, d["yt"])
        ld = {"@context": "https://schema.org", "@type": "VideoObject", "name": d["t"],
              "description": desc, "url": url, "inLanguage": "ar",
              "thumbnailUrl": "https://i.ytimg.com/vi/%s/hqdefault.jpg" % d["yt"],
              "embedUrl": "https://www.youtube-nocookie.com/embed/%s" % d["yt"],
              "publisher": {"@type": "Organization", "name": d["ch"]},
              "isFamilyFriendly": True}
        body = header("../") + """<main class="wrap">
<div class="detail">
  <div><div class="bigcover" style="aspect-ratio:16/9;max-width:none"><iframe style="width:100%%;height:100%%;border:0" src="https://www.youtube-nocookie.com/embed/%s" title="%s" allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture" allowfullscreen loading="lazy"></iframe></div></div>
  <div><h1>%s</h1><p class="sub">%s</p>
    <div class="meta"><span>وثائقي</span><span>مشاهدة مباشرة</span></div>
    <div class="acts"><a class="btn alt" href="https://www.youtube.com/watch?v=%s" rel="noopener">المشاهدة على يوتيوب</a></div>
    <div class="panel src"><h2>المصدر</h2><p>القناة: %s على يوتيوب. يُشاهد الفيلم من مصدره الأصلي ولا نستضيفه.</p></div>
  </div>
</div>
</main>
""" % (esc(d["yt"]), esc(d["t"]), esc(d["t"]), esc(d["ch"]), esc(d["yt"]), esc(d["ch"])) + FOOTER("../")
        write("doc/%s.html" % d["yt"], head(title, desc, url, "../", jsonld(ld)) + body)
        urls.append((url, "0.6"))

    for b in books:
        item_page(b, "book")
    for k in kids:
        item_page(k, "kid")
    for d in docs:
        doc_page(d)

    # ---- category pages ----
    cat_cards = []
    for key, name in cats.items():
        items = [b for b in books if b.get("c") == key]
        intro = CAT_INTRO.get(key, "")
        title = "%s — %s كتابًا مجانيًا | %s" % (name, ar(len(items)), SITE)
        desc = ("%s في مكتبة الباز: %s كتابًا للقراءة والتحميل مجانًا من أرشيف الإنترنت، مع بيان المصدر والرخصة."
                % (name, ar(len(items))))[:160]
        url = "%s/cat/%s.html" % (BASE_URL, key)
        cards = "".join(
            '<article class="card"><a class="cover" href="../book/%s.html">%s</a><div class="body"><h3><a href="../book/%s.html">%s</a></h3>%s</div></article>'
            % (x["id"], jacket(x, ""), x["id"], esc(x["t"]),
               ('<p class="by">%s</p>' % esc(x["a"])) if x.get("a") else "") for x in items)
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": name, "url": url,
              "description": desc, "inLanguage": "ar",
              "mainEntity": {"@type": "ItemList", "numberOfItems": len(items),
                             "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": "%s/book/%s.html" % (BASE_URL, x["id"]), "name": x["t"]} for i, x in enumerate(items[:40])]}}
        _encat = ("../en/cat/%s.html" % key) if any(x["id"] in en_ids for x in items) else None
        _hlc = ('<link rel="alternate" hreflang="en" href="%s/en/cat/%s.html">\n' % (BASE_URL, key)) if _encat else ""
        body = header("../", "books", _encat) + """<main class="wrap">
<div class="shead"><h2>%s</h2><span class="cnt">%s كتابًا</span></div>
<p class="note">%s</p>
<div class="grid">%s</div>
</main>
""" % (esc(name), ar(len(items)), esc(intro), cards) + FOOTER("../")
        write("cat/%s.html" % key, head(title, desc, url, "../", _hlc + jsonld(ld)) + body)
        urls.append((url, "0.8"))
        cat_cards.append('<article class="card"><div class="body" style="padding:16px"><h3 style="font-size:17px"><a href="cat/%s.html">%s</a></h3><p class="by">%s كتابًا</p><p class="mt">%s</p></div></article>'
                         % (key, esc(name), ar(len(items)), esc(intro[:110] + "…")))

    # ---- categories index ----
    curl = BASE_URL + "/categories.html"
    write("categories.html", head("كل التصنيفات — %s كتابًا في %s تصنيفًا | %s" % (ar(len(books)), ar(len(cats)), SITE),
                                  "تصفّح كل تصنيفات مكتبة الباز: القرآن والتفسير، الحديث، الفقه، التاريخ، الأدب، اللغة، الفلسفة، الموسوعات وغيرها.",
                                  curl, "", '<link rel="alternate" hreflang="en" href="%s/en/categories.html">\n' % BASE_URL + jsonld({"@context": "https://schema.org", "@type": "CollectionPage", "name": "تصنيفات مكتبة الباز", "url": curl})) +
          header("", "", "en/categories.html") + '<main class="wrap"><div class="shead"><h2>كل التصنيفات</h2><span class="cnt">%s كتابًا</span></div><div class="grid">%s</div></main>' % (ar(len(books)), "".join(cat_cards)) + FOOTER(""))
    urls.append((curl, "0.9"))

    # ---- كل الكتب: فهرس HTML ثابت (مسار زحف لمحركات البحث) ----
    aurl = BASE_URL + "/all.html"
    secs = []
    for key, name in cats.items():
        items = [b for b in books if b.get("c") == key]
        if not items:
            continue
        lis = "".join(
            '<li><a href="book/%s.html">%s</a>%s</li>'
            % (x["id"], esc(x["t"]), (' <span class="by">— %s</span>' % esc(x["a"])) if x.get("a") else "")
            for x in items)
        secs.append('<section id="%s"><h2><a href="cat/%s.html">%s</a> <span class="cnt">%s كتابًا</span></h2>'
                    '<ul style="list-style:none;padding:0;margin:0 0 22px;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:6px 18px">%s</ul></section>'
                    % (key, key, esc(name), ar(len(items)), lis))
    if kids:
        klis = "".join('<li><a href="kid/%s.html">%s</a></li>' % (x["id"], esc(x["t"])) for x in kids)
        secs.append('<section id="kids"><h2>حكايات أطفال <span class="cnt">%s</span></h2>'
                    '<ul style="list-style:none;padding:0;margin:0 0 22px;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:6px 18px">%s</ul></section>'
                    % (ar(len(kids)), klis))
    if docs:
        dlis = "".join('<li><a href="doc/%s.html">%s</a></li>' % (x["yt"], esc(x["t"])) for x in docs)
        secs.append('<section id="docs"><h2>وثائقيات <span class="cnt">%s</span></h2>'
                    '<ul style="list-style:none;padding:0;margin:0 0 22px;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:6px 18px">%s</ul></section>'
                    % (ar(len(docs)), dlis))
    nav = " ".join('<a class="btn alt" href="#%s">%s</a>' % (key, esc(name)) for key, name in cats.items())
    adesc = ("فهرس كل كتب مكتبة الباز (%s كتابًا) مقسّمة على %s تصنيفًا، مع لينك مباشر لكل كتاب للقراءة والتحميل من أرشيف الإنترنت."
             % (ar(len(books)), ar(len(cats))))
    write("all.html", head("كل الكتب — فهرس %s كتابًا في مكتبة الباز" % ar(len(books)), adesc, aurl, "",
                           jsonld({"@context": "https://schema.org", "@type": "CollectionPage",
                                   "name": "كل كتب مكتبة الباز", "url": aurl, "inLanguage": "ar",
                                   "description": adesc})) +
          header("", "books") +
          '<main class="wrap"><div class="shead"><h2>كل الكتب</h2><span class="cnt">%s كتابًا</span></div>'
          '<p class="note">%s</p><div class="acts" style="margin:10px 0 16px;flex-wrap:wrap">%s</div>%s</main>'
          % (ar(len(books)), esc(adesc), nav, "".join(secs)) + FOOTER(""))
    urls.append((aurl, "0.9"))

    # ---- home ----
    home = open(os.path.join(ROOT, "index_template.html"), encoding="utf-8").read()
    home = home.replace("<!--HEAD-->", head(
        "مكتبة الباز — %s كتابًا عربيًا مجانيًا وتلاوات وحكايات أطفال" % ar(len(books)),
        "مكتبة عربية مجانية: %s كتابًا في %s تصنيفًا تُقرأ من أرشيف الإنترنت، %s قارئًا للقرآن، %s حكاية أطفال، و%s وثائقيًا. بلا إعلانات وبلا اشتراك."
        % (ar(len(books)), ar(len(cats)), ar(len(reciters)), ar(len(kids)), ar(len(docs))),
        BASE_URL + "/", "",
        '<link rel="alternate" hreflang="en" href="%s/en/">\n' % BASE_URL +
        jsonld({"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE_URL + "/", "inLanguage": "ar",
                "description": "مكتبة عربية مجانية للكتب والتلاوات وحكايات الأطفال."})))
    home = home.replace("<!--BODY-->", header("", "books", "en/index.html"))
    write("index.html", home)
    urls.append((BASE_URL + "/", "1.0"))
    urls.append((BASE_URL + "/mushaf.html", "0.7"))

    # ---- offline ----
    write("offline.html", head("لا يوجد اتصال — مكتبة الباز", "الصفحة غير متاحة دون اتصال.", BASE_URL + "/offline.html", "",
                               "") + header("") +
          '<main class="wrap"><p class="empty">لا يوجد اتصال بالإنترنت الآن.<br>الصفحات اللي زرتها قبل كده متاحة من غير نت.</p><p class="empty"><a class="btn" href="index.html">رجوع للمكتبة</a></p></main>' + FOOTER(""))

    # ---- manifest + sw + robots + sitemap ----
    manifest = {
        "name": "مكتبة الباز", "short_name": "المكتبة", "lang": "ar", "dir": "rtl",
        "start_url": "./index.html", "scope": "./", "display": "standalone",
        "background_color": "#f7f4ec", "theme_color": "#0e3b2e",
        "description": "مكتبة عربية مجانية: كتب وتراث وتلاوات وحكايات أطفال.",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    write("manifest.webmanifest", json.dumps(manifest, ensure_ascii=False, indent=1))

    sw = """/* مكتبة الباز — service worker */
const V = 'lbaz-v4';
const SHELL = ['./', './index.html', './style.css', './app.js', './categories.html', './mushaf.html',
  './offline.html', './manifest.webmanifest', './icon-192.png', './icon-512.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(V).then(c => Promise.all(SHELL.map(u => c.add(u).catch(() => null)))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(r => { const cp = r.clone(); caches.open(V).then(c => c.put(req, cp)); return r; })
      .catch(() => caches.match(req).then(m => m || caches.match('./offline.html'))));
    return;
  }
  e.respondWith(caches.match(req).then(m => {
    const net = fetch(req).then(r => { const cp = r.clone(); caches.open(V).then(c => c.put(req, cp)); return r; }).catch(() => m);
    return m || net;
  }));
});
"""
    write("sw.js", sw)
    write("robots.txt", "User-agent: *\nAllow: /\nDisallow: /library/reader.html\nDisallow: /library/item.html\n\nSitemap: %s/sitemap.xml\nSitemap: %s/sitemap-en.xml\n" % (BASE_URL, BASE_URL))
    today = "2026-12-20"
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, pr in urls:
        sm.append("<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq><priority>%s</priority></url>" % (esc(u), today, pr))
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm))
    print("pages:", len(urls), "books:", len(books), "kids:", len(kids), "docs:", len(docs))


if __name__ == "__main__":
    main()
