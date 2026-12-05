"""J.A.R.V.I.S - PyChat.  Ishga tushirish:  python pybot.py
Kerak: pip install requests   (dasturlash.py va moddalar.py shu papkada bo'lsin)
Yangi bo'limlar shu papkada: smartcalc.py, tarjimon.py, pcscan.py, intents.py"""
import tkinter as tk
import math, random, os, sys, re, subprocess, webbrowser, threading, inspect, importlib.util, socket
from collections import deque
from datetime import datetime
from smartcalc import CalcError, evaluate, looks_like_math
from intents import resolve
from pcscan import scan

BG, NEON, MID, DIM, ICE = "#02080e", "#00e5ff", "#0891b2", "#0b3c4d", "#e8fdff"
W, H, RX, RY = 380, 680, 190, 185
GLYPH = "01#@$%<>/|ABCDEF"
KUNLAR = ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"]
EXIT = {"q", "quit", "exit", "chiqish", "to'xta", "tuxta", "stop"}

WMO = {0: "Ochiq osmon", 1: "Asosan ochiq", 2: "Qisman bulutli", 3: "Qalin bulutli", 45: "Tuman", 48: "Quyuq tuman",
       51: "Mayda yomg'ir", 53: "Mayda yomg'ir", 55: "Kuchli mayda yomg'ir", 61: "Yengil yomg'ir",
       63: "O'rtacha yomg'ir", 65: "Kuchli yomg'ir", 71: "Yengil qor", 73: "Qor", 75: "Kuchli qor",
       80: "Jala yomg'ir", 81: "Jala yomg'ir", 82: "Kuchli jala", 95: "Momaqaldiroq", 96: "Momaqaldiroq, do'l",
       99: "Momaqaldiroq, do'l"}
YRDM = {"/yordam": "Yordam Komandalari", "/soat": "Vaqtni Ko'rish", "/kun": "Hozirgi Oy, Kun, Yilni Ko'rish",
        "/Dastur": "Dasturlash Bo'yicha Ma'lumot Olish", "/Modda": "O'zbekiston Moddalari haqida Ma'lumot Olish",
        "/obhavo": "Ob-Havo ni Ko'rish", "/Toza": "Ekranni Tozalash",
        "/Calc": "Kalkulyator", "/Valyuta": "Pul Valyutasini Ko'rish", "/Sontop": "Son Topish O'yini",
        "/Modul": "Modul Borligini Tekshirish", "/Modulins": "Modul O'rnatish",
        "/Mdlp": "Modul O'rnatilgan Yoki Yo'qligini (Versiya) Tekshirish", "/Ilova": "Ilova ochish",
        "/Sayt": "Sayt ochish", "/pc": "Kompyuter diagnostikasi", "/hisob": "Ifodani hisoblash", 
        "/tarjima": "Matn Tarjima Qilish(OFFLINE)", "/calendar": "Kalendar Ko'rish", "/gt": "Google Translate(ONLINE)"}
TIPS = ("Maslahat:\n"
        "- Oddiy gap ham yozing: «soat nechi?», «bugun qanday sana?», «kompyuterim haqida ma'lumot ber».\n"
        "- PC Scanner faqat o'qiydi: dastur o'chirmaydi, servisni to'xtatmaydi, sozlamani o'zgartirmaydi.\n"
        "- Tarjima uchun internet kerak. API kaliti so'ralmaydi.\n"
        "- Hisobni to'g'ridan yozing: 25 * 18, sqrt 144, sin 30, 120 ning 15 foizi.\n"
        "- Modul o'rnatishdan oldin tasdiq so'raladi. Tasdiqsiz hech narsa o'rnatilmaydi.\n"
        "- USB da olib yurish mumkin. Tashqi kutubxona majburiy emas, requests faqat ob-havo va valyuta uchun.")
ilovalar = {"vscode": "code", "bloknot": "notepad", "xrom": "chrome", "kalk": "calc"}
saytlar = {"gugl": "https://google.com", "viki": "https://uz.wikipedia.org/wiki/Bosh_Sahifa"}
GAPLAR = ["Salom! Sizga qanday yordam bera olaman?", "Assalomu alaykum! Bugun sizga nimada ko'maklashay?",
          "Salom! Sizni yana ko'rib turganimdan xursandman.", "Hey! Qanday masalada yordam kerak?",
          "Salom! Marhamat, savolingizni bemalol bering.", "Assalomu alaykum! Siz bilan suhbatlashishga tayyorman.",
          "Salom! Bugun qanday yangi g'oyalar ustida ishlaymiz?", "Xush kelibsiz! Sizga yordam berishdan mamnunman.",
          "Salom! Nima haqida suhbatlashamiz?", "Hey! Men shu yerdaman, qanday yordam kerak?",
          "Salom! Biror narsani o'rganmoqchimisiz?", "Assalomu alaykum! Keling, birgalikda yechim topamiz.",
          "Salom! Savollaringiz bo'lsa, bemalol so'rang.", "Yana uchrashganimizdan xursandman! Nima qilamiz bugun?"]


# ---------- yordamchi funksiyalar ----------

