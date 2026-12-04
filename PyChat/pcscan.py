# -*- coding: utf-8 -*-
"""Windows kompyuterini faqat o'qiydigan diagnostika.

Hech qanday dastur o'chirilmaydi, servis to'xtatilmaydi va sozlama o'zgartirilmaydi.
Har bir bo'lim xato bersa, qolganlari davom etadi.
"""
import ctypes
import csv
import io
import os
import platform
import shutil
import socket
import string
import subprocess
import winreg
from datetime import datetime, timedelta

SECTIONS = ("hardware", "software", "running", "network", "battery", "storage", "startup")
NOWINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _gb(n):
    return f"{n / (1024 ** 3):.1f} GB"


def _run(args, timeout=20):
    return subprocess.run(
        args, capture_output=True, text=True, timeout=timeout,
        encoding="utf-8", errors="replace", creationflags=NOWINDOW,
    )


def _ps(script, timeout=25):
    wrapped = "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; $ProgressPreference='SilentlyContinue'; " + script
    return _run(["powershell", "-NoProfile", "-NonInteractive", "-Command", wrapped], timeout)


def _safe(title, fn):
    try:
        body = fn()
        if not body:
            body = "Ma'lumot topilmadi."
    except Exception as e:
        body = f"Olinmadi: {e}"
    return f"[{title}]\n{body}"


def _reg_str(key, name):
    try:
        val, _ = winreg.QueryValueEx(key, name)
    except OSError:
        return ""
    return str(val).strip()


def _cpu_ram_arch():
    lines = [
        f"Arxitektura: {platform.machine()} ({platform.architecture()[0]})",
        f"Protsessor: {platform.processor() or 'nomaʼlum'}",
    ]
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
            name = _reg_str(k, "ProcessorNameString")
            mhz = _reg_str(k, "~MHz")
            if name:
                lines[1] = "Protsessor: " + name + (f" | {mhz} MHz" if mhz else "")
    except OSError:
        pass
    class MEM(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]
    m = MEM()
    m.dwLength = ctypes.sizeof(MEM)
    if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        lines.append(f"RAM: {_gb(m.ullTotalPhys)} jami, {_gb(m.ullAvailPhys)} bo'sh ({m.dwMemoryLoad}% band)")
    return "\n".join(lines)


def _cim_hw():
    script = (
        "$c=Get-CimInstance Win32_Processor | Select-Object -First 1 Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed;"
        "$g=@(Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name);"
        "$b=Get-CimInstance Win32_BaseBoard | Select-Object -First 1 Manufacturer,Product;"
        "[pscustomobject]@{cores=$c.NumberOfCores; logical=$c.NumberOfLogicalProcessors; mhz=$c.MaxClockSpeed;"
        "gpu=($g -join ', '); board=('{0} {1}' -f $b.Manufacturer,$b.Product).Trim()} | ConvertTo-Json -Compress"
    )
    r = _ps(script, 20)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError((r.stderr or "PowerShell javob bermadi").strip()[:180])
    import json
    data = json.loads(r.stdout.strip())
    lines = []
    if data.get("cores"):
        lines.append(f"Yadrolar: {data.get('cores')} fizik, {data.get('logical')} mantiqiy, {data.get('mhz')} MHz")
    lines.append("GPU: " + (data.get("gpu") or "topilmadi"))
    lines.append("Ona plata: " + (data.get("board") or "topilmadi"))
    return "\n".join(lines)


def hardware():
    parts = [_safe("Asosiy", _cpu_ram_arch), _safe("CPU / GPU / plata", _cim_hw)]
    return "\n\n".join(parts)


def _programs():
    roots = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]
    found = {}
    for hive, path in roots:
        try:
            root = winreg.OpenKey(hive, path)
        except OSError:
            continue
        try:
            count = winreg.QueryInfoKey(root)[0]
            for i in range(count):
                try:
                    with winreg.OpenKey(root, winreg.EnumKey(root, i)) as key:
                        name = _reg_str(key, "DisplayName")
                        if name:
                            found[name] = _reg_str(key, "DisplayVersion")
                except OSError:
                    continue
        finally:
            root.Close()
    return sorted(found.items(), key=lambda item: item[0].lower())


