"""apps.json içindeki listeden siteyi üretir.

Ürettikleri: index.html, her uygulama için <slug>/index.html ve sitemap.xml.
Bu dosyaları elle değiştirme; metinleri apps.json'da, düzeni burada değiştir ve
    python3 scripts/build_pages.py
komutunu çalıştır. Liste değişmediyse çıktı da değişmez.

apps.json alanları: id, slug (sayfa adresi), n (ad), s (alt başlık), c (kategori),
g (süzgeç grubu), p (ios/android), bg, img, d (kart açıklaması), h (kullanım adımları),
m (fiyat ve notlar), u (mağaza), ios (varsa ek App Store bağlantısı), top (en üstte),
mod (son değişiklik günü). İsteğe bağlı: title ve md (Google'daki başlık ve tanıtım),
b (sayfadaki paragraflar), f (özellik listesi).
"""
import html, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://esratht.github.io/portfolyo/"
IOS_DEV = "https://apps.apple.com/tr/developer/esra-tahtali/id6829429715"
AND_DEV = "https://play.google.com/store/apps/dev?id=4773794811131025127"
FONTS = ("https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Manrope:wght@400;600;700"
         "&family=Cinzel:wght@500;700&family=Inter:wght@400;600;700&family=Fredoka:wght@500;600;700&display=swap")
TITLE = "Esra Tahtalı | Esrarlı Astroloji ve diğer uygulamalar"
DESC = ("Esra Tahtalı'nın iPhone ve Android uygulamaları: Esrarlı Astroloji, Esrarlı Akademi, Müneccim Ol, "
        "Sesli Tespih, Esma Taşı ve diğerleri, mağaza bağlantılarıyla.")
FILTERS = [("all", "Tümü"), ("astro", "Astroloji"), ("oyun", "Oyun ve eğlence"),
           ("manevi", "Manevi"), ("sosyal", "Sosyal"), ("yasam", "Yaşam")]
CATS = {"oyun": "GameApplication", "sosyal": "SocialNetworkingApplication"}
PHONE = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="2" width="12" height="20" rx="3" '
         'fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="18.5" r="1.2"/></svg>')
PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 3l14 9-14 9z"/></svg>'


def e(t):
    return html.escape(str(t), quote=True)


def short(n):
    for c in ":–":
        n = n.split(c)[0]
    return n.strip()


def slug(a):
    return a.get("slug") or a["id"]


def platform(a):
    return "iPhone" if a["p"] == "ios" else "iPhone ve Android" if a.get("ios") else "Android"


def cut(t, n):
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:.") + "…"


def stores(a):
    out = []
    if a.get("ios"):
        out.append((a["ios"], "App Store'da aç"))
    out.append((a["u"], "App Store'da aç" if a["p"] == "ios" else "Google Play'de aç"))
    return out


def icon(a, up="", alt=""):
    return f'<img src="{up}{e(a["img"])}" alt="{e(alt)}" width="128" height="128">'


def ld(obj):
    return ('<script type="application/ld+json">'
            + json.dumps({"@context": "https://schema.org", **obj}, ensure_ascii=False).replace("<", "\\u003c")
            + "</script>")


def person():
    return {"@type": "Person", "@id": BASE + "#esra", "name": "Esra Tahtalı", "url": BASE,
            "sameAs": [IOS_DEV, AND_DEV]}


def head(title, desc, url, image, up, data):
    return f"""<!DOCTYPE html>
<html lang="tr" data-skin="gece">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="tr_TR">
<meta property="og:site_name" content="Esra Tahtalı">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}icons/esrarli.webp">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{e(FONTS)}" rel="stylesheet">
<link rel="stylesheet" href="{up}style.css">
{data}
</head>
"""


def share_image(a):
    p = f"og/{slug(a)}.jpg"
    return p if os.path.exists(os.path.join(ROOT, p)) else "og/esra-tahtali.jpg"


def card(a, link):
    how = ""
    if a.get("h"):
        how = ('<details class="how"><summary>Nasıl kullanılır?</summary><ol>'
               + "".join(f"<li>{e(x)}</li>" for x in a["h"]) + "</ol></details>\n")
    meta = "".join(f"<span>{e(x)}</span>" for x in [a["c"], *a["m"]])
    btns = "".join(f'<a class="btn" href="{e(u)}">{t}</a>' for u, t in stores(a))
    return f"""<article class="card" id="{e(a['id'])}" data-g="{e(a['g'])}">
<div class="top"><div class="tile" style="background:{e(a['bg'])}">{icon(a)}</div><div><h3><a href="{link(a)}">{e(a['n'])}</a></h3><p class="sub">{e(a['s'])}</p></div></div>
<p class="desc">{e(a['d'])}</p>
{how}<div class="meta"><span><b>{platform(a)}</b></span>{meta}</div>
<div class="btns">{btns}<a class="btn more" href="{link(a)}" aria-label="{e(short(a['n']))} sayfası">Ayrıntılar</a></div>
</article>"""