def f_gt(app):
    import requests

    tillar = {
        "1": ("uz", "en", "O'zbekcha → Inglizcha"),
        "2": ("en", "uz", "Inglizcha → O'zbekcha"),
        "3": ("ru", "uz", "Ruscha → O'zbekcha"),
        "4": ("uz", "ru", "O'zbekcha → Ruscha"),
        "5": ("en", "ru", "Inglizcha → Ruscha"),
        "6": ("ru", "en", "Ruscha → Inglizcha")
    }

    menu = (
        "GOOGLE TRANSLATE\n"
        "════════════════════\n\n"
        "1. O'zbekcha → Inglizcha\n"
        "2. Inglizcha → O'zbekcha\n"
        "3. Ruscha → O'zbekcha\n"
        "4. O'zbekcha → Ruscha\n"
        "5. Inglizcha → Ruscha\n"
        "6. Ruscha → Inglizcha\n\n"
        "0. Bekor qilish"
    )

    tanlov = (yield menu + "\n\nTilni tanlang: ").strip()

    if tanlov == "0":
        app.say("Tarjima bekor qilindi.")
        return

    if tanlov not in tillar:
        app.say("Noto'g'ri tanlov! 1 dan 6 gacha raqam kiriting.")
        return

    source, target, nom = tillar[tanlov]

    matn = (yield f"{nom}\n\nTarjima qilinadigan matnni kiriting: ").strip()

    if not matn:
        app.say("Matn kiritilmadi!")
        return

    def tarjima():
        url = "https://translate.googleapis.com/translate_a/single"

        params = {
            "client": "gtx",
            "sl": source,
            "tl": target,
            "dt": "t",
            "q": matn
        }

        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()

        data = response.json()

        natija = "".join(
            item[0] for item in data[0] if item[0]
        )

        if not natija:
            raise ValueError("Tarjima natijasi bo'sh!")

        return natija

    app.say("Google Translate orqali tarjima qilinmoqda...")

    natija = yield tarjima

    if isinstance(natija, Exception):
        app.say(f"Tarjima xatosi: {natija}")
        app.card("GOOGLE TRANSLATE", "XATOLIK", "Internetni tekshiring")
        return

    app.say(
        "GOOGLE TRANSLATE NATIJASI\n"
        "════════════════════\n"
        f"Asl matn: {matn}\n\n"
        f"Tarjima: {natija}\n\n"
        f"Yo'nalish: {nom}"
    )

    app.card("GOOGLE TRANSLATE", "TARJIMA TAYYOR", nom)


def f_calendar(app):
    try:
        from mycalendar import show_calendar
    except ImportError:
        app.say("calendar.py moduli topilmadi!")
        return

    try:
        show_calendar(app)
    except Exception as e:
        app.say(f"Kalendar xatosi: {e}")
        app.card("KALENDAR", "XATOLIK", "Modulni tekshiring")


def f_tarjima(app):
    import words

    menu = (
        "╔══════════════════════════════╗\n"
        "       UCH TILLI TARJIMON\n"
        "╚══════════════════════════════╝\n\n"
        "1. Uzbek   -> English\n"
        "2. English -> Uzbek\n"
        "3. Russian -> English\n"
        "4. English -> Russian\n"
        "5. Russian -> Uzbek\n"
        "6. Uzbek   -> Russian\n\n"
        "0. Bekor qilish"
    )

    tillar = {
        "1": ("uz", "en", "O'zbekcha", "Inglizcha"),
        "2": ("en", "uz", "Inglizcha", "O'zbekcha"),
        "3": ("ru", "en", "Ruscha", "Inglizcha"),
        "4": ("en", "ru", "Inglizcha", "Ruscha"),
        "5": ("ru", "uz", "Ruscha", "O'zbekcha"),
        "6": ("uz", "ru", "O'zbekcha", "Ruscha")
    }

    # Birinchi bosqich: til tanlash
    tanlov = (yield menu + "\n\nTanlov raqamini kiriting: ").strip()

    if tanlov == "0":
        app.say("Tarjimon yopildi.")
        return

    if tanlov not in tillar:
        app.say("Noto'g'ri tanlov! 1 dan 6 gacha raqam kiriting.")
        return

    source, target, source_name, target_name = tillar[tanlov]

    # Ikkinchi bosqich: so'z kiritish
    matn = (yield f"{source_name} tilida so'zni kiriting: ").strip()

    if not matn:
        app.say("So'z kiritilmadi!")
        return

    matn = matn.lower()

    # Lug'atdan tarjima qidirish
    natija = None

    for uzbek, translations in words.words.items():

        lugat = {
            "uz": uzbek,
            "en": translations["en"],
            "ru": translations["ru"]
        }

        if lugat[source].lower() == matn:
            natija = lugat[target]
            break

    # Natijani chiqarish
    if natija:
        javob = (
            "╔══════════════════════════════╗\n"
            "          TARJIMA NATIJASI\n"
            "╚══════════════════════════════╝\n\n"
            f"Kiritilgan til : {source_name}\n"
            f"Tarjima tili   : {target_name}\n"
            f"Kiritilgan so'z: {matn}\n"
            f"Tarjimasi      : {natija}\n\n"
            "Tarjima muvaffaqiyatli bajarildi!"
        )

        app.say(javob)
        app.card("TARJIMON", natija.upper(), f"{source_name} -> {target_name}")

    else:
        app.say(
            f"Tarjima topilmadi!\n"
            f"Kiritilgan so'z: {matn}\n"
            f"Qidirilgan yo'nalish: {source_name} -> {target_name}"
        )

        app.card("TARJIMON", "TOPILMADI", "So'z lug'atda mavjud emas")


def mix(a, b, t):
    A = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    B = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(x + (y - x) * t) for x, y in zip(A, B))


def fmt(x):
    return str(int(x)) if isinstance(x, float) and x.is_integer() and abs(x) < 1e15 else str(x)


def need(cond, msg):
    if not cond:
        raise ValueError(msg)
    return True


def load_dict(name):
    m = importlib.import_module(name)
    for k, v in vars(m).items():
        if isinstance(v, dict) and not k.startswith("_"):
            return v
    return {}


def find(d, q):
    for k, v in d.items():
        if str(k).strip().lower() == str(q).strip().lower():
            return v
    return None


# ---------- oddiy buyruqlar ----------
def c_yordam(app):
    app.say("Mavjud buyruqlar:\n" + "\n".join(f"{k:<10} - {v}" for k, v in YRDM.items()) + "\n\n" + TIPS)
    app.card("YORDAM", f"{len(YRDM)} BUYRUQ", "Buyruqni yozing")


def c_salom(app):
    app.say(random.choice(GAPLAR))
    app.card("SALOM", "SALOM!", "Xizmatingizga tayyorman")


def c_kim(app):
    app.say("Men PyChat'man - J.A.R.V.I.S ko'rinishidagi yordamchingizman.")
    app.card("IDENTIFIKATSIYA", "J.A.R.V.I.S", "PyChat yadrosi")


def c_soat(app):
    app.say("Hozirgi vaqt: " + datetime.now().strftime("%H:%M:%S"))
    app.card("VAQT", "", "Jonli soat", live=lambda: datetime.now().strftime("%H:%M:%S"))


