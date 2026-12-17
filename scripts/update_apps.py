"""App Store'daki geliştirici hesabına yeni çıkan uygulamaları portfolyo sayfasına ekler.

Apple'ın herkese açık iTunes Lookup listesini okur. Sayfada olmayan bir iOS
uygulaması bulursa adını, kısa açıklamasını, kategorisini, fiyatını ve simgesini
index.html içindeki listeye ekler. Var olan kayıtlara (Google Play uygulaması
dahil) dokunmaz. Astroloji uygulamaları sayfada hep en üstte gösterilir.
"""
import json, os, re, sys, urllib.request

ARTIST_ID = "6829429715"  # App Store geliştirici sayfası: esra tahtali
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "index.html")
START, END = "/*APPS_START*/", "/*APPS_END*/"

GENRES = {6014: ("Oyun", "oyun"), 6016: ("Eğlence", "oyun"), 6005: ("Sosyal Ağ", "sosyal"),
          6012: ("Yaşam Tarzı", "yasam"), 6013: ("Sağlık ve Fitness", "yasam"),
          6007: ("Verimlilik", "yasam"), 6017: ("Eğitim", "yasam"), 6002: ("Araçlar", "yasam"),
          6024: ("Alışveriş", "yasam"), 6011: ("Müzik", "oyun"), 6008: ("Fotoğraf ve Video", "yasam")}
GAME_SUB = {"7015": "Simülasyon", "7014": "Rol Yapma", "7017": "Strateji", "7012": "Bulmaca",
            "7019": "Kelime", "7003": "Arcade", "7009": "Aile", "7001": "Aksiyon", "7002": "Macera"}
BGS = ["linear-gradient(150deg,#5c6bc0,#1a237e)", "linear-gradient(150deg,#ab47bc,#4a148c)",
       "linear-gradient(150deg,#26a69a,#004d40)", "linear-gradient(150deg,#ef5350,#7f0000)"]
ASTRO = re.compile(r"astroloj|astrolog|burç|burc|horoscope|zodiac|doğum haritası|müneccim|muneccim|zayiçe|zayiche|yıldızname|astrologer", re.I)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "portfolyo-updater"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def lookup(country):
    url = (f"https://itunes.apple.com/lookup?id={ARTIST_ID}&entity=software"
           f"&country={country}&lang=tr_tr&limit=200")
    data = json.loads(get(url))
    return [x for x in data.get("results", []) if x.get("wrapperType") == "software"]


def slug(name, taken):
    t = name.lower().translate(str.maketrans("çğıöşüâî", "cgiosuai"))
    t = re.sub(r"[^a-z0-9]+", "-", t.split(":")[0]).strip("-")[:20].strip("-") or "app"
    s, i = t, 2
    while s in taken:
        s, i = f"{t}-{i}", i + 1
    return s


def clip(text, n):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= n:
        return text
    cut = text[:n]
    dot = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    if dot > n * 0.5:
        return cut[:dot + 1]
    return cut[:cut.rfind(" ")].rstrip(",;:") + "…"


BULLET = re.compile(r"^\s*(?:[•\-\*–—▸►▪✦✓✔→◆●·]|\d{1,2}[.)])\s*")


def steps(desc):
    """Mağaza açıklamasından 3-4 kısa "Nasıl kullanılır?" maddesi çıkarır."""
    lines = [l.strip() for l in desc.splitlines() if l.strip()]
    items = [clip(BULLET.sub("", l), 140) for l in lines if BULLET.match(l)]
    if len(items) < 3:
        paras = [p for p in re.split(r"\n\s*\n", desc) if p.strip()][1:]
        for p in paras:
            sent = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", p).strip())[0]
            if len(sent) > 15:
                items.append(clip(sent, 140))
    items = [i for i in items if len(i) > 15 and not i.endswith(":")]
    return items[:4] if len(items) >= 2 else []


def main():
    html = open(PAGE, encoding="utf-8").read()
    a, b = html.index(START) + len(START), html.index(END)
    apps = json.loads(html[a:b])
    known = {x.get("tid") for x in apps if x.get("tid")}
    taken = {x["id"] for x in apps}

    found = {}
    for country in ("tr", "us"):
        try:
            for x in lookup(country):
                found.setdefault(x["trackId"], x)
        except Exception as e:  # bir mağaza okunamazsa diğeriyle devam et
            print(f"{country} listesi okunamadı: {e}", file=sys.stderr)
    if not found:
        sys.exit("Apple listesi okunamadı, hiçbir şey değişmedi.")
    print(f"Apple listesinde {len(found)} uygulama var.")

    added = []
    for tid, x in sorted(found.items(), key=lambda kv: kv[1].get("releaseDate", "")):
        if tid in known:
            continue
        name = x.get("trackName", "").strip()
        desc = x.get("description", "")
        paras = [p for p in re.split(r"\n\s*\n", desc) if p.strip()]
        first = paras[0] if paras else desc
        gid = x.get("primaryGenreId")
        label, group = GENRES.get(gid, (x.get("primaryGenreName", "Uygulama"), "yasam"))
        if gid == 6014:
            sub = next((GAME_SUB[g] for g in x.get("genreIds", []) if g in GAME_SUB), None)
            label = sub or label
        top = bool(ASTRO.search(name + " " + first))
        app_id = slug(name, taken)
        taken.add(app_id)
        img = f"icons/{app_id}.png"
        art = x.get("artworkUrl512") or x.get("artworkUrl100", "")
        try:
            small = re.sub(r"/\d+x\d+bb\.\w+$", "/256x256bb.png", art)
            data = get(small)
        except Exception:
            data = get(art)
            img = f"icons/{app_id}.jpg"
        with open(os.path.join(ROOT, img), "wb") as f:
            f.write(data)
        price = x.get("formattedPrice") or ("Ücretsiz" if not x.get("price") else "")
        apps.append({
            "id": app_id, "n": name, "s": clip(first.split("\n")[0], 70),
            "c": label, "g": "astro" if top else group, "p": "ios", "ic": "wheel",
            "bg": BGS[len(apps) % len(BGS)], "d": clip(first, 220),
            "m": [price] if price else [],
            "u": x.get("trackViewUrl", "").split("?")[0], "tid": tid,
            "top": top, "img": img, "h": steps(desc),
        })
        added.append(name)

    if not added:
        print("Yeni uygulama yok.")
        return
    body = "[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in apps) + "\n]"
    html = html[:a] + body + html[b:]
    counts = {"all": len(apps), "ios": sum(x["p"] == "ios" for x in apps),
              "and": sum(x["p"] == "android" for x in apps)}
    for k, v in counts.items():  # JS çalışmadan görünen sayılar
        html = re.sub(r'(id="n-%s">)\d+(<)' % k, r"\g<1>%d\g<2>" % v, html)
    open(PAGE, "w", encoding="utf-8").write(html)
    print("Eklendi: " + ", ".join(added))


if __name__ == "__main__":
    main()