def software(query=""):
    items = _programs()
    if query:
        q = query.lower()
        items = [it for it in items if q in it[0].lower()]
        head = f"Qidiruv: {query} | topildi: {len(items)}"
    else:
        head = f"O'rnatilgan dasturlar: {len(items)} ta. Qidirish: pc software nom"
    shown = items[:30]
    lines = [head]
    lines += [f"- {name}" + (f"  ({ver})" if ver else "") for name, ver in shown]
    if len(items) > len(shown):
        lines.append(f"... va yana {len(items) - len(shown)} ta. Aniqroq nom yozing.")
    return "\n".join(lines)


def _processes():
    script = (
        "Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 20 "
        "Name,Id,@{n='MB';e={[math]::Round($_.WorkingSet64/1MB,1)}},"
        "@{n='CPU';e={if($_.CPU){[math]::Round($_.CPU,1)}else{0}}} | ConvertTo-Json -Compress"
    )
    r = _ps(script, 25)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError("PowerShell process ro'yxatini bermadi")
    import json
    data = json.loads(r.stdout)
    if isinstance(data, dict):
        data = [data]
    lines = [f"{it.get('Name')} | PID {it.get('Id')} | RAM {it.get('MB')} MB | CPU {it.get('CPU')} s" for it in data]
    return "Eng ko'p xotira olgan 20 ta jarayon:\n" + "\n".join(lines)


def _processes_fallback():
    r = _run(["tasklist", "/FO", "CSV", "/NH"], 20)
    rows = []
    for row in csv.reader(io.StringIO(r.stdout)):
        if len(row) >= 5:
            rows.append((row[0], row[1], row[-1]))
    return "Jarayonlar (tasklist, birinchi 20 ta):\n" + "\n".join(
        f"{name} | PID {pid} | {mem}" for name, pid, mem in rows[:20]
    )


def _services():
    r = _ps(
        "Get-Service | Where-Object Status -eq 'Running' | Select-Object -First 15 Name,DisplayName | ConvertTo-Json -Compress",
        25,
    )
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError("servislar olinmadi")
    import json
    data = json.loads(r.stdout)
    if isinstance(data, dict):
        data = [data]
    return "Ishlayotgan servislar (15 ta):\n" + "\n".join(
        f"- {it.get('Name')}: {it.get('DisplayName')}" for it in data
    )


def _process_block():
    try:
        return _processes()
    except Exception:
        return _processes_fallback()


def running():
    return "\n\n".join([
        _safe("Jarayonlar", _process_block),
        _safe("Servislar", _services),
    ])


def _local_ip():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(2)
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except OSError:
        return socket.gethostbyname(socket.gethostname())


def network():
    lines = [f"Kompyuter nomi: {socket.gethostname()}", f"Local IP: {_local_ip()}"]

    def adapters():
        r = _run(["ipconfig"], 15)
        if r.returncode != 0:
            raise RuntimeError("ipconfig ishlamadi")
        text = r.stdout
        blocks = []
        for chunk in text.split("\n\n"):
            if "IPv4" in chunk or "adapter" in chunk.lower() or "адаптер" in chunk.lower():
                blocks.append(" | ".join(line.strip() for line in chunk.splitlines() if line.strip())[:220])
        return "\n".join(blocks[:8]) or text[:800]

    lines.append(_safe("Adapterlar", adapters))
    return "\n".join(lines)