def c_kun(app):
    n = datetime.now()
    app.say(f"Bugun: {n:%d-%m-%Y}, {KUNLAR[n.weekday()]}")
    app.card("SANA", f"{n:%d-%m-%Y}", KUNLAR[n.weekday()])


def c_toza(app):
    app.clear()


def set_backend(backend):
    pass


def parse_direction(choice):
    c = str(choice).strip().lower()
    c = c.replace(" ", "").replace("→", "-").replace(">", "-")

    if c in LANGS:
        return LANGS[c]

    return PAIRS.get(c)

# ---------- savol-javobli buyruqlar (generatorlar) ----------
def f_dastur(app):
    try:
        d = load_dict("dasturlash")
    except ImportError:
        app.say("dasturlash.py moduli topilmadi!"); return
    til = (yield "Qaysi til: ").strip()
    v = find(d, til)
    app.say(str(v) if v else "Bu til haqida bilmayman!")
    if v:
        app.card("DASTUR", til.upper(), "Ma'lumot topildi")


def f_modda(app):
    try:
        d = load_dict("moddalar")
    except ImportError:
        app.say("moddalar.py moduli topilmadi!"); return
    n = (yield "Modda sonini kiriting: ").strip()
    if not n.isdigit():
        app.say("Xato! Raqam kiriting."); return
    v = find(d, n)
    app.say(str(v) if v else "Bu modda haqida ma'lumotga ega emasman!")
    if v:
        app.card("MODDA", f"{n}-MODDA", "Ma'lumot topildi")


def c_moddalar_soni(app):
    try:
        d = load_dict("moddalar")

        if not d:
            app.say("Moddalar ro'yxati bo'sh!")
            return

        soni = len(d)

        # Moddalarni tartib bilan tayyorlash
        royxat = sorted(
            d.items(),
            key=lambda item: (
                0, int(str(item[0]))
            ) if str(item[0]).isdigit() else (
                1, str(item[0]).lower()
            )
        )

        matn = [
            "╔══════════════════════════════════════╗",
            "          O'ZBEKISTON RESPUBLIKASI",
            "              MODDALAR RO'YXATI",
            "╚══════════════════════════════════════╝",
            "",
            f"JAMI MODDALAR SONI: {soni} TA",
            "═" * 40,
            ""
        ]

        for raqam, (nom, qiymat) in enumerate(royxat, 1):

            # Modda nomini aniqlash
            if isinstance(qiymat, dict):
                modda_nomi = (
                    qiymat.get("nomi")
                    or qiymat.get("name")
                    or qiymat.get("title")
                    or qiymat.get("sarlavha")
                    or str(nom)
                )
            else:
                modda_nomi = str(qiymat).strip()

            if str(nom).isdigit():
                tartib = int(nom)
            else:
                tartib = raqam

            matn.append(f"{tartib} - {modda_nomi}")

        matn.extend([
            "",
            "═" * 40,
            f"JAMI: {soni} TA MODDA"
        ])

        # Barcha moddalarni ekranga chiqarish
        app.say("\n".join(matn))

        # Aylanadigan shar tagidagi holografik karta
        app.card(
            "MODDALAR RO'YXATI",
            str(soni),
            f"Jami {soni} ta modda mavjud"
        )

    except ImportError:
        app.say("moddalar.py fayli topilmadi!")

    except Exception as e:
        app.say(f"Moddalarni yuklashda xatolik: {e}")


def f_valyuta(app):
    cur = {"1": "UZS", "2": "USD", "3": "RUB"}
    menu = "1. UZS - So'm\n2. USD - Dollar\n3. RUB - Rubl"
    app.say("VALYUTA KONVERTORI")
    a = (yield "Qaysi valyutadan?\n" + menu + "\nSiz: ").strip()
    if a not in cur:
        app.say("Noto'g'ri tanlov!"); return
    try:
        amount = float((yield "Miqdorni kiriting: ").strip().replace(",", "."))
    except ValueError:
        app.say("Xato! Raqam kiriting."); return
    if amount <= 0:
        app.say("Miqdor musbat bo'lishi kerak!"); return
    b = (yield "Qaysi valyutaga aylantiramiz?\n" + menu + "\nSiz: ").strip()
    if b not in cur:
        app.say("Noto'g'ri tanlov!"); return
    x, y = cur[a], cur[b]

    def get():
        import requests
        r = requests.get("https://cbu.uz/uz/arkhiv-kursov-valyut/json/", timeout=10)
        r.raise_for_status()
        return r.json()

    app.say("Markaziy bankdan kurslar olinmoqda...")
    data = yield get
    if isinstance(data, Exception):
        app.say("Internet yoki API bilan bog'liq xatolik!"); return
    try:
        rates = {"UZS": 1}
        for it in data:
            rates[it["Ccy"]] = float(it["Rate"].replace(",", "")) / float(it["Nominal"])
        res = amount * rates[x] / rates[y]
        app.say(f"NATIJA\nTanlangan valyuta: {x}\nKiritilgan miqdor: {amount:,.2f}\n"
                f"Aylantiriladigan valyuta: {y}\nNatija: {res:,.2f} {y}\nKurs sanasi: {data[0]['Date']}")
        app.card("VALYUTA", f"{res:,.2f} {y}", f"{amount:,.2f} {x} =")
    except (KeyError, IndexError, ValueError):
        app.say("Valyuta kursi topilmadi!")