def home(apps, idx):
    link = lambda a: f"{slug(a)}/{idx}"
    data = ld({"@graph": [
        {"@type": "WebSite", "@id": BASE + "#site", "url": BASE, "name": "Esra Tahtalı",
         "inLanguage": "tr", "publisher": {"@id": BASE + "#esra"}},
        person(),
        {"@type": "ItemList", "name": "Esra Tahtalı'nın uygulamaları", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": a["n"], "url": f"{BASE}{slug(a)}/"}
            for i, a in enumerate(apps, 1)]}]})
    ios = sum(a["p"] == "ios" for a in apps)
    lead_app = next((a for a in apps if a["id"] == "esrarli"), apps[0])
    icons = "".join(
        f'<a class="ic" href="#{e(a["id"])}" data-id="{e(a["id"])}"><i style="background:{e(a["bg"])}">{icon(a)}</i>'
        f'<span>{e(short(a["n"]))}</span></a>' for a in apps[:12])
    chips = "".join(
        f'<button class="chip" type="button" id="f-{k}" data-k="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>'
        for k, t in FILTERS)
    cards = "\n".join(card(a, link) for a in apps)
    return head(TITLE, DESC, BASE, "og/esra-tahtali.jpg", "", data) + f"""<body>
<header class="band hero">
  <div class="wrap">
    <div>
      <h1>Esra Tahtalı'nın uygulamaları</h1>
      <p class="lead">Ben Esra Tahtalı, <a href="{link(lead_app)}">Esrarlı Astroloji</a>'nin geliştiricisiyim. Astrolojiden zikre, interaktif aşk dizilerinden arkadaş widget'larına kadar kendi tasarlayıp yayınladığım iPhone ve Android uygulamaları burada, mağaza bağlantılarıyla.</p>
      <ul class="stats">
        <li><b id="n-all">{len(apps)}</b><span>yayında uygulama</span></li>
        <li><b id="n-ios">{ios}</b><span>App Store'da</span></li>
        <li><b id="n-and">{len(apps) - ios}</b><span>Google Play'de</span></li>
      </ul>
      <div class="btns">
        <a class="btn" href="{IOS_DEV}">{PHONE}<span><small>Tüm iOS uygulamaları</small>App Store sayfam</span></a>
        <a class="btn ghost" href="{AND_DEV}">{PLAY}<span><small>Android uygulamaları</small>Google Play sayfam</span></a>
      </div>
    </div>
    <div class="phone" aria-label="Uygulama simgeleri">
      <div class="screen"><nav class="grid" id="home">{icons}</nav></div>
    </div>
  </div>
</header>

<main class="band">
  <div class="wrap">
    <div class="head">
      <div>
        <h2>Uygulamalar</h2>
        <p>Bir simgeye dokunursan ilgili karta gidersin.</p>
      </div>
      <div class="chips" id="chips" role="group" aria-label="Kategoriye göre süz">{chips}</div>
    </div>
    <div class="cards" id="cards">
{cards}
    </div>
    <p class="note">Bilgiler Aralık 2026'da App Store ve Google Play sayfalarından alındı. Fiyatlar Türkiye mağazasına göredir ve değişebilir.</p>
  </div>
</main>

<section class="band devs">
  <div class="wrap">
    <div>
      <h2>Yeni uygulamalar yolda</h2>
      <p>Yayınladığım her yeni uygulama geliştirici sayfalarımda ilk orada görünür. Takipte kalmak için iki mağaza sayfamı kaydedebilirsin.</p>
    </div>
    <div class="btns">
      <a class="btn" href="{IOS_DEV}">App Store</a>
      <a class="btn" href="{AND_DEV}">Google Play</a>
    </div>
  </div>
</section>

<script>
{{
const chips=document.getElementById('chips'),home=document.getElementById('home');
const cards=[...document.querySelectorAll('.card')];
const filt=k=>{{for(const b of chips.children)b.setAttribute('aria-pressed',b.dataset.k===k);for(const c of cards)c.hidden=!(k==='all'||c.dataset.g===k)}};
chips.addEventListener('click',e=>{{const b=e.target.closest('.chip');if(b)filt(b.dataset.k)}});
home.addEventListener('click',e=>{{const l=e.target.closest('.ic');if(!l)return;e.preventDefault();filt('all');const c=document.getElementById(l.dataset.id);c.scrollIntoView({{block:'center'}});c.classList.remove('hit');void c.offsetWidth;c.classList.add('hit')}});
}}
</script>
</body>
</html>
"""


