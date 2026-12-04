# -*- coding: utf-8 -*-
"""Lokal buyruq router. Internet va tashqi AI shart emas."""
import re

# (yorliq, alias, qo'shimcha argument, iboralar)
RULES = [
    ("Ishlayotgan jarayonlar", "pc", "running", [
        "nima ishlayapti", "nimalar ishlayapti", "hozir kompyuterda nimalar",
        "ishlayotgan process", "ishlayotgan jarayon", "processlar", "protsesslar", "servislar",
    ]),
    ("Qurilmalar", "pc", "hardware", [
        "protsessor", "videokarta", "operativ xotira", "ona plata", "hardware", "qurilma malumot",
    ]),
    ("O'rnatilgan dasturlar", "pc", "software", [
        "ornatilgan dastur", "dasturlar royxati", "programmalar royxati",
    ]),
    ("Tarmoq", "pc", "network", [
        "lokal ip", "ip manzil", "wifi", "tarmoq holati", "internet holati",
    ]),
    ("Batareya", "pc", "battery", ["batareya", "zaryad holati", "quvvat holati"]),
    ("Disklar", "pc", "storage", ["disk holati", "bosh joy", "xotira joyi"]),
    ("Startup", "pc", "startup", ["startup", "avtomatik ishga", "avto ishga"]),
    ("Kompyuter diagnostikasi", "pc", "", [
        "kompyuterim haqida", "kompyuter haqida", "komp haqida", "kompyuter malumot",
        "tizim malumot", "diagnostika", "pc scanner",
    ]),
    ("Google", "sayt", "gugl", [
        "google och", "googleni och", "google ni och", "gugl och", "guglni och", "google ni och",
    ]),
    ("VS Code", "ilova", "vscode", ["vscode och", "vs code och", "vscode ni och"]),
    ("Bloknot", "ilova", "bloknot", ["bloknot och", "bloknotni och", "notepad och"]),
    ("Chrome", "ilova", "xrom", ["chrome och", "chromeni och", "xrom och", "xromni och"]),
    ("Kalkulyator ilovasi", "ilova", "kalk", [
        "kalkulyatorni och", "kalkulyator ilova", "windows kalkulyator",
    ]),
    ("Vaqt", "soat", None, [
        "soat nechi", "soat nechchi", "vaqt nechi", "hozirgi vaqt", "soatni kursat", "vaqtni kursat", "soat boldi",
    ]),
    ("Sana", "kun", None, [
        "qanday sana", "bugungi sana", "qaysi kun", "bugun qanday kun", "sana nechi", "bugun qanday sana",
    ]),
    ("Ob-havo", "obhavo", None, [
        "obhavo", "ob havo", "havo qanday", "samarqandda havo", "yomgir",
    ]),
    ("Kalkulyator", "calc", None, [
        "kalkulyator kerak", "menga kalkulyator", "hisob kitob", "kalkulyator menyu",
    ]),
    ("Tarjima", "tarjima", None, ["tarjima qil", "tarjimon", "inglizchaga tarjima", "ruschaga tarjima"]),
    ("Valyuta", "valyuta", None, ["valyuta kursi", "dollar kursi", "som kursi", "rubl kursi"]),
    ("Yordam", "yordam", None, ["nima qila olasan", "yordam ber", "komandalar royxati"]),
    ("Salom", "salom", None, ["assalomu alaykum", "salom alaykum"]),
    ("Tozalash", "toza", None, ["ekranni toza", "chatni toza"]),
    ("Son top", "sontop", None, ["son top", "oyin son"]),
    ("Dasturlash", "dastur", None, ["dasturlash nima", "dasturlash tili"]),
    ("Modda", "modda", None, ["konstitutsiya modda", "modda haqida"]),
    ("Modul", "modul", None, ["modul bormi", "modul ornaganmi"]),
]


def norm(s):
    s = str(s).lower().strip()
    for ch in ("’", "‘", "`", "ʻ", "ʼ", "'", "´"):
        s = s.replace(ch, "")
    s = s.replace("o‘", "o").replace("g‘", "g")
    s = re.sub(r"[^0-9a-zа-яё\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _lev(a, b):
    if abs(len(a) - len(b)) > 2:
        return 3
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(cur[-1] + 1, prev[j] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _close(a, b):
    if a == b:
        return True
    if min(len(a), len(b)) < 4 or abs(len(a) - len(b)) > 2:
        return False
    limit = 1 if min(len(a), len(b)) < 6 else 2
    return _lev(a, b) <= limit


def _score(text, phrase):
    if phrase in text:
        return 100 + len(phrase)
    tt, pt = text.split(), phrase.split()
    i = 0
    for p in pt:
        found = False
        while i < len(tt):
            if _close(tt[i], p):
                found = True
                i += 1
                break
            i += 1
        if not found:
            return 0
    return 75 + len(phrase)


def resolve(text):
    n = norm(text)
    if not n:
        return None
    m = re.fullmatch(r"pc(?:\s+(hardware|software|running|network|battery|storage|startup))?(?:\s+(.+))?", n)
    if m and (n == "pc" or n.startswith("pc ")):
        sec = m.group(1) or ""
        rest = (m.group(2) or "").strip()
        return {"cmd": "pc", "arg": (sec + " " + rest).strip(), "label": "Kompyuter diagnostikasi"}
    best = None
    for label, cmd, arg, phrases in RULES:
        for phrase in phrases:
            sc = _score(n, norm(phrase))
            if best is None or sc > best[0]:
                best = (sc, label, cmd, arg)
    if not best or best[0] < 75:
        return None
    return {"cmd": best[2], "arg": best[3], "label": best[1]}