def f_obhavo(app):
    app.say("Samarqand ob-havosi olinmoqda...")

    def get():
        import requests
        r = requests.get("https://api.open-meteo.com/v1/forecast", params={
            "latitude": 39.6542, "longitude": 66.9597,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,"
                       "cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m,uv_index",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset,uv_index_max",
            "forecast_days": 7, "timezone": "Asia/Samarkand"}, timeout=15)
        r.raise_for_status()
        return r.json()

    data = yield get
    if isinstance(data, Exception):
        app.say(f"Internet/API xatosi: {data}"); return
    h, d = data["current"], data["daily"]
    hol = WMO.get(h["weather_code"], "Noma'lum")
    L = ["SAMARQAND OB-HAVOSI", "-" * 30, f"Holat: {hol}", f"Harorat: {h['temperature_2m']}°C",
         f"His qilinadi: {h['apparent_temperature']}°C", f"Namlik: {h['relative_humidity_2m']}%",
         f"Yog'ingarchilik: {h['precipitation']} mm", f"Bulutlilik: {h['cloud_cover']}%",
         f"Shamol: {h['wind_speed_10m']} km/h", f"Shamol yo'nalishi: {h['wind_direction_10m']}°",
         f"Bosim: {h['pressure_msl']} hPa", f"UV: {h['uv_index']}", "", "7 KUNLIK PROGNOZ", "-" * 30]
    for i in range(7):
        L.append(f"{d['time'][i]} | {d['temperature_2m_min'][i]}°/{d['temperature_2m_max'][i]}° | "
                 f"Yomg'ir: {d['precipitation_probability_max'][i]}%")
    L += ["", "Quyosh chiqishi: " + d["sunrise"][0][-5:], "Quyosh botishi: " + d["sunset"][0][-5:]]
    app.say("\n".join(L))
    app.card("OB-HAVO", f"{h['temperature_2m']:g}°C", f"Samarqand | {hol}")


def f_modul(app):
    n = (yield "Modul nomini kiriting: ").strip()
    try:
        ok = importlib.util.find_spec(n) is not None
    except (ModuleNotFoundError, ValueError):
        app.say("Modul nomi noto'g'ri!"); return
    app.say("Modul o'rnatilgan!" if ok else "Modul o'rnatilmagan!")
    app.card("MODUL", n.upper(), "O'RNATILGAN" if ok else "TOPILMADI")


def f_mdlp(app):
    from importlib.metadata import version, PackageNotFoundError
    n = (yield "Modul nomini kiriting: ").strip()
    try:
        ok = importlib.util.find_spec(n) is not None
    except (ModuleNotFoundError, ValueError):
        app.say("Modul nomi noto'g'ri!"); return
    if not ok:
        app.say("Modul o'rnatilmagan!"); app.card("MODUL", n.upper(), "TOPILMADI"); return
    try:
        v = version(n)
    except PackageNotFoundError:
        v = None
    app.say("Modul o'rnatilgan!\n" + (f"Versiya: {v}" if v else "Modul versiyasi topilmadi!"))
    app.card("MODUL", n.upper(), f"Versiya: {v}" if v else "O'RNATILGAN")


def _ha(s):
    t = s.strip().lower().replace("’", "'").replace("‘", "'").replace("ʻ", "'")
    return t in {"ha", "haa", "yes", "ok", "1", "tasdiq", "albatta"} or t.replace("'", "") == "ha"


def _yoq(s):
    t = s.strip().lower().replace("’", "'").replace("‘", "'").replace("ʻ", "'")
    return t in {"yoq", "yo'q", "yuq", "no", "0", "bekor"} or t.replace("'", "") in {"yoq", "yuq"}


def _modul_holat(name):
    nowin = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    py = sys.executable
    pip = subprocess.run([py, "-m", "pip", "--version"], capture_output=True, text=True, timeout=40, creationflags=nowin)
    net = False
    try:
        sock = socket.create_connection(("pypi.org", 443), 5)
        sock.close()
        net = True
    except OSError:
        net = False
    root = os.path.dirname(os.path.abspath(__file__))
    venv = next((os.path.join(root, folder, "Scripts", "python.exe")
                 for folder in (".venv", "venv")
                 if os.path.isfile(os.path.join(root, folder, "Scripts", "python.exe"))), None)
    try:
        installed = importlib.util.find_spec(name) is not None
    except (ModuleNotFoundError, ValueError):
        installed = False
    return {"pip": pip.returncode == 0, "net": net, "py": py, "venv": venv, "installed": installed}


def _modul_bormi(py, name):
    nowin = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    r = subprocess.run(
        [py, "-c", "import importlib.util,sys; print(importlib.util.find_spec(sys.argv[1]) is not None)", name],
        capture_output=True, text=True, timeout=40, creationflags=nowin)
    return r.returncode == 0 and r.stdout.strip() == "True"


def f_modulins(app):
    n = (yield "O'rnatiladigan paket nomi (tasdiqsiz o'rnatilmaydi): ").strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.\-]*", n):
        app.say("Modul nomi noto'g'ri! Faqat harf, raqam, nuqta, pastki chiziq va tire."); return
    app.say("Python, pip va internet tekshirilmoqda...")
    info = yield (lambda: _modul_holat(n))
    if isinstance(info, Exception):
        app.say(f"Tekshiruvda xatolik: {info}"); return
    if not info["pip"]:
        app.say("pip topilmadi. Avval Python bilan pip o'rnating. Hech narsa o'rnatilmadi."); return
    if not info["net"]:
        app.say("Internet yo'q. Paket o'rnatish uchun tarmoq kerak. Hech narsa o'rnatilmadi."); return
    py = info["py"]
    if info["venv"]:
        javob = yield (f"Alohida muhit topildi:\n{info['venv']}\nShu muhitga o'rnataymi? (ha/yo'q)\n"
                       "yo'q desangiz joriy Python ishlatiladi, yangi muhit yashirin yaratilmaydi.")
        if _ha(javob):
            py = info["venv"]
        elif not _yoq(javob):
            app.say("Javob tushunilmadi. O'rnatish bekor qilindi."); return
    app.say("Modul allaqachon o'rnatilganmi, tekshirilmoqda...")
    bor = yield (lambda: _modul_bormi(py, n))
    if isinstance(bor, Exception):
        app.say(f"Tekshiruvda xatolik: {bor}"); return
    if bor is True:
        javob = yield f"{n} bu Python da allaqachon bor. Qayta o'rnatilsinmi? (ha/yo'q)"
        if not _ha(javob):
            app.say("Qayta o'rnatilmadi. Muhit o'zgartirilmadi."); return
    else:
        javob = yield f"{n} shu Python ga o'rnatiladi:\n{py}\nTasdiqlaysizmi? (ha/yo'q)"
        if not _ha(javob):
            app.say("Tasdiq berilmadi. Hech narsa o'rnatilmadi."); return
    app.say(f"{n} o'rnatilmoqda...")
    r = yield (lambda: subprocess.run(
        [py, "-m", "pip", "install", n], capture_output=True, text=True, timeout=300,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)))
    if isinstance(r, Exception):
        app.say(f"Xatolik: {r}"); return
    ok = r.returncode == 0
    tail = ((r.stdout or "") + "\n" + (r.stderr or "")).strip()[-400:]
    app.say(("Modul o'rnatildi!\n" if ok else "O'rnatib bo'lmadi:\n") + tail)
    app.card("MODUL", n.upper(), "O'RNATILDI" if ok else "XATO")