def battery():
    class PWR(ctypes.Structure):
        _fields_ = [
            ("ACLineStatus", ctypes.c_byte), ("BatteryFlag", ctypes.c_byte),
            ("BatteryLifePercent", ctypes.c_byte), ("SystemStatusFlag", ctypes.c_byte),
            ("BatteryLifeTime", ctypes.c_ulong), ("BatteryFullLifeTime", ctypes.c_ulong),
        ]
    p = PWR()
    if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(p)):
        return "Batareya holati olinmadi."
    if p.BatteryFlag == 128 or p.BatteryLifePercent == 255:
        return "Batareya topilmadi (ehtimol statsionar kompyuter)."
    ac = {0: "batareyada", 1: "elektr tarmog'ida", 255: "noma'lum"}.get(p.ACLineStatus, "noma'lum")
    return f"Zaryad: {p.BatteryLifePercent}% | Holat: {ac}"


def storage():
    lines = []
    for letter in string.ascii_uppercase:
        path = f"{letter}:\\"
        if not os.path.exists(path):
            continue
        try:
            u = shutil.disk_usage(path)
        except OSError as e:
            lines.append(f"{letter}: olinmadi ({e})")
            continue
        lines.append(f"{letter}: jami {_gb(u.total)}, bo'sh {_gb(u.free)}, band {_gb(u.used)}")
    return "\n".join(lines) or "Disk topilmadi."


def _boot():
    fn = ctypes.windll.kernel32.GetTickCount64
    fn.restype = ctypes.c_ulonglong
    boot = datetime.now() - timedelta(milliseconds=int(fn()))
    return boot.strftime("%Y-%m-%d %H:%M")


def startup():
    lines = [f"Windows ishga tushgan vaqt: {_boot()}"]
    keys = [
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", "Foydalanuvchi"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run", "Tizim"),
    ]
    for hive, path, title in keys:
        try:
            with winreg.OpenKey(hive, path) as key:
                n = winreg.QueryInfoKey(key)[1]
                lines.append(f"{title} Run:")
                if n == 0:
                    lines.append("- bo'sh")
                for i in range(n):
                    name, val, _ = winreg.EnumValue(key, i)
                    lines.append(f"- {name}: {val}")
        except OSError as e:
            lines.append(f"{title} Run olinmadi: {e}")
    folder = os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Startup")
    lines.append("Startup papkasi:")
    try:
        names = os.listdir(folder)
        lines += [f"- {name}" for name in names] or ["- bo'sh"]
    except OSError as e:
        lines.append(f"- olinmadi: {e}")
    return "\n".join(lines)


def _windows():
    return f"{platform.platform()}\nPython: {platform.python_version()}"


def scan(arg=""):
    if os.name != "nt":
        return {"title": "PC", "big": "WINDOWS", "sub": "Faqat Windows", "text": "PC Scanner Windows uchun yozilgan."}
    parts = (arg or "").split(maxsplit=1)
    section = parts[0] if parts else ""
    query = parts[1] if len(parts) > 1 else ""
    if section and section not in SECTIONS:
        return {
            "title": "PC", "big": "NOMA'LUM", "sub": section,
            "text": "Bo'lim: hardware, software, running, network, battery, storage, startup",
        }
    jobs = {
        "hardware": ("HARDWARE", "Qurilma", lambda: hardware()),
        "software": ("SOFTWARE", query or "Dasturlar", lambda: software(query)),
        "running": ("JARAYON", "Ishlayapti", running),
        "network": ("TARMOQ", "IP", network),
        "battery": ("BATAREYA", "Quvvat", battery),
        "storage": ("DISK", "Xotira", storage),
        "startup": ("STARTUP", "Avto", startup),
    }
    if not section:
        blocks = [
            _safe("Windows", _windows),
            _safe("Hardware", hardware),
            _safe("Disklar", storage),
            _safe("Tarmoq", network),
            _safe("Batareya", battery),
            _safe("Startup", startup),
            _safe("Jarayonlar", running),
            _safe("Dasturlar", lambda: f"O'rnatilgan: {len(_programs())} ta. Ro'yxat: pc software"),
        ]
        return {"title": "PC SCAN", "big": "ONLINE", "sub": socket.gethostname()[:18], "text": "\n\n".join(blocks)}
    title, big, fn = jobs[section]
    return {"title": title, "big": big[:16], "sub": "faqat o'qish", "text": _safe(title, fn)}