def app_page(a, apps, idx):
    url = f"{BASE}{slug(a)}/"
    name = short(a["n"])
    title = a.get("title") or f"{cut(a['n'], 40)} | Esra Tahtalı"
    desc = a.get("md") or cut(f"{name}: {a['d']}", 158)
    data = ld({"@graph": [
        {"@type": "MobileApplication", "name": a["n"], "url": url, "description": desc, "inLanguage": "tr",
         "applicationCategory": CATS.get(a["g"], "LifestyleApplication"),
         "operatingSystem": "iOS" if a["p"] == "ios" else "Android",
         "image": BASE + a["img"], "installUrl": a["u"], "author": person()},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Esra Tahtalı", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": name, "item": url}]}]})
    body = "".join(f"<p>{e(x)}</p>" for x in a.get("b") or [a["d"]])
    feats = ""
    if a.get("f"):
        feats = "<section><h2>İçinde neler var?</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in a["f"]) + "</ul></section>"
    how = ""
    if a.get("h"):
        how = "<section><h2>Nasıl kullanılır?</h2><ol>" + "".join(f"<li>{e(x)}</li>" for x in a["h"]) + "</ol></section>"
    btns = "".join(
        f'<a class="btn{"" if i == 0 else " ghost"}" href="{e(u)}">{PHONE if "App Store" in t else PLAY}{t}</a>'
        for i, (u, t) in enumerate(stores(a)))
    others = "".join(
        f'<li><a class="ic" href="../{slug(o)}/{idx}"><i style="background:{e(o["bg"])}">{icon(o, "../")}</i><span>{e(short(o["n"]))}</span></a></li>'
        for o in apps if o is not a)
    root = "../" + idx
    return head(title, desc, url, share_image(a), "../", data) + f"""<body>
<header class="band hero app">
  <div class="wrap">
    <nav class="crumb" aria-label="Sayfa yolu"><a href="{root}">Esra Tahtalı</a> › {e(name)}</nav>
    <div class="apphead">
      <div class="tile" style="background:{e(a['bg'])}">{icon(a, "../", name + " simgesi")}</div>
      <div><h1>{e(a['n'])}</h1><p class="sub">{e(a['s'])}</p></div>
    </div>
    <p class="lead">{e(a['d'])}</p>
    <div class="btns">{btns}</div>
  </div>
</header>

<main class="band">
  <div class="wrap cols">
    <div>
      <section><h2>{e(name)} nedir?</h2>{body}</section>
      {how}
    </div>
    <div>
      {feats}
      <section><h2>Kısaca</h2>
      <dl class="facts"><dt>Telefon</dt><dd>{platform(a)}</dd><dt>Tür</dt><dd>{e(a['c'])}</dd><dt>Mağazada</dt><dd>{"<br>".join(e(x) for x in a["m"])}</dd><dt>Geliştirici</dt><dd><a href="{root}">Esra Tahtalı</a></dd></dl>
      <p class="note">Bilgiler mağaza sayfasından alındı. Fiyatlar Türkiye mağazasına göredir ve değişebilir.</p></section>
    </div>
  </div>
</main>

<section class="band hero app">
  <div class="wrap">
    <h2>Diğer uygulamalarım</h2>
    <ul class="others">{others}</ul>
  </div>
</section>
</body>
</html>
"""


def sitemap(apps):
    rows = [(BASE, max(a["mod"] for a in apps))] + [(f"{BASE}{slug(a)}/", a["mod"]) for a in apps]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in rows) + "</urlset>\n")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def load():
    with open(os.path.join(ROOT, "apps.json"), encoding="utf-8") as f:
        return json.load(f)


def build(out=ROOT, idx=""):
    """idx="index.html" verilirse bağlantılar dosya adıyla yazılır (yerel önizleme için)."""
    apps = sorted(load(), key=lambda a: not a.get("top"))
    write(os.path.join(out, "index.html"), home(apps, idx))
    for a in apps:
        write(os.path.join(out, slug(a), "index.html"), app_page(a, apps, idx))
    write(os.path.join(out, "sitemap.xml"), sitemap(apps))
    print(f"{len(apps)} uygulama sayfası hazır.")


if __name__ == "__main__":
    build(*sys.argv[1:])