def f_sontop(app):
    son, ball = random.randint(1, 100), 50
    app.say("1 dan 100 gacha son o'ylandi. Toping! (To'xtatish uchun 0)")
    while ball > 0:
        t = (yield ">>> ").strip()
        if t == "0":
            break
        if not t.isdigit():
            app.say("Iltimos, taxmin sonini kiriting. To'xtatish: 0"); continue
        y = int(t)
        if y == son:
            ball += 10
            app.say(f"Topildi! Ball: {ball}"); app.card("SON TOP", str(ball), "Topildi!")
            if (yield "Yana o'ynaysizmi (0 - yo'q, 1 - ha)\n>>> ").strip() == "0":
                break
            son = random.randint(1, 100)
        else:
            hint = "Kichikroq!" if y > son else "Kattaroq!"
            ball -= 1 if y > son else 5
            app.say(f"{hint}\nBall: {ball}"); app.card("SON TOP", str(ball), hint)
    app.say(f"O'yin to'xtatildi! Jami ball: {ball}")


def f_ilova(app, n=None):
    if n is None:
        n = (yield f"Ilova nomini kiriting ({', '.join(ilovalar)}): ").strip().lower()
    else:
        n = str(n).strip().lower()
    c = ilovalar.get(n)
    if not c:
        app.say("Bu ilovaga qanday kirishni bilmayman!"); return
    try:
        if os.name == "nt":
            subprocess.Popen(f'start "" {c}', shell=True)
        else:
            subprocess.Popen([c])
        app.say(f"{n} ishga tushirilmoqda...")
        app.card("ILOVA", n.upper(), "Ishga tushirildi")
    except OSError as e:
        app.say(f"Ochib bo'lmadi: {e}")



def f_sayt(app):
    saytlar = {
        "1": ("Google", "https://www.google.com"),
        "2": ("YouTube", "https://www.youtube.com"),
        "3": ("Wikipedia", "https://uz.wikipedia.org"),
        "4": ("Yandex", "https://yandex.com"),
    }

    menu = (
        "╔══════════════════════════════╗\n"
        "          SAYTLAR RO'YXATI\n"
        "╚══════════════════════════════╝\n\n"
        "1. Google\n"
        "2. YouTube\n"
        "3. Wikipedia\n"
        "4. Yandex\n"
        "0. Bekor qilish"
    )

    tanlov = (yield menu + "\n\nSaytni tanlang: ").strip()

    if tanlov == "0":
        app.say("Saytlar bo'limi yopildi.")
        return

    if tanlov not in saytlar:
        app.say("Noto'g'ri sayt tanlandi!")
        return

    nom, url = saytlar[tanlov]

    while True:
        amal = (yield (
            f"╔══════════════════════════════╗\n"
            f"          {nom.upper()}\n"
            f"╚══════════════════════════════╝\n\n"
            "1. Ochish\n"
            "2. Qidirish\n\n"
            "0. Orqaga\n\n"
            "Tanlovni kiriting: "
        )).strip()

        if amal == "0":
            app.say("Saytlar ro'yxatiga qaytildi.")
            return

        elif amal == "1":
            webbrowser.open(url)
            app.say(f"{nom} ochilmoqda...")
            app.card("SAYTLAR", nom.upper(), "Brauzer ochildi")
            return

        elif amal == "2":
            soz = (yield f"{nom} orqali nima qidirmoqchisiz?\nQidiruv: ").strip()

            if not soz:
                app.say("Qidiruv so'zi kiritilmadi!")
                continue

            from urllib.parse import quote
            qidiruv_url = url + "/search?q=" + quote(soz) if nom == "YouTube" else \
                "https://www.google.com/search?q=" + quote(soz)

            webbrowser.open(qidiruv_url)
            app.say(f"{nom} bo'yicha qidiruv ochilmoqda: {soz}")
            app.card("SAYT QIDIRUVI", "QIDIRILMOQDA", soz)
            return

        else:
            app.say("Noto'g'ri tanlov! 1, 2 yoki 0 kiriting.")


F, I = float, int
A2 = [("Birinchi son", F), ("Ikkinchi son", F)]
OPS = {
    "1": ("QO'SHISH (+)", "Ikki sonni qo'shadi.", "5 + 3 = 8", A2, lambda a, b: a + b),
    "2": ("AYIRISH (-)", "Birinchi sondan ikkinchisini ayiradi.", "10 - 4 = 6", A2, lambda a, b: a - b),
    "3": ("KO'PAYTIRISH (*)", "Sonlarni ko'paytiradi.", "4 * 5 = 20", A2, lambda a, b: a * b),
    "4": ("BO'LISH (/)", "Birinchi sonni ikkinchisiga bo'ladi.", "20 / 4 = 5", A2,
          lambda a, b: need(b != 0, "Nolga bo'lish mumkin emas!") and a / b),
    "5": ("DARAJAGA OSHIRISH", "Sonni darajaga oshiradi.", "2 ** 3 = 8", [("Son", F), ("Daraja", F)],
          lambda a, b: a ** b),
    "6": ("KVADRAT ILDIZ", "Kvadrat ildizni topadi.", "sqrt(25) = 5", [("Son", F)],
          lambda a: need(a >= 0, "Manfiy sondan haqiqiy ildiz olinmaydi!") and math.sqrt(a)),
    "7": ("FAKTORIAL", "1 dan n gacha sonlarni ko'paytiradi.", "5! = 120", [("Butun son", I)],
          lambda a: need(a >= 0, "Manfiy son uchun faktorial aniqlanmagan!") and math.factorial(a)),
    "8": ("SINUS", "Burchak sinusini hisoblaydi.", "sin(30) = 0.5", [("Burchak (gradus)", F)],
          lambda a: math.sin(math.radians(a))),
    "9": ("KOSINUS", "Burchak kosinusini hisoblaydi.", "cos(60) = 0.5", [("Burchak (gradus)", F)],
          lambda a: math.cos(math.radians(a))),
    "10": ("TANGENS", "Tangens = sinus / kosinus.", "tan(45) = 1", [("Burchak (gradus)", F)],
           lambda a: need(not math.isclose(math.cos(math.radians(a)), 0, abs_tol=1e-12),
                          "Bu burchakda tangens aniqlanmagan!") and math.tan(math.radians(a))),
    "11": ("LOGARIFM", "Natural logarifm (e asosli).", "log(1) = 0", [("Musbat son", F)],
           lambda a: need(a > 0, "Logarifm uchun son musbat bo'lishi kerak!") and math.log(a)),
    "12": ("YUQORIGA YAXLITLASH", "Eng yaqin katta butun songa.", "ceil(4.2) = 5", [("Son", F)], math.ceil),
    "13": ("PASTGA YAXLITLASH", "Eng yaqin kichik butun songa.", "floor(4.8) = 4", [("Son", F)], math.floor),
    "14": ("MODUL", "Absolyut qiymat.", "fabs(-15) = 15", [("Son", F)], math.fabs),
    "15": ("PI SONI", "Aylana uzunligi: L = 2 * pi * r", "pi = 3.14159...", [], lambda: math.pi),
    "16": ("EKUB", "Eng katta umumiy bo'luvchi.", "EKUB(12, 8) = 4", [("Birinchi son", I), ("Ikkinchi son", I)], math.gcd),
    "17": ("EKUK", "Eng kichik umumiy karrali.", "EKUK(4, 6) = 12", [("Birinchi son", I), ("Ikkinchi son", I)], math.lcm),
    "18": ("GIPOTENUZA", "c = sqrt(a*a + b*b)", "hypot(3, 4) = 5", [("Birinchi katet", F), ("Ikkinchi katet", F)], math.hypot),
    "19": ("BUTUN QISM", "Kasr qismini olib tashlaydi.", "trunc(-5.9) = -5", [("Son", F)], math.trunc),
}
MENU = "SMART CALCULATOR\n" + "\n".join(f"{k:>2}. {v[0]}" for k, v in OPS.items()) + "\n20. Chiqish"


def f_calc(app):
    while True:
        app.say(MENU)
        amal = (yield "Amalni tanlang (1-20): ").strip()
        if amal == "20":
            app.say("Kalkulyator yopildi. Xayr!"); return
        if looks_like_math(amal):
            try:
                res = evaluate(amal)
            except CalcError as e:
                app.say(str(e)); continue
            app.say(f"Natija: {fmt(res)}")
            app.card("KALKULYATOR", fmt(res), "Ifoda")
            continue
        op = OPS.get(amal)
        if not op:
            app.say("Noto'g'ri tanlov! 1 dan 20 gacha tanlang."); continue
        nom, vz, ms, spec, fn = op
        app.say(f"{nom}\nVazifasi: {vz}\nMasalan: {ms}")
        args, ok = [], True
        for p, t in spec:
            txt = yield p + ": "
            try:
                args.append(t(txt.strip().replace(",", ".")))
            except ValueError:
                app.say("Xato! Raqam kiriting."); ok = False; break
        if not ok:
            continue
        try:
            res = fn(*args)
        except (ValueError, ZeroDivisionError, OverflowError) as e:
            app.say(f"Xatolik: {e}"); continue
        app.say(f"Natija: {fmt(res)}")
        app.card("KALKULYATOR", fmt(res), nom)

def f_pc(app, arg=""):
    app.say("Kompyuter tekshirilmoqda. Scanner faqat o'qiydi, hech narsa o'zgartirilmaydi.")
    data = yield (lambda: scan(arg))
    if isinstance(data, Exception):
        app.say(f"Scanner xatosi: {data}"); return
    app.say(data["text"])
    app.card(data["title"], data["big"], data["sub"])


def f_hisob(app, expr=None):
    if expr is None:
        expr = yield "Ifoda kiriting (25 * 18, sqrt 144, 120 ning 15 foizi): "
    try:
        res = evaluate(expr)
    except CalcError as e:
        app.say(str(e)); return
    app.say(f"Natija: {fmt(res)}")
    app.card("HISOB", fmt(res), "Smart Calculator")

ALIAS = {}


def reg(fn, *names):
    for n in names:
        ALIAS[n] = fn


reg(c_yordam, "/yordam", "yordam", "nima qilolasan", "nimalar qilolasan")
reg(c_salom, "salom", "assalomu alaykum", "hey", "jarvis")
reg(c_kim, "sen kimsan")
reg(c_soat, "/soat", "soat", "vaqt")
reg(c_kun, "/kun", "kun", "sana")
reg(f_dastur, "/dastur", "dastur", "dasturlash nima", "it nima")
reg(f_modda, "/modda", "modda", "moddalar", "moda")
reg(f_valyuta, "/valyuta", "valyuta")
reg(c_toza, "/toza", "toza", "tozala")
reg(f_sontop, "/sontop", "sontop")
reg(f_modul, "/modul", "modul")
reg(f_mdlp, "/mdlp", "mdlp")
reg(f_modulins, "/modulins", "modulins")
reg(f_obhavo, "/obhavo", "obhavo")
reg(f_ilova, "/ilova", "ilova")
reg(f_sayt, "/sayt", "sayt")
reg(f_calc, "/calc", "calc")
reg(f_tarjima, "/tarjima", "tarjima")
reg(f_pc, "pc")
reg(f_hisob, "hisob")
reg(f_calendar, "/calendar", "calendar")
reg(f_gt, "/gt", "gt")
reg(c_moddalar_soni, "nechta modda bilasan", "qancha modda bilasan", "qancha moda bilasan", "nechta moda bilasan")

# ---------- JARVIS oynasi ----------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("J.A.R.V.I.S - PyChat")
        self.configure(bg=BG)
        self.geometry("1060x680")
        self.minsize(900, 600)
        self.q, self.buf, self.i, self.tag, self.done = deque(), None, 0, "bot", deque()
        self.gen, self.busy, self.speaking = None, False, False
        self.hist, self.hi, self.f, self.a, self.k = [], 0, 0, 0.0, 1.0
        self.live = None
        self.build()
        self.card("TIZIM", "ONLINE", "Buyruq kutilmoqda")
        h = datetime.now().hour
        sal = "Xayrli tong" if 5 <= h < 12 else "Xayrli kun" if h < 18 else "Xayrli kech"
        self.say("Tizim ishga tushdi!\nBarcha funksiya va buyruqlar yuklandi! | Tizim tayyor!")
        self.say(f"{sal}, janob. Men J.A.R.V.I.S. Sizning virtual yordamchingizman. Tizim buyruqlari uchun /yordam deb yozing.")
        self.tick()
        self.pump()

    def build(self):
        cv = self.cv = tk.Canvas(self, width=W, height=H, bg=BG, highlightthickness=0)
        cv.pack(side="left", fill="y")
        for x in range(0, W, 38):
            cv.create_line(x, 0, x, H, fill="#06151d")
        for y in range(0, H, 38):
            cv.create_line(0, y, W, y, fill="#06151d")
        self.sweep = cv.create_arc(0, 0, 1, 1, start=0, extent=40, fill="#05303c", outline="")
        self.ringdef = [(150, 3, 70, NEON, 3, 1.2), (128, 4, 40, MID, 2, -1.8),
                        (104, 2, 120, NEON, 2, 2.4), (80, 6, 20, MID, 4, -3.0)]
        self.rings = [[cv.create_arc(0, 0, 1, 1, style="arc", extent=e, outline=c, width=w) for _ in range(n)]
                      for _, n, e, c, w, _ in self.ringdef]
        self.ticks = [cv.create_line(0, 0, 1, 1, fill=NEON if i % 5 == 0 else MID) for i in range(60)]
        self.core = [cv.create_oval(0, 0, 1, 1, outline=NEON, width=2),
                     cv.create_oval(0, 0, 1, 1, outline=MID, fill="#063a4a"),
                     cv.create_oval(0, 0, 1, 1, outline="", fill=NEON)]
        self.tri = cv.create_polygon(0, 0, 0, 0, 0, 0, outline=ICE, fill="", width=2)
        cv.create_text(RX, 382, text="J.A.R.V.I.S", fill=NEON, font=("Consolas", 22, "bold"))
        self.status = cv.create_text(RX, 406, text="", font=("Consolas", 10, "bold"))
        self.bars = [cv.create_rectangle(0, 0, 1, 1, fill=NEON, outline="") for _ in range(30)]
        for x, y, dx, dy in ((24, 462, 1, 1), (356, 462, -1, 1), (24, 658, 1, -1), (356, 658, -1, -1)):
            cv.create_line(x + dx * 18, y, x, y, x, y + dy * 18, fill=NEON, width=2)
        self.t_title = cv.create_text(RX, 486, text="", font=("Consolas", 11, "bold"))
        self.t_big = cv.create_text(RX, 556, text="")
        self.t_sub = cv.create_text(RX, 626, text="", font=("Consolas", 11))
        self.scan = cv.create_line(30, 0, 350, 0, fill=NEON, width=2, state="hidden")

        r = tk.Frame(self, bg=BG)
        r.pack(side="right", fill="both", expand=True)
        tk.Label(r, text="J.A.R.V.I.S  //  PyChat INTERFACE", bg=BG, fg=NEON, anchor="w",
                 font=("Consolas", 13, "bold")).pack(fill="x", padx=16, pady=(14, 4))
        tk.Frame(r, bg=DIM, height=2).pack(fill="x", padx=16)
        self.out = tk.Text(r, bg="#03111a", fg="#7ff3ff", font=("Consolas", 11), wrap="word", relief="flat",
                           highlightthickness=0, padx=14, pady=10, state="disabled", cursor="arrow")
        self.out.pack(fill="both", expand=True, padx=16, pady=10)
        for t, c in (("bot", "#7ff3ff"), ("user", "#ffffff"), ("ask", "#ffd166")):
            self.out.tag_config(t, foreground=c)
        bar = tk.Frame(r, bg=BG)
        bar.pack(fill="x", padx=16, pady=(0, 16))
        tk.Label(bar, text="PyChat >", bg=BG, fg=NEON, font=("Consolas", 12, "bold")).pack(side="left")
        self.ent = tk.Entry(bar, bg="#03111a", fg="#ffffff", insertbackground=NEON, relief="flat",
                            font=("Consolas", 12), highlightthickness=1, highlightbackground=DIM,
                            highlightcolor=NEON)
        self.ent.pack(side="left", fill="x", expand=True, ipady=7, padx=(8, 0))
        self.ent.bind("<Return>", self.submit)
        self.ent.bind("<Up>", lambda e: self.nav(-1))
        self.ent.bind("<Down>", lambda e: self.nav(1))
        self.ent.focus_set()

    # --- chiqish / karta ---

    def say(self, text, tag="bot"):
        if tag == "bot":
            text = "◈ " + text.replace("\n", "\n  ")
        self.q.append((text, tag))

    def clear(self):
        self.q.clear(); self.buf = None
        self.out.config(state="normal"); self.out.delete("1.0", "end"); self.out.config(state="disabled")
        self.card("TIZIM", "ONLINE", "Ekran tozalandi")

    def card(self, title, big, sub="", live=None):
        self.ct, self.cb, self.cs, self.live, self.cn = title, big, sub, live, 0

    def pump(self):
        if self.done:
            self.step(self.done.popleft())
        if self.buf is None and self.q:
            self.buf, self.tag = self.q.popleft()
            self.buf += "\n"; self.i = 0
        if self.buf is not None:
            n = 2 + len(self.buf) // 60 + 2 * len(self.q)
            chunk = self.buf[self.i:self.i + n]; self.i += n
            self.out.config(state="normal"); self.out.insert("end", chunk, self.tag)
            self.out.see("end"); self.out.config(state="disabled")
            if self.i >= len(self.buf):
                self.buf = None
        self.speaking = self.buf is not None or bool(self.q)
        self.after(16, self.pump)

    # --- animatsiya ---
    def tick(self):
        cv = self.cv
        self.f += 1
        f = self.f
        spk = self.speaking or self.busy
        self.k += ((3.0 if spk else 1.0) - self.k) * 0.08
        self.a += self.k
        s = min(1.0, f / 70); s = 1 - (1 - s) ** 3
        p = (math.sin(f * (0.45 if spk else 0.12)) + 1) / 2
        cv.coords(self.sweep, RX - 150 * s, RY - 150 * s, RX + 150 * s, RY + 150 * s)
        cv.itemconfig(self.sweep, start=(-self.a * 2) % 360)
        for (r, n, e, c, w, sp), items in zip(self.ringdef, self.rings):
            rr = r * s
            for j, it in enumerate(items):
                cv.coords(it, RX - rr, RY - rr, RX + rr, RY + rr)
                cv.itemconfig(it, start=(self.a * sp + j * 360 / n) % 360)
        for i, it in enumerate(self.ticks):
            ang = math.radians(i * 6 + self.a * 0.3)
            r1, r2 = 158 * s, (172 if i % 5 == 0 else 166) * s
            cv.coords(it, RX + r1 * math.cos(ang), RY + r1 * math.sin(ang),
                      RX + r2 * math.cos(ang), RY + r2 * math.sin(ang))
        for it, r in zip(self.core, (58 + 4 * p, 44, 24 + 8 * p)):
            cv.coords(it, RX - r * s, RY - r * s, RX + r * s, RY + r * s)
        cv.itemconfig(self.core[2], fill=mix(MID, ICE, p))
        ang = math.radians(-self.a * 1.5)
        cv.coords(self.tri, *[c for q in range(3) for c in
                              (RX + 36 * s * math.cos(ang + q * 2.0944), RY + 36 * s * math.sin(ang + q * 2.0944))])
        st, col = (("PROCESSING", "#ffd166") if self.busy else
                   ("SPEAKING", ICE) if self.speaking else ("ONLINE", NEON))
        cv.itemconfig(self.status, text="● " + st, fill=col)
        for i, b in enumerate(self.bars):
            hg = 3 + (random.random() * 26 if self.speaking else (math.sin(f * 0.1 + i * 0.5) + 1) * 2)
            x = 40 + i * 10
            cv.coords(b, x, 445 - hg, x + 6, 445)
        # holografik karta: "decode" effekti + skaner chizig'i
        self.cn += 1
        n = self.cn
        big = self.live() if self.live else self.cb
        shown = "".join(c if (i < n * 0.7 or not c.isalnum()) else random.choice(GLYPH) for i, c in enumerate(big))
        fade = min(1.0, n / 15)
        cv.itemconfig(self.t_title, text=self.ct, fill=mix(BG, MID, fade))
        cv.itemconfig(self.t_big, text=shown, fill=mix(BG, ICE, fade),
                      font=("Consolas", 36 if len(big) <= 9 else 24 if len(big) <= 16 else 15, "bold"))
        cv.itemconfig(self.t_sub, text=self.cs, fill=mix(BG, NEON, fade))
        if n < 40:
            y = 464 + 192 * n / 40
            cv.coords(self.scan, 30, y, 350, y); cv.itemconfig(self.scan, state="normal")
        else:
            cv.itemconfig(self.scan, state="hidden")
        self.after(33, self.tick)

    # --- buyruqlarni boshqarish ---
    def nav(self, d):
        if not self.hist:
            return
        self.hi = max(0, min(len(self.hist), self.hi + d))
        self.ent.delete(0, "end")
        if self.hi < len(self.hist):
            self.ent.insert(0, self.hist[self.hi])

    def submit(self, _=None):
        t = self.ent.get().strip()
        self.ent.delete(0, "end")
        if not t:
            return
        self.hist.append(t); self.hi = len(self.hist)
        self.say("Siz: " + t, "user")
        if self.busy:
            self.say("Iltimos, kuting..."); return
        if self.gen:
            if t.lower() in ("bekor", "/bekor"):
                self.gen.close(); self.gen = None; self.say("Bekor qilindi."); return
            self.step(t)
        else:
            self.run(t)

    def _launch(self, fn, arg=None):
        r = fn(self) if arg is None else fn(self, arg)
        if inspect.isgenerator(r):
            self.gen = r
            self.step()

    def run(self, t):
        k = t.lower().lstrip("/").strip()
        if k in EXIT:
            self.say("Tizim o'chirilmoqda. Xayr, janob.")
            self.card("TIZIM", "OFFLINE", "Xayr!")
            self.after(2200, self.destroy); return
        fn = ALIAS.get(k)
        if fn:
            self._launch(fn); return
        if looks_like_math(t):
            self._launch(f_hisob, t); return
        hit = resolve(k)
        if hit and hit["cmd"] in ALIAS:
            self.say("Tushundim: " + hit["label"])
            self._launch(ALIAS[hit["cmd"]], hit.get("arg")); return
        self.say("Bu gapni tushunmadim.\nMaslahat: «soat nechi?», «bugun qanday sana?», "
                 "«kompyuterim haqida ma'lumot ber», «google ni och», «25 * 18» yoki /yordam.")

    def step(self, val=None):
        self.busy = False
        try:
            y = self.gen.send(val)
        except StopIteration:
            self.gen = None; return
        except Exception as e:
            self.say(f"Xatolik: {e}", "ask"); self.gen = None; return
        if callable(y):
            self.busy = True

            def work():
                try:
                    r = y()
                except Exception as e:
                    r = e
                self.done.append(r)
            threading.Thread(target=work, daemon=True).start()
        else:
            self.say(y, "ask")


if __name__ == "__main__":
    App().mainloop()
