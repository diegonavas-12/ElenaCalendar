#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Elena & Michi // Widget Kawaii de Horas Trabajadas
- Sincronizado en tiempo real con Firebase Auth + Realtime Database (el mismo que index.html).
- Zero dependencias externas (solo librería estándar de Python: tkinter, urllib, json, ctypes, winreg).
- Compatible con ejecución directa (.pyw) o compilado en .exe con PyInstaller.
- Always-On-Top real en Windows 11 (cápsula en barra de tareas + panel desplegable kawaii).
- Auto-arranque nativo en Windows (HKCU\Software\Microsoft\Windows\CurrentVersion\Run).
"""

import tkinter as tk
import datetime
import json
import copy
import os
import sys
import shutil
import ctypes
from ctypes import wintypes
import signal
import threading
import traceback
import urllib.request
import urllib.error
import urllib.parse
import random
import webbrowser

if os.name == "nt":
    import winreg

# --- Configuración Firebase (idéntica a index.html) ---
FIREBASE_API_KEY = "AIzaSyAmy_aFT5PmvP1po-xfK2Vc46aeXnyUsZk"
FIREBASE_DB_URL = "https://elenacalendar-default-rtdb.europe-west1.firebasedatabase.app"
WEB_APP_URL = "https://diegonavas-12.github.io/ElenaCalendar/"

STATE_FILE = os.path.join(os.path.expanduser("~"), ".elena_michi_widget.json")
REG_RUN_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
REG_APP_NAME = "ElenaMichiWidget"

MESES_CORTO = [
    "", "ENE", "FEB", "MAR", "ABR", "MAY", "JUN",
    "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"
]
MESES_LARGO = [
    "", "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
]
DIAS_CORTO = ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"]

# Catálogo exacto de outfits de index.html
OUTFITS = [
    {"id": "green-knit", "name": "Suéter de matcha", "emoji": "🍵", "slot": "shirt", "garment": "sweater", "shirt": "#b1d4b8"},
    {"id": "rose-sweater", "name": "Suéter de fresa", "emoji": "🍓", "slot": "shirt", "garment": "sweater", "shirt": "#f4a8c8"},
    {"id": "lavender-top", "name": "Jersey nube lila", "emoji": "☁️", "slot": "shirt", "garment": "sweater", "shirt": "#c0adeb"},
    {"id": "sunny-top", "name": "Suéter solecito", "emoji": "🌼", "slot": "shirt", "garment": "sweater", "shirt": "#f3d37e"},
    {"id": "mint-hat", "name": "Gorrito de nube", "emoji": "🧢", "slot": "head", "headwear": "beanie", "hat": "#9dd4c4"},
    {"id": "berry-hat", "name": "Corona de florecitas", "emoji": "🌷", "slot": "head", "headwear": "crown", "hat": "#d8799e"},
    {"id": "tee-heart", "name": "Camiseta corazoncito", "emoji": "💗", "slot": "shirt", "garment": "tshirt", "shirt": "#f5a1c2"},
    {"id": "tee-paw", "name": "Camiseta patitas", "emoji": "🐾", "slot": "shirt", "garment": "tshirt", "shirt": "#f3d7bd"},
    {"id": "tee-lilac", "name": "Camiseta malva", "emoji": "🪻", "slot": "shirt", "garment": "tshirt", "shirt": "#bf9fcf"},
    {"id": "cardigan-cream", "name": "Cárdigan de vainilla", "emoji": "🍦", "slot": "shirt", "garment": "cardigan", "shirt": "#e8c99d"},
    {"id": "sweater-cocoa", "name": "Jersey de cacao", "emoji": "🍫", "slot": "shirt", "garment": "sweater", "shirt": "#a97562"},
    {"id": "sweater-stars", "name": "Jersey estrellitas", "emoji": "⭐", "slot": "shirt", "garment": "stars", "shirt": "#91b7d5"},
    {"id": "crown-gold", "name": "Corona de princesa", "emoji": "👑", "slot": "head", "headwear": "crown", "hat": "#edc45e"},
    {"id": "crown-flower", "name": "Corona de flores", "emoji": "🌸", "slot": "head", "headwear": "crown", "hat": "#f1a0bd"},
    {"id": "tiara-pearl", "name": "Tiara de perlitas", "emoji": "✨", "slot": "head", "headwear": "tiara", "hat": "#d7c3ec"},
    {"id": "tiara-moon", "name": "Tiara lunita", "emoji": "🌙", "slot": "head", "headwear": "tiara", "hat": "#9badd9"},
    {"id": "cap-strawberry", "name": "Gorra fresa", "emoji": "🧢", "slot": "head", "headwear": "cap", "hat": "#e8869e"},
    {"id": "cap-denim", "name": "Gorra vaquera", "emoji": "🧢", "slot": "head", "headwear": "cap", "hat": "#88aaca"},
    {"id": "beanie-lavender", "name": "Gorro lavanda", "emoji": "🧶", "slot": "head", "headwear": "beanie", "hat": "#b49cdb"},
    {"id": "beanie-blue", "name": "Gorro cielo", "emoji": "🌤️", "slot": "head", "headwear": "beanie", "hat": "#8bc9d5"},
    {"id": "bow-strawberry", "name": "Lazo de fresa", "emoji": "🎀", "slot": "neck", "neckwear": "bow", "accent": "#ed789e"},
    {"id": "bow-lilac", "name": "Lazo lavanda", "emoji": "🪻", "slot": "neck", "neckwear": "bow", "accent": "#ac8bd4"},
    {"id": "scarf-cloud", "name": "Bufandita nube", "emoji": "☁️", "slot": "neck", "neckwear": "scarf", "accent": "#a9cddd"},
    {"id": "scarf-check", "name": "Bufanda de picnic", "emoji": "🧣", "slot": "neck", "neckwear": "scarf", "accent": "#e89b83"},
    {"id": "collar-bell", "name": "Collar con cascabel", "emoji": "🔔", "slot": "neck", "neckwear": "collar", "accent": "#e9bd5c"},
    {"id": "bandana-flower", "name": "Pañuelo floral", "emoji": "🌺", "slot": "neck", "neckwear": "bandana", "accent": "#e87fa1"},
    {"id": "gloves-paw", "name": "Manoplas patita", "emoji": "🐾", "slot": "hands", "gloves": "#e9b18f"},
    {"id": "gloves-star", "name": "Guantes estrellita", "emoji": "⭐", "slot": "hands", "gloves": "#c2a8e6"},
    {"id": "mittens-heart", "name": "Manoplas corazón", "emoji": "💝", "slot": "hands", "gloves": "#ed9cbb"},
    {"id": "gloves-cloud", "name": "Guantes de nube", "emoji": "☁️", "slot": "hands", "gloves": "#a6d2d7"},
]
OUTFIT_BY_ID = {o["id"]: o for o in OUTFITS}


def default_user_data():
    return {
        "profile": {"displayName": "", "email": "", "updatedAt": "", "lastSource": "widget"},
        "workEntries": {},
        "coins": {"earned": 0, "bonus": 0, "spent": 0, "available": 0},
        "unlockedOutfits": [],
        "equippedItems": {"shirt": "default", "head": None, "neck": None, "hands": None},
    }


def normalize_user_data(raw):
    clean = default_user_data()
    if not isinstance(raw, dict):
        return clean

    profile = raw.get("profile")
    if isinstance(profile, dict):
        clean["profile"] = {
            "displayName": profile.get("displayName", "") if isinstance(profile.get("displayName"), str) else "",
            "email": profile.get("email", "") if isinstance(profile.get("email"), str) else "",
            "updatedAt": profile.get("updatedAt", "") if isinstance(profile.get("updatedAt"), str) else "",
            "lastSource": profile.get("lastSource", "") if isinstance(profile.get("lastSource"), str) else "widget",
        }

    entries = raw.get("workEntries")
    if not isinstance(entries, dict):
        entries = raw.get("entries")
    if isinstance(entries, dict):
        for k, v in entries.items():
            if isinstance(k, str) and len(k) == 10 and k[4] == "-" and k[7] == "-":
                try:
                    datetime.date.fromisoformat(k)
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        iv = int(round(v))
                        if 0 < iv <= 1440:
                            clean["workEntries"][k] = iv
                except Exception:
                    pass

    hm = raw.get("highestMilestone", 0)
    legacy_spent = raw.get("coinsSpent", 0)
    coins = raw.get("coins") if isinstance(raw.get("coins"), dict) else {}
    explicit_earned = coins.get("earned", 0)
    explicit_spent = coins.get("spent", 0)
    explicit_bonus = coins.get("bonus", 0)
    earned = max(
        int(hm) if isinstance(hm, int) and hm >= 0 else 0,
        int(explicit_earned) if isinstance(explicit_earned, int) and explicit_earned >= 0 else 0,
        total_minutes(clean["workEntries"]) // 420,
    )
    spent = max(
        int(legacy_spent) if isinstance(legacy_spent, int) and legacy_spent >= 0 else 0,
        int(explicit_spent) if isinstance(explicit_spent, int) and explicit_spent >= 0 else 0,
    )
    bonus = int(explicit_bonus) if isinstance(explicit_bonus, int) else 0
    if "bonus" not in coins and isinstance(coins.get("available"), int):
        bonus = coins["available"] - (earned - spent)
    available = max(0, earned + bonus - spent)
    clean["coins"] = {"earned": earned, "bonus": bonus, "spent": spent, "available": available}

    unlocked = raw.get("unlockedOutfits")
    if isinstance(unlocked, list):
        seen = set()
        for oid in unlocked:
            if oid in OUTFIT_BY_ID and oid not in seen:
                seen.add(oid)
                clean["unlockedOutfits"].append(oid)

    eq = raw.get("equippedItems")
    if isinstance(eq, dict):
        for slot in ("shirt", "head", "neck", "hands"):
            oid = eq.get(slot)
            if slot == "shirt" and oid == "default":
                clean["equippedItems"][slot] = "default"
            elif oid in OUTFIT_BY_ID and OUTFIT_BY_ID[oid]["slot"] == slot and oid in clean["unlockedOutfits"]:
                clean["equippedItems"][slot] = oid
    else:
        legacy = raw.get("equippedOutfit")
        if legacy in OUTFIT_BY_ID and legacy in clean["unlockedOutfits"]:
            clean["equippedItems"][OUTFIT_BY_ID[legacy]["slot"]] = legacy

    return clean


def total_minutes(entries):
    return sum(v for v in (entries or {}).values() if isinstance(v, int) and v > 0)


def format_hours(minutes, compact=False):
    m = max(0, int(minutes or 0))
    h = m // 60
    rem = m % 60
    if compact:
        if rem:
            return f"{h}h {rem}m" if h else f"{rem}m"
        return f"{h}h"
    if rem:
        return f"{h} h {rem} min"
    return f"{h} h"


def compute_stats(user_data, ref_date):
    entries = user_data.get("workEntries", {})
    iso = ref_date.isoformat()
    day_min = entries.get(iso, 0)

    week_start = ref_date - datetime.timedelta(days=ref_date.weekday())
    week_min = 0
    for i in range(7):
        d_iso = (week_start + datetime.timedelta(days=i)).isoformat()
        week_min += entries.get(d_iso, 0)

    month_prefix = f"{ref_date.year:04d}-{ref_date.month:02d}-"
    month_min = sum(v for k, v in entries.items() if k.startswith(month_prefix))

    all_min = total_minutes(entries)
    coins = max(0, user_data.get("coins", {}).get("available", 0))
    prog_min = all_min % 420
    prog_pct = int((prog_min / 420.0) * 100)
    return {
        "day_min": day_min,
        "week_min": week_min,
        "month_min": month_min,
        "all_min": all_min,
        "coins": coins,
        "prog_min": prog_min,
        "prog_pct": prog_pct,
    }


def apply_minutes_delta(user_data, date_iso, delta):
    nxt = normalize_user_data(user_data)
    prev = nxt["workEntries"].get(date_iso, 0)
    if prev + delta > 1440:
        raise ValueError("Ese día no puede superar las 24 horas.")
    new_val = max(0, min(1440, prev + delta))
    if new_val == 0:
        nxt["workEntries"].pop(date_iso, None)
    else:
        nxt["workEntries"][date_iso] = new_val
    before_m = nxt["coins"]["earned"]
    nxt["coins"]["earned"] = max(before_m, total_minutes(nxt["workEntries"]) // 420)
    earned = nxt["coins"]["earned"] - before_m
    nxt["coins"]["available"] = max(0, nxt["coins"]["earned"] + nxt["coins"]["bonus"] - nxt["coins"]["spent"])
    return nxt, earned, new_val - prev


def compute_schedule_minutes(start_str, end_str, break_min):
    try:
        sh, sm = [int(x) for x in start_str.strip().split(":")]
        eh, em = [int(x) for x in end_str.strip().split(":")]
    except Exception:
        raise ValueError("Usa formato HH:MM (ej. 09:00).")
    if not (0 <= sh <= 23 and 0 <= sm <= 59 and 0 <= eh <= 23 and 0 <= em <= 59):
        raise ValueError("Hora fuera de rango (00:00 - 23:59).")
    if not isinstance(break_min, int) or break_min < 0 or break_min > 1439:
        raise ValueError("Descanso inválido (0 a 1439 min).")
    dur = (eh * 60 + em) - (sh * 60 + sm)
    if dur <= 0:
        dur += 1440
    dur -= break_min
    if dur <= 0 or dur > 1440:
        raise ValueError("El horario y el descanso no dan un tiempo válido.")
    return dur


def pull_gacha_logic(user_data):
    nxt = normalize_user_data(user_data)
    coins = nxt["coins"]["available"]
    if coins < 1:
        raise ValueError("Aún no tienes monedas suficientes.")
    available = [o for o in OUTFITS if o["id"] not in nxt["unlockedOutfits"]]
    if not available:
        raise ValueError("¡Ya tienes todo el roperito completo!")
    prize = random.choice(available)
    nxt["coins"]["spent"] += 1
    nxt["coins"]["available"] = max(0, nxt["coins"]["earned"] + nxt["coins"]["bonus"] - nxt["coins"]["spent"])
    nxt["unlockedOutfits"].append(prize["id"])
    nxt["equippedItems"][prize["slot"]] = prize["id"]
    return nxt, prize


# --- Utilidades Windows (misma arquitectura robusta que tu widget) ---
def kill_previous_instance(old_pid):
    if not old_pid or old_pid == os.getpid():
        return
    try:
        if os.name == "nt":
            PROCESS_TERMINATE = 0x0001
            handle = ctypes.windll.kernel32.OpenProcess(PROCESS_TERMINATE, False, int(old_pid))
            if handle:
                ctypes.windll.kernel32.TerminateProcess(handle, 0)
                ctypes.windll.kernel32.CloseHandle(handle)
        else:
            os.kill(int(old_pid), signal.SIGTERM)
    except Exception:
        pass


def get_work_area():
    if os.name == "nt":
        try:
            class RECT(ctypes.Structure):
                _fields_ = [
                    ("left", ctypes.c_long),
                    ("top", ctypes.c_long),
                    ("right", ctypes.c_long),
                    ("bottom", ctypes.c_long),
                ]
            rect = RECT()
            if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
                return rect.left, rect.top, rect.right, rect.bottom
        except Exception:
            pass
    return None


def find_pythonw_exe():
    exe = sys.executable
    if exe.lower().endswith("python.exe"):
        cand = exe[:-10] + "pythonw.exe"
        if os.path.exists(cand):
            return cand
    if exe.lower().endswith("pythonw.exe") and os.path.exists(exe):
        return exe
    found = shutil.which("pythonw")
    if found and os.path.exists(found):
        return found
    return exe


def get_autostart_command():
    if getattr(sys, "frozen", False):
        return f'"{os.path.abspath(sys.executable)}"'
    pyw = find_pythonw_exe()
    script_path = os.path.abspath(__file__)
    return f'"{pyw}" "{script_path}"'


def set_windows_autostart(enable):
    if os.name != "nt":
        return False
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_PATH, 0, winreg.KEY_SET_VALUE)
        if enable:
            winreg.SetValueEx(key, REG_APP_NAME, 0, winreg.REG_SZ, get_autostart_command())
            winreg.CloseKey(key)
            return True
        else:
            try:
                winreg.DeleteValue(key, REG_APP_NAME)
            except FileNotFoundError:
                pass
            winreg.CloseKey(key)
            return False
    except Exception:
        return False


def is_windows_autostart_enabled():
    if os.name != "nt":
        return False
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_PATH, 0, winreg.KEY_READ)
        val, _ = winreg.QueryValueEx(key, REG_APP_NAME)
        winreg.CloseKey(key)
        return bool(val)
    except Exception:
        return False


def configure_win32_window_styles(hwnd, no_activate=True, topmost=True):
    if os.name != "nt" or not hwnd:
        return
    try:
        user32 = ctypes.windll.user32
        GWL_EXSTYLE = -20
        WS_EX_TOPMOST = 0x00000008
        WS_EX_TOOLWINDOW = 0x00000080
        WS_EX_NOACTIVATE = 0x08000000

        is_64 = sys.maxsize > 2**32
        if is_64:
            get_long = user32.GetWindowLongPtrW
            set_long = user32.SetWindowLongPtrW
            get_long.argtypes = [wintypes.HWND, ctypes.c_int]
            get_long.restype = ctypes.c_ssize_t
            set_long.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
            set_long.restype = ctypes.c_ssize_t
        else:
            get_long = user32.GetWindowLongW
            set_long = user32.SetWindowLongW
            get_long.argtypes = [wintypes.HWND, ctypes.c_int]
            get_long.restype = ctypes.c_long
            set_long.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
            set_long.restype = ctypes.c_long

        ex_style = get_long(hwnd, GWL_EXSTYLE)
        ex_style |= WS_EX_TOOLWINDOW
        if topmost:
            ex_style |= WS_EX_TOPMOST
        else:
            ex_style &= ~WS_EX_TOPMOST
        if no_activate:
            ex_style |= WS_EX_NOACTIVATE
        else:
            ex_style &= ~WS_EX_NOACTIVATE
        set_long(hwnd, GWL_EXSTYLE, ex_style)

        HWND_TOPMOST = wintypes.HWND(-1)
        HWND_NOTOPMOST = wintypes.HWND(-2)
        SWP_NOMOVE = 0x0002
        SWP_NOSIZE = 0x0001
        SWP_NOACTIVATE = 0x0010
        SWP_FRAMECHANGED = 0x0020
        SWP_SHOWWINDOW = 0x0040

        user32.SetWindowPos.argtypes = [
            wintypes.HWND, wintypes.HWND,
            ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
            ctypes.c_uint,
        ]
        user32.SetWindowPos.restype = wintypes.BOOL
        user32.SetWindowPos(
            hwnd, HWND_TOPMOST if topmost else HWND_NOTOPMOST,
            0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED | SWP_SHOWWINDOW,
        )
    except Exception:
        pass


# --- Cliente REST ligero para Firebase Auth + Realtime Database ---
class FirebaseClient:
    def __init__(self, api_key, db_url):
        self.api_key = api_key
        self.db_url = db_url.rstrip("/")
        self.id_token = None
        self.refresh_token = None
        self.uid = None
        self.email = None
        self.token_expiry = 0.0
        self.etag = None
        self.sync_lock = threading.RLock()

    def _http_json(self, url, method="GET", payload=None, headers=None, form_encoded=False):
        req_headers = {"Accept": "application/json"}
        data = None
        if payload is not None:
            if form_encoded:
                data = urllib.parse.urlencode(payload).encode("utf-8")
                req_headers["Content-Type"] = "application/x-www-form-urlencoded"
            else:
                data = json.dumps(payload).encode("utf-8")
                req_headers["Content-Type"] = "application/json"
        if headers:
            req_headers.update(headers)
        req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else None, dict(resp.headers)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="ignore")
            if e.code == 412:
                raise RuntimeError("ETAG_CONFLICT")
            try:
                err_json = json.loads(body)
                msg = err_json.get("error", {}).get("message") if isinstance(err_json.get("error"), dict) else err_json.get("error")
            except Exception:
                msg = body or str(e)
            raise RuntimeError(self._friendly_error(str(msg), e.code))
        except urllib.error.URLError:
            raise RuntimeError("Sin conexión a internet.")

    @staticmethod
    def _friendly_error(code_str, http_code=0):
        mapping = {
            "INVALID_EMAIL": "El correo no es válido.",
            "EMAIL_NOT_FOUND": "No existe una cuenta con ese correo.",
            "INVALID_PASSWORD": "La contraseña no es correcta.",
            "INVALID_LOGIN_CREDENTIALS": "Correo o contraseña incorrectos.",
            "USER_DISABLED": "Esta cuenta está deshabilitada.",
            "TOO_MANY_ATTEMPTS_TRY_LATER": "Demasiados intentos. Espera un poquito.",
            "Permission denied": "Permiso denegado en Firebase (revisa las reglas).",
        }
        for k, v in mapping.items():
            if k in code_str:
                return v
        if http_code == 401:
            return "Sesión caducada. Inicia sesión de nuevo."
        return code_str

    def sign_in(self, email, password):
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={self.api_key}"
        data, _ = self._http_json(
            url, method="POST",
            payload={"email": email.strip(), "password": password, "returnSecureToken": True},
        )
        self.id_token = data["idToken"]
        self.refresh_token = data["refreshToken"]
        self.uid = data["localId"]
        self.email = data.get("email", email.strip())
        expires_in = int(data.get("expiresIn", 3600))
        self.token_expiry = datetime.datetime.now().timestamp() + max(60, expires_in - 120)
        return self.session_dict()

    def refresh_session(self, refresh_token, email=None):
        url = f"https://securetoken.googleapis.com/v1/token?key={self.api_key}"
        data, _ = self._http_json(
            url, method="POST",
            payload={"grant_type": "refresh_token", "refresh_token": refresh_token},
            form_encoded=True,
        )
        self.id_token = data["id_token"]
        self.refresh_token = data["refresh_token"]
        self.uid = data["user_id"]
        if email:
            self.email = email
        expires_in = int(data.get("expires_in", 3600))
        self.token_expiry = datetime.datetime.now().timestamp() + max(60, expires_in - 120)
        return self.session_dict()

    def ensure_token(self):
        now = datetime.datetime.now().timestamp()
        if self.id_token and now < self.token_expiry:
            return
        if self.refresh_token:
            self.refresh_session(self.refresh_token, self.email)
        else:
            raise RuntimeError("Inicia sesión para sincronizar.")

    def session_dict(self):
        return {"refresh_token": self.refresh_token, "uid": self.uid, "email": self.email}

    def fetch_user_data(self):
        self.ensure_token()
        url = f"{self.db_url}/users/{self.uid}.json?auth={urllib.parse.quote(self.id_token)}"
        with self.sync_lock:
            data, headers = self._http_json(url, method="GET")
            self.etag = next((value for key, value in headers.items() if key.lower() == "etag"), None)
            clean = normalize_user_data(data)
            clean["profile"]["email"] = clean["profile"]["email"] or self.email or ""
            clean["profile"]["displayName"] = clean["profile"]["displayName"] or (clean["profile"]["email"].split("@")[0] if clean["profile"]["email"] else "")
            clean["profile"]["lastSource"] = clean["profile"]["lastSource"] or "widget"
            return clean

    def save_user_data(self, user_data):
        self.ensure_token()
        clean = normalize_user_data(user_data)
        clean["profile"]["email"] = clean["profile"]["email"] or self.email or ""
        clean["profile"]["displayName"] = clean["profile"]["displayName"] or (clean["profile"]["email"].split("@")[0] if clean["profile"]["email"] else "")
        clean["profile"]["updatedAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        clean["profile"]["lastSource"] = "widget"
        url = f"{self.db_url}/users/{self.uid}.json?auth={urllib.parse.quote(self.id_token)}"
        headers = {"If-Match": self.etag} if self.etag else {}
        with self.sync_lock:
            try:
                saved, response_headers = self._http_json(url, method="PUT", payload=clean, headers=headers)
                self.etag = next((value for key, value in response_headers.items() if key.lower() == "etag"), self.etag)
                return normalize_user_data(saved if isinstance(saved, dict) else clean)
            except RuntimeError as exc:
                if "ETAG_CONFLICT" in str(exc):
                    raise RuntimeError("Los datos cambiaron en otro dispositivo. Se volverá a intentar.")
                raise


# --- Dibujo Pixel-Art súper kawaii de Michi (con su ropita real equipada) ---
def draw_michi_pixel_art(canvas, user_data, frame, has_coin=False, px=2, bg_color="#fff0f6"):
    canvas.delete("all")
    cw = int(canvas.cget("width"))
    ch = int(canvas.cget("height"))
    canvas.create_rectangle(0, 0, cw, ch, fill=bg_color, outline="")

    eq = user_data.get("equippedItems", {})
    shirt_item = OUTFIT_BY_ID.get(eq.get("shirt"))
    head_item = OUTFIT_BY_ID.get(eq.get("head"))
    neck_item = OUTFIT_BY_ID.get(eq.get("neck"))

    shirt_col = shirt_item["shirt"] if shirt_item else "#f0a7c7"
    hat_col = head_item["hat"] if head_item else None
    headwear = head_item.get("headwear") if head_item else None
    neck_col = neck_item["accent"] if neck_item else None

    bob = 1 if (frame % 4 in (1, 2)) else 0
    blink = (frame % 12 == 0)

    def put(gx, gy, color, w=1, h=1):
        canvas.create_rectangle(
            gx * px, (gy + bob) * px, (gx + w) * px, (gy + h + bob) * px,
            fill=color, outline=""
        )

    # Fondo estrellitas kawaii
    if frame % 2 == 0:
        canvas.create_rectangle(2 * px, 3 * px, 3 * px, 4 * px, fill="#f3a8c8", outline="")
        canvas.create_rectangle(22 * px, 5 * px, 23 * px, 6 * px, fill="#d7b5f0", outline="")
    else:
        canvas.create_rectangle(3 * px, 2 * px, 4 * px, 3 * px, fill="#f7c86b", outline="")
        canvas.create_rectangle(21 * px, 3 * px, 22 * px, 4 * px, fill="#f3a8c8", outline="")

    outline = "#6d455f"
    fur = "#f5dfc2"
    fur_light = "#fff9ee"
    ear_pink = "#ffb5ce"
    blush = "#ff8fb5"

    # Orejitas
    put(6, 2, outline, 2, 1)
    put(5, 3, outline, 1, 3)
    put(6, 3, fur, 2, 3)
    put(6, 4, ear_pink, 1, 2)
    put(8, 3, outline, 1, 2)

    put(16, 2, outline, 2, 1)
    put(18, 3, outline, 1, 3)
    put(16, 3, fur, 2, 3)
    put(17, 4, ear_pink, 1, 2)
    put(15, 3, outline, 1, 2)

    # Cabeza redondeada
    put(7, 4, outline, 10, 1)
    put(5, 5, outline, 14, 7)
    put(6, 5, fur, 12, 6)
    put(7, 8, fur_light, 10, 3)
    put(6, 11, outline, 12, 1)

    # Ojitos kawaii (parpadeo)
    if blink:
        put(8, 8, outline, 2, 1)
        put(14, 8, outline, 2, 1)
    else:
        put(8, 7, "#3a2538", 2, 2)
        put(14, 7, "#3a2538", 2, 2)
        put(8, 7, "#ffffff", 1, 1)
        put(14, 7, "#ffffff", 1, 1)

    # Mofletes y naricita
    put(6, 9, blush, 2, 1)
    put(16, 9, blush, 2, 1)
    put(11, 9, "#dc7b9c", 2, 1)

    # Ropita (cuerpo)
    put(7, 12, outline, 10, 5)
    put(8, 12, shirt_col, 8, 4)
    put(9, 13, "#ffffff", 1, 1)
    put(14, 13, "#ffffff", 1, 1)

    # Colita meneándose
    tail_x = 18 if (frame % 4 < 2) else 19
    put(17, 14, "#d9a279", 2, 1)
    put(tail_x, 12, "#d9a279", 1, 2)

    # Accesorio cuello (bufanda / lazo / collar)
    if neck_col:
        put(8, 11, neck_col, 8, 2)
        put(11, 12, "#ffe599", 2, 1)

    # Accesorio cabeza (corona / tiara / gorro / gorra)
    if hat_col:
        if headwear in ("crown", "tiara"):
            put(9, 2, hat_col, 1, 2)
            put(11, 1, hat_col, 2, 3)
            put(14, 2, hat_col, 1, 2)
            put(9, 3, hat_col, 6, 2)
            put(11, 2, "#fff5c0", 2, 1)
        elif headwear == "cap":
            put(7, 3, hat_col, 10, 2)
            put(6, 4, hat_col, 13, 1)
        else:  # beanie
            put(7, 3, hat_col, 10, 2)
            put(11, 2, "#fff7fb", 2, 1)

    # Monedita flotante si tiene tirada lista
    if has_coin:
        cy = 1 if (frame % 2 == 0) else 2
        canvas.create_oval(
            20 * px, cy * px, 23 * px, (cy + 3) * px,
            fill="#ffd66b", outline="#c9902b", width=1
        )


class ElenaKawaiiWidget:
    def __init__(self, root):
        self.root = root
        self.local_state = self.load_local_state()
        kill_previous_instance(self.local_state.get("pid"))
        self.local_state["pid"] = os.getpid()
        self.save_local_state()

        self.fb = FirebaseClient(FIREBASE_API_KEY, FIREBASE_DB_URL)
        self.user_data = normalize_user_data(self.local_state.get("cached_user_data"))
        self.current_date = datetime.date.today()
        self.pinned = bool(self.local_state.get("pinned", True))
        self.docked = bool(self.local_state.get("start_docked", True))
        self.quick_minutes = 30
        self.active_tab = "quick"
        self.anim_frame = 0
        self.is_busy = False
        self.connected = False
        self._drag_moved = False
        self.sync_generation = 0

        # Auto-arranque activado por defecto en Windows
        if "autostart_reg" not in self.local_state:
            self.local_state["autostart_reg"] = set_windows_autostart(True)
            self.save_local_state()
        elif self.local_state.get("autostart_reg"):
            set_windows_autostart(True)

        # Paleta Súper Kawaii (idéntica a Elena · Mi calendario)
        self.c_bg = "#fff4f8"
        self.c_card = "#fffdfd"
        self.c_soft = "#fbe5ef"
        self.c_soft2 = "#f4ecff"
        self.c_cream = "#fff6df"
        self.c_border = "#f1c8dc"
        self.c_pink = "#dc86ae"
        self.c_pink_dark = "#a84e7b"
        self.c_ink = "#593e58"
        self.c_muted = "#9b809a"
        self.c_ok = "#6ea17d"
        self.c_warn = "#d6a34f"
        self.c_err = "#cf6c7c"
        self.c_bar = "#fce7f1"

        self.font_ui = "Segoe UI"
        self.dock_w = 224
        self.dock_h = 40
        self.exp_w = 344
        self.exp_h = 476

        self.setup_window()
        self.build_dock_ui()
        self.build_expanded_ui()
        self.apply_mode(initial=True)
        self.refresh_ui()
        self.animate_loop()

        self.root.after(150, self.keep_z_order_loop)
        self.root.after(250, self.try_auto_login)
        self.root.after(45000, self.periodic_sync_loop)

    # --- Persistencia local ---
    def load_local_state(self):
        if os.path.exists(STATE_FILE):
            try:
                with open(STATE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"pinned": True, "start_docked": True, "dock_pos": None}

    def save_local_state(self):
        try:
            with open(STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.local_state, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    # --- Ventana y capa Z en Windows 11 ---
    def get_hwnd(self):
        if os.name != "nt":
            return None
        try:
            wid = self.root.winfo_id()
            parent = ctypes.windll.user32.GetParent(wid)
            return parent if parent else wid
        except Exception:
            return None

    def enforce_z_order(self, update_styles=False):
        stay_top = self.docked or self.pinned
        if stay_top:
            try:
                self.root.attributes("-topmost", True)
            except Exception:
                pass
        if os.name != "nt":
            return
        hwnd = self.get_hwnd()
        if not hwnd:
            return
        if update_styles:
            configure_win32_window_styles(hwnd, no_activate=self.docked, topmost=stay_top)
        elif stay_top:
            try:
                user32 = ctypes.windll.user32
                user32.SetWindowPos(hwnd, wintypes.HWND(-1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010 | 0x0040)
            except Exception:
                pass

    def keep_z_order_loop(self):
        try:
            if self.docked or self.pinned:
                self.enforce_z_order(update_styles=False)
            self.root.after(150, self.keep_z_order_loop)
        except Exception:
            pass

    def get_default_dock_pos(self):
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        wa = get_work_area()
        if wa:
            _, _, right, bottom = wa
            tb_h = max(40, screen_h - bottom)
        else:
            right = screen_w
            bottom = screen_h - 48
            tb_h = 48
        x = max(100, right - 290 - self.dock_w)
        y = bottom + max(2, (tb_h - self.dock_h) // 2)
        return x, y

    def get_dock_pos(self):
        pos = self.local_state.get("dock_pos")
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        if isinstance(pos, list) and len(pos) == 2 and 0 <= pos[0] <= screen_w - 60 and 0 <= pos[1] <= screen_h - 20:
            return pos[0], pos[1]
        x, y = self.get_default_dock_pos()
        self.local_state["dock_pos"] = [x, y]
        self.save_local_state()
        return x, y

    def setup_window(self):
        self.root.title("Elena & Michi · Mis Horitas")
        self.root.configure(bg=self.c_bg)
        self.root.overrideredirect(True)
        self.root.attributes("-alpha", 0.98)
        self.root.attributes("-topmost", True)
        if os.name == "nt":
            try:
                self.root.attributes("-toolwindow", True)
            except Exception:
                pass
        self.root.bind("<FocusOut>", lambda e: self.root.after(25, self.enforce_z_order))
        self.root.bind("<Map>", lambda e: self.root.after(25, lambda: self.enforce_z_order(True)))

    # --- UI MODO BARRA (CÁPSULA KAWAII) ---
    def build_dock_ui(self):
        self.dock_frame = tk.Frame(
            self.root, bg="#fff5fa",
            highlightbackground=self.c_pink, highlightthickness=2, cursor="hand2"
        )
        self.dock_canvas = tk.Canvas(
            self.dock_frame, width=48, height=36, bg="#fff0f6",
            bd=0, highlightthickness=0, cursor="hand2"
        )
        self.dock_canvas.pack(side="left", padx=(2, 6), pady=0)

        info_col = tk.Frame(self.dock_frame, bg="#fff5fa", cursor="hand2")
        info_col.pack(side="left", fill="both", expand=True, padx=(0, 6), pady=2)

        self.dock_top_lbl = tk.Label(
            info_col, text="🌸 Hoy: 0h", bg="#fff5fa", fg=self.c_pink_dark,
            font=(self.font_ui, 8, "bold"), anchor="w", cursor="hand2"
        )
        self.dock_top_lbl.pack(fill="x")

        sub_row = tk.Frame(info_col, bg="#fff5fa", cursor="hand2")
        sub_row.pack(fill="x")

        self.dock_sub_lbl = tk.Label(
            sub_row, text="🪙 0 · 0% · Abrir", bg="#fff5fa", fg=self.c_muted,
            font=(self.font_ui, 7, "bold"), anchor="w", cursor="hand2"
        )
        self.dock_sub_lbl.pack(side="left")

        tk.Label(
            sub_row, text="▲", bg="#fff5fa", fg=self.c_pink,
            font=(self.font_ui, 7, "bold"), cursor="hand2"
        ).pack(side="right")

        for w in (self.dock_frame, self.dock_canvas, info_col, self.dock_top_lbl, sub_row, self.dock_sub_lbl):
            w.bind("<Button-1>", self.on_dock_press)
            w.bind("<B1-Motion>", self.on_dock_drag)
            w.bind("<ButtonRelease-1>", self.on_dock_release)

    def on_dock_press(self, event):
        self._drag_x = event.x
        self._drag_y = event.y
        self._drag_moved = False

    def on_dock_drag(self, event):
        dx = event.x - self._drag_x
        dy = event.y - self._drag_y
        if abs(dx) > 4 or abs(dy) > 4:
            self._drag_moved = True
        if self._drag_moved:
            nx = self.root.winfo_x() + dx
            ny = self.root.winfo_y() + dy
            self.root.geometry(f"{self.dock_w}x{self.dock_h}+{nx}+{ny}")
            self.local_state["dock_pos"] = [nx, ny]

    def on_dock_release(self, event):
        if self._drag_moved:
            self.save_local_state()
        else:
            self.expand_widget()

    def snap_dock_to_taskbar(self):
        x, y = self.get_default_dock_pos()
        self.local_state["dock_pos"] = [x, y]
        self.save_local_state()
        if self.docked:
            self.root.geometry(f"{self.dock_w}x{self.dock_h}+{x}+{y}")
            self.enforce_z_order(update_styles=True)
        else:
            self.dock_widget()

    # --- UI MODO DESPLEGADO SÚPER KAWAII ---
    def build_expanded_ui(self):
        self.outer = tk.Frame(
            self.root, bg=self.c_bg,
            highlightbackground=self.c_pink, highlightthickness=2
        )

        # Barra de título kawaii
        tbar = tk.Frame(self.outer, bg=self.c_bar, height=30)
        tbar.pack(fill="x")
        tbar.pack_propagate(False)
        tbar.bind("<Button-1>", self.start_exp_drag)
        tbar.bind("<B1-Motion>", self.do_exp_drag)

        self.sync_dot = tk.Canvas(tbar, width=12, height=12, bg=self.c_bar, bd=0, highlightthickness=0)
        self.sync_dot.pack(side="left", padx=(8, 3))
        self.sync_oval = self.sync_dot.create_oval(2, 2, 10, 10, fill=self.c_warn, outline="")

        title_lbl = tk.Label(
            tbar, text="🌸 Elena & Michi", bg=self.c_bar, fg=self.c_pink_dark,
            font=(self.font_ui, 9, "bold"), cursor="fleur"
        )
        title_lbl.pack(side="left", padx=(0, 4))
        title_lbl.bind("<Button-1>", self.start_exp_drag)
        title_lbl.bind("<B1-Motion>", self.do_exp_drag)

        self.auto_btn = tk.Button(
            tbar, text="AUTO:ON", command=self.toggle_autostart,
            bg="#fff8fb", fg=self.c_pink_dark, activebackground=self.c_soft,
            bd=0, font=(self.font_ui, 7, "bold"), padx=5, pady=1, cursor="hand2"
        )
        self.auto_btn.pack(side="left", padx=2, pady=5)
        self.update_auto_btn()

        tk.Button(
            tbar, text="✕", command=self.root.destroy,
            bg=self.c_bar, fg=self.c_muted, activebackground=self.c_err, activeforeground="#ffffff",
            bd=0, font=(self.font_ui, 9, "bold"), padx=6, cursor="hand2"
        ).pack(side="right", fill="y")

        tk.Button(
            tbar, text="▼ BARRA", command=self.dock_widget,
            bg=self.c_pink, fg="#ffffff", activebackground=self.c_pink_dark, activeforeground="#ffffff",
            bd=0, font=(self.font_ui, 7, "bold"), padx=6, cursor="hand2"
        ).pack(side="right", fill="y", padx=(2, 2))

        self.pin_btn = tk.Button(
            tbar, text="📌" if self.pinned else "📍", command=self.toggle_pin,
            bg=self.c_bar, fg=self.c_pink_dark if self.pinned else self.c_muted,
            activebackground=self.c_soft, bd=0, font=(self.font_ui, 8), padx=4, cursor="hand2"
        )
        self.pin_btn.pack(side="right", fill="y")

        tk.Button(
            tbar, text="↘", command=self.snap_dock_to_taskbar,
            bg=self.c_bar, fg=self.c_muted, activebackground=self.c_soft,
            bd=0, font=(self.font_ui, 8, "bold"), padx=4, cursor="hand2"
        ).pack(side="right", fill="y")

        tk.Button(
            tbar, text="🌐", command=lambda: webbrowser.open(WEB_APP_URL),
            bg=self.c_bar, fg=self.c_pink_dark, activebackground=self.c_soft,
            bd=0, font=(self.font_ui, 8), padx=4, cursor="hand2"
        ).pack(side="right", fill="y")

        # Contenedor dinámico (Login o App principal)
        self.content_holder = tk.Frame(self.outer, bg=self.c_bg)
        self.content_holder.pack(fill="both", expand=True, padx=10, pady=(6, 8))

        self._build_login_panel()
        self._build_main_panel()

        # Barra inferior de estado / toast
        self.toast_lbl = tk.Label(
            self.outer, text="✨ Conectando con tu rinconcito...", bg="#fff0f6", fg=self.c_muted,
            font=(self.font_ui, 8), anchor="w", padx=10, pady=4
        )
        self.toast_lbl.pack(fill="x", side="bottom")

    def _build_login_panel(self):
        self.login_frame = tk.Frame(
            self.content_holder, bg=self.c_card,
            highlightbackground=self.c_border, highlightthickness=1
        )
        tk.Label(
            self.login_frame, text="🐾 ¡Hola, Elena!", bg=self.c_card, fg=self.c_pink_dark,
            font=(self.font_ui, 13, "bold")
        ).pack(pady=(24, 4))

        tk.Label(
            self.login_frame,
            text="Inicia sesión una sola vez con tu cuenta\nde la web para sincronizar tus horas y Michi ♡",
            bg=self.c_card, fg=self.c_muted, font=(self.font_ui, 8), justify="center"
        ).pack(pady=(0, 14))

        form = tk.Frame(self.login_frame, bg=self.c_card)
        form.pack(fill="x", padx=22)

        tk.Label(form, text="Correo electrónico", bg=self.c_card, fg=self.c_ink, font=(self.font_ui, 8, "bold"), anchor="w").pack(fill="x")
        self.email_entry = tk.Entry(
            form, bg="#fffafd", fg=self.c_ink, insertbackground=self.c_pink_dark,
            bd=0, font=(self.font_ui, 9), highlightthickness=1,
            highlightbackground=self.c_border, highlightcolor=self.c_pink
        )
        self.email_entry.pack(fill="x", ipady=5, pady=(2, 10))
        saved_email = self.local_state.get("session", {}).get("email", "")
        if saved_email:
            self.email_entry.insert(0, saved_email)

        tk.Label(form, text="Contraseña", bg=self.c_card, fg=self.c_ink, font=(self.font_ui, 8, "bold"), anchor="w").pack(fill="x")
        self.pass_entry = tk.Entry(
            form, show="•", bg="#fffafd", fg=self.c_ink, insertbackground=self.c_pink_dark,
            bd=0, font=(self.font_ui, 9), highlightthickness=1,
            highlightbackground=self.c_border, highlightcolor=self.c_pink
        )
        self.pass_entry.pack(fill="x", ipady=5, pady=(2, 10))
        self.pass_entry.bind("<Return>", lambda e: self.do_login())

        self.login_err_lbl = tk.Label(
            form, text="", bg=self.c_card, fg=self.c_err,
            font=(self.font_ui, 8, "bold"), wraplength=260, justify="center"
        )
        self.login_err_lbl.pack(fill="x", pady=(0, 8))

        self.login_btn = tk.Button(
            form, text="Entrar a mi rinconcito ♡", command=self.do_login,
            bg=self.c_pink, fg="#ffffff", activebackground=self.c_pink_dark, activeforeground="#ffffff",
            bd=0, font=(self.font_ui, 9, "bold"), pady=7, cursor="hand2"
        )
        self.login_btn.pack(fill="x")

        tk.Label(
            self.login_frame, text="Se guardará tu sesión automáticamente ✨",
            bg=self.c_card, fg=self.c_muted, font=(self.font_ui, 7)
        ).pack(pady=(12, 0))

    def _build_main_panel(self):
        self.main_frame = tk.Frame(self.content_holder, bg=self.c_bg)

        # 1. Tarjeta superior de Michi + Progreso + Monedas
        michi_card = tk.Frame(
            self.main_frame, bg=self.c_card,
            highlightbackground=self.c_border, highlightthickness=1
        )
        michi_card.pack(fill="x", pady=(0, 6))

        top_m = tk.Frame(michi_card, bg=self.c_card)
        top_m.pack(fill="x", padx=8, pady=(6, 4))

        self.michi_mini_canvas = tk.Canvas(
            top_m, width=52, height=40, bg="#fff0f6",
            bd=0, highlightthickness=1, highlightbackground="#f6dce9"
        )
        self.michi_mini_canvas.pack(side="left", padx=(0, 8))

        m_info = tk.Frame(top_m, bg=self.c_card)
        m_info.pack(side="left", fill="both", expand=True)

        m_head = tk.Frame(m_info, bg=self.c_card)
        m_head.pack(fill="x")

        tk.Label(
            m_head, text="Michi 🐾", bg=self.c_card, fg=self.c_ink,
            font=(self.font_ui, 9, "bold")
        ).pack(side="left")

        self.coin_badge = tk.Label(
            m_head, text="🪙 0", bg=self.c_cream, fg="#927031",
            font=(self.font_ui, 8, "bold"), padx=7, pady=1,
            highlightbackground="#f5dda1", highlightthickness=1
        )
        self.coin_badge.pack(side="right")

        self.outfit_lbl = tk.Label(
            m_info, text="Suéter de inicio · 0/30", bg=self.c_card, fg=self.c_muted,
            font=(self.font_ui, 7), anchor="w"
        )
        self.outfit_lbl.pack(fill="x", pady=(2, 2))

        self.prog_lbl = tk.Label(
            m_info, text="0 h de 7 h para la próxima moneda", bg=self.c_card, fg=self.c_pink_dark,
            font=(self.font_ui, 7, "bold"), anchor="w"
        )
        self.prog_lbl.pack(fill="x")

        prog_wrap = tk.Frame(michi_card, bg=self.c_card)
        prog_wrap.pack(fill="x", padx=8, pady=(0, 6))

        self.prog_canvas = tk.Canvas(prog_wrap, height=8, bg="#f3dde8", bd=0, highlightthickness=0)
        self.prog_canvas.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.gacha_btn = tk.Button(
            prog_wrap, text="🎁 Cápsula", command=self.do_gacha,
            bg=self.c_pink, fg="#ffffff", activebackground=self.c_pink_dark, activeforeground="#ffffff",
            disabledforeground="#f5e6ee", bd=0, font=(self.font_ui, 7, "bold"), padx=7, pady=1, cursor="hand2"
        )
        self.gacha_btn.pack(side="right")

        # 2. Selector de día
        nav_row = tk.Frame(self.main_frame, bg=self.c_bg)
        nav_row.pack(fill="x", pady=(0, 6))

        nav_btn_cfg = dict(
            bg=self.c_card, fg=self.c_pink_dark, activebackground=self.c_soft,
            bd=0, font=(self.font_ui, 8, "bold"), padx=7, pady=2, cursor="hand2",
            highlightbackground=self.c_border, highlightthickness=1
        )
        tk.Button(nav_row, text="‹", command=lambda: self.shift_day(-1), **nav_btn_cfg).pack(side="left")
        tk.Button(nav_row, text="Hoy", command=self.go_today, **nav_btn_cfg).pack(side="left", padx=3)
        tk.Button(nav_row, text="›", command=lambda: self.shift_day(1), **nav_btn_cfg).pack(side="left")

        self.date_lbl = tk.Label(
            nav_row, text="", bg=self.c_bg, fg=self.c_ink,
            font=(self.font_ui, 9, "bold")
        )
        self.date_lbl.pack(side="left", padx=(8, 0))

        tk.Button(
            nav_row, text="↻", command=self.manual_sync,
            bg=self.c_card, fg=self.c_pink_dark, activebackground=self.c_soft,
            bd=0, font=(self.font_ui, 9, "bold"), padx=6, pady=1, cursor="hand2",
            highlightbackground=self.c_border, highlightthickness=1
        ).pack(side="right")

        # 3. Tarjetas de consulta (Día / Semana / Mes)
        stats_row = tk.Frame(self.main_frame, bg=self.c_bg)
        stats_row.pack(fill="x", pady=(0, 7))
        for i in range(3):
            stats_row.columnconfigure(i, weight=1, uniform="stat")

        self.stat_day_lbl, self.stat_day_val = self._make_stat_box(stats_row, 0, "Hoy", "#fff0f6", "#f2cde0")
        self.stat_week_lbl, self.stat_week_val = self._make_stat_box(stats_row, 1, "Semana", self.c_soft2, "#dfd1f7")
        self.stat_month_lbl, self.stat_month_val = self._make_stat_box(stats_row, 2, "Este mes", self.c_cream, "#f3dfb0")

        # 4. Tarjeta de añadir/modificar horas (3 pestañas como en la web)
        entry_card = tk.Frame(
            self.main_frame, bg=self.c_card,
            highlightbackground=self.c_border, highlightthickness=1
        )
        entry_card.pack(fill="both", expand=True)

        tab_bar = tk.Frame(entry_card, bg="#faf1f7", padx=3, pady=3)
        tab_bar.pack(fill="x", padx=8, pady=(8, 6))
        for i in range(3):
            tab_bar.columnconfigure(i, weight=1, uniform="tab")

        self.tab_buttons = {}
        for idx, (key, title) in enumerate([("quick", "⚡ Rápido"), ("schedule", "🕒 Horario"), ("manual", "✏️ Manual")]):
            b = tk.Button(
                tab_bar, text=title, command=lambda k=key: self.switch_tab(k),
                bd=0, font=(self.font_ui, 8, "bold"), pady=4, cursor="hand2"
            )
            b.grid(row=0, column=idx, sticky="ew", padx=2)
            self.tab_buttons[key] = b

        self.tab_body = tk.Frame(entry_card, bg=self.c_card)
        self.tab_body.pack(fill="both", expand=True, padx=10, pady=(2, 8))

        # Pestaña Rápido
        self.panel_quick = tk.Frame(self.tab_body, bg=self.c_card)
        tk.Label(
            self.panel_quick, text="Elige cuánto quieres sumar o restar hoy:",
            bg=self.c_card, fg=self.c_muted, font=(self.font_ui, 8), anchor="w"
        ).pack(fill="x", pady=(2, 6))

        dur_row = tk.Frame(self.panel_quick, bg=self.c_card)
        dur_row.pack(fill="x", pady=(0, 10))
        self.dur_buttons = {}
        for mins, lbl in [(15, "15 min"), (30, "30 min"), (60, "1 hora"), (120, "2 horas")]:
            b = tk.Button(
                dur_row, text=lbl, command=lambda m=mins: self.select_quick_minutes(m),
                bd=0, font=(self.font_ui, 8, "bold"), padx=9, pady=4, cursor="hand2",
                highlightthickness=1
            )
            b.pack(side="left", padx=(0, 5))
            self.dur_buttons[mins] = b

        act_row = tk.Frame(self.panel_quick, bg=self.c_card)
        act_row.pack(fill="x", pady=(2, 0))
        act_row.columnconfigure(0, weight=1)
        act_row.columnconfigure(1, weight=1)

        self.btn_quick_add = tk.Button(
            act_row, text="＋ Añadir 30 min", command=lambda: self.submit_delta(self.quick_minutes),
            bg=self.c_pink, fg="#ffffff", activebackground=self.c_pink_dark, activeforeground="#ffffff",
            bd=0, font=(self.font_ui, 9, "bold"), pady=8, cursor="hand2"
        )
        self.btn_quick_add.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        self.btn_quick_sub = tk.Button(
            act_row, text="− Restar 30 min", command=lambda: self.submit_delta(-self.quick_minutes),
            bg=self.c_soft2, fg="#775894", activebackground="#e6d9fa",
            bd=0, font=(self.font_ui, 9, "bold"), pady=8, cursor="hand2"
        )
        self.btn_quick_sub.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # Pestaña Horario
        self.panel_schedule = tk.Frame(self.tab_body, bg=self.c_card)
        tk.Label(
            self.panel_schedule, text="Descuenta el descanso automáticamente:",
            bg=self.c_card, fg=self.c_muted, font=(self.font_ui, 8), anchor="w"
        ).pack(fill="x", pady=(2, 6))

        s_grid = tk.Frame(self.panel_schedule, bg=self.c_card)
        s_grid.pack(fill="x", pady=(0, 10))
        for i in range(3):
            s_grid.columnconfigure(i, weight=1, uniform="sf")

        self.e_start = self._make_input_field(s_grid, 0, "Empiezo", "09:00")
        self.e_end = self._make_input_field(s_grid, 1, "Termino", "17:00")
        self.e_break = self._make_input_field(s_grid, 2, "Descanso (m)", "30")

        tk.Button(
            self.panel_schedule, text="🌸 Guardar horario", command=self.submit_schedule,
            bg=self.c_pink, fg="#ffffff", activebackground=self.c_pink_dark, activeforeground="#ffffff",
            bd=0, font=(self.font_ui, 9, "bold"), pady=8, cursor="hand2"
        ).pack(fill="x")

        # Pestaña Manual
        self.panel_manual = tk.Frame(self.tab_body, bg=self.c_card)
        tk.Label(
            self.panel_manual, text="Introduce el tiempo exacto a sumar o restar:",
            bg=self.c_card, fg=self.c_muted, font=(self.font_ui, 8), anchor="w"
        ).pack(fill="x", pady=(2, 6))

        m_grid = tk.Frame(self.panel_manual, bg=self.c_card)
        m_grid.pack(fill="x", pady=(0, 10))
        m_grid.columnconfigure(0, weight=1)
        m_grid.columnconfigure(1, weight=1)
        self.e_hours = self._make_input_field(m_grid, 0, "Horas", "1")
        self.e_mins = self._make_input_field(m_grid, 1, "Minutos", "0")

        m_act = tk.Frame(self.panel_manual, bg=self.c_card)
        m_act.pack(fill="x")
        m_act.columnconfigure(0, weight=1)
        m_act.columnconfigure(1, weight=1)

        tk.Button(
            m_act, text="＋ Sumar tiempo", command=lambda: self.submit_manual(1),
            bg=self.c_pink, fg="#ffffff", activebackground=self.c_pink_dark, activeforeground="#ffffff",
            bd=0, font=(self.font_ui, 9, "bold"), pady=8, cursor="hand2"
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4))

        tk.Button(
            m_act, text="− Restar tiempo", command=lambda: self.submit_manual(-1),
            bg=self.c_soft2, fg="#775894", activebackground="#e6d9fa",
            bd=0, font=(self.font_ui, 9, "bold"), pady=8, cursor="hand2"
        ).grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # Pie compacto con cuenta y logout
        foot_row = tk.Frame(self.main_frame, bg=self.c_bg)
        foot_row.pack(fill="x", pady=(6, 0))

        self.account_lbl = tk.Label(
            foot_row, text="", bg=self.c_bg, fg=self.c_muted,
            font=(self.font_ui, 7), anchor="w"
        )
        self.account_lbl.pack(side="left")

        tk.Button(
            foot_row, text="Cambiar cuenta", command=self.do_logout,
            bg=self.c_bg, fg=self.c_pink_dark, activebackground=self.c_soft,
            bd=0, font=(self.font_ui, 7, "underline"), cursor="hand2"
        ).pack(side="right")

        self.select_quick_minutes(30)
        self.switch_tab("quick")

    def _make_stat_box(self, parent, col, title, bg, border):
        box = tk.Frame(parent, bg=bg, highlightbackground=border, highlightthickness=1, padx=6, pady=5)
        box.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 3, 0 if col == 2 else 3))
        lbl = tk.Label(box, text=title, bg=bg, fg=self.c_muted, font=(self.font_ui, 7, "bold"), anchor="w")
        lbl.pack(fill="x")
        val = tk.Label(box, text="0 h", bg=bg, fg=self.c_ink, font=(self.font_ui, 11, "bold"), anchor="w")
        val.pack(fill="x")
        return lbl, val

    def _make_input_field(self, parent, col, label, default_val):
        f = tk.Frame(parent, bg=self.c_card)
        f.grid(row=0, column=col, sticky="ew", padx=3)
        tk.Label(f, text=label, bg=self.c_card, fg=self.c_muted, font=(self.font_ui, 7, "bold"), anchor="w").pack(fill="x")
        e = tk.Entry(
            f, bg="#fffafd", fg=self.c_ink, insertbackground=self.c_pink_dark,
            bd=0, font=(self.font_ui, 9, "bold"), justify="center",
            highlightthickness=1, highlightbackground=self.c_border, highlightcolor=self.c_pink
        )
        e.pack(fill="x", ipady=4, pady=(2, 0))
        e.insert(0, default_val)
        return e

    def show_login_view(self):
        self.main_frame.pack_forget()
        self.login_frame.pack(fill="both", expand=True)

    def show_main_view(self):
        self.login_frame.pack_forget()
        self.main_frame.pack(fill="both", expand=True)

    # --- Interacciones UI ---
    def start_exp_drag(self, event):
        self._exp_drag_x = event.x
        self._exp_drag_y = event.y

    def do_exp_drag(self, event):
        nx = self.root.winfo_x() + (event.x - self._exp_drag_x)
        ny = self.root.winfo_y() + (event.y - self._exp_drag_y)
        self.root.geometry(f"{self.exp_w}x{self.exp_h}+{nx}+{ny}")

    def apply_mode(self, initial=False):
        dx, dy = self.get_dock_pos()
        screen_w = self.root.winfo_screenwidth()
        wa = get_work_area()
        work_bottom = wa[3] if wa else (self.root.winfo_screenheight() - 48)

        if self.docked:
            self.outer.pack_forget()
            self.dock_frame.pack(fill="both", expand=True)
            self.root.attributes("-topmost", True)
            self.root.geometry(f"{self.dock_w}x{self.dock_h}+{dx}+{dy}")
            self.root.update_idletasks()
            self.enforce_z_order(update_styles=True)
        else:
            self.dock_frame.pack_forget()
            self.outer.pack(fill="both", expand=True)
            self.root.attributes("-topmost", self.pinned)
            ex = min(max(10, dx - (self.exp_w - self.dock_w) // 2), screen_w - self.exp_w - 10)
            ey = max(10, work_bottom - self.exp_h - 6)
            self.root.geometry(f"{self.exp_w}x{self.exp_h}+{ex}+{ey}")
            self.root.update_idletasks()
            self.enforce_z_order(update_styles=True)
            self.root.lift()
            if self.connected or self.fb.refresh_token:
                self.show_main_view()
            else:
                self.show_login_view()

    def expand_widget(self):
        self.docked = False
        self.apply_mode()
        self.refresh_ui()

    def dock_widget(self):
        self.docked = True
        self.apply_mode()
        self.refresh_ui()

    def toggle_pin(self):
        self.pinned = not self.pinned
        self.local_state["pinned"] = self.pinned
        if not self.docked:
            self.root.attributes("-topmost", self.pinned)
            self.enforce_z_order(update_styles=True)
        self.pin_btn.config(
            text="📌" if self.pinned else "📍",
            fg=self.c_pink_dark if self.pinned else self.c_muted
        )
        self.save_local_state()

    def toggle_autostart(self):
        new_val = not self.local_state.get("autostart_reg", False)
        ok = set_windows_autostart(new_val)
        self.local_state["autostart_reg"] = ok
        self.save_local_state()
        self.update_auto_btn()
        self.set_toast("Arranque con Windows activado ✨" if ok else "Arranque con Windows desactivado")

    def update_auto_btn(self):
        active = self.local_state.get("autostart_reg", False) and is_windows_autostart_enabled()
        self.auto_btn.config(
            text="AUTO:ON" if active else "AUTO:OFF",
            fg=self.c_pink_dark if active else self.c_muted
        )

    def switch_tab(self, key):
        self.active_tab = key
        for k, btn in self.tab_buttons.items():
            active = (k == key)
            btn.config(
                bg="#ffffff" if active else "#faf1f7",
                fg=self.c_pink_dark if active else self.c_muted
            )
        self.panel_quick.pack_forget()
        self.panel_schedule.pack_forget()
        self.panel_manual.pack_forget()
        if key == "quick":
            self.panel_quick.pack(fill="both", expand=True)
        elif key == "schedule":
            self.panel_schedule.pack(fill="both", expand=True)
        else:
            self.panel_manual.pack(fill="both", expand=True)

    def select_quick_minutes(self, mins):
        self.quick_minutes = mins
        for m, btn in self.dur_buttons.items():
            active = (m == mins)
            btn.config(
                bg=self.c_soft if active else "#ffffff",
                fg=self.c_pink_dark if active else self.c_muted,
                highlightbackground=self.c_pink if active else self.c_border
            )
        lbl = f"{mins // 60} h" if mins >= 60 else f"{mins} min"
        self.btn_quick_add.config(text=f"＋ Añadir {lbl}")
        self.btn_quick_sub.config(text=f"− Restar {lbl}")

    def shift_day(self, delta):
        self.current_date += datetime.timedelta(days=delta)
        self.refresh_ui()

    def go_today(self):
        self.current_date = datetime.date.today()
        self.refresh_ui()

    def set_toast(self, msg, is_error=False):
        self.toast_lbl.config(
            text=msg,
            fg=self.c_err if is_error else self.c_ink,
            bg="#ffeef2" if is_error else "#fff0f6"
        )

    def set_sync_state(self, state):
        col = {"ok": self.c_ok, "busy": self.c_warn, "err": self.c_err}.get(state, self.c_warn)
        self.sync_dot.itemconfig(self.sync_oval, fill=col)

    # --- Lógica de red en hilos (para no congelar la interfaz) ---
    def _run_bg(self, fn, on_ok=None, on_err=None):
        def worker():
            try:
                res = fn()
                if on_ok:
                    self.root.after(0, lambda: on_ok(res))
            except Exception as exc:
                msg = str(exc)
                if on_err:
                    self.root.after(0, lambda: on_err(msg))
        threading.Thread(target=worker, daemon=True).start()

    def try_auto_login(self):
        sess = self.local_state.get("session")
        if sess and sess.get("refresh_token"):
            self.set_sync_state("busy")
            self.set_toast("✨ Sincronizando con Firebase...")

            def task():
                new_sess = self.fb.refresh_session(sess["refresh_token"], sess.get("email"))
                data = self.fb.fetch_user_data()
                return new_sess, data

            def ok(res):
                new_sess, data = res
                self.local_state["session"] = new_sess
                self.local_state["cached_user_data"] = data
                self.save_local_state()
                self.user_data = data
                self.connected = True
                self.set_sync_state("ok")
                self.set_toast("🌸 Sincronizado con Firebase ♡")
                if not self.docked:
                    self.show_main_view()
                self.refresh_ui()

            def err(msg):
                self.connected = False
                self.set_sync_state("err")
                self.set_toast(f"Sin conexión: {msg}", is_error=True)
                self.refresh_ui()

            self._run_bg(task, ok, err)
        else:
            self.connected = False
            self.set_sync_state("err")
            self.set_toast("Inicia sesión para conectar con tu web 🌸")
            if not self.docked:
                self.show_login_view()

    def do_login(self):
        email = self.email_entry.get().strip()
        pwd = self.pass_entry.get()
        if not email or len(pwd) < 6:
            self.login_err_lbl.config(text="Escribe tu correo y contraseña (mín. 6 caracteres).")
            return
        self.login_err_lbl.config(text="")
        self.login_btn.config(state="disabled", text="Entrando...")
        self.set_sync_state("busy")

        def task():
            sess = self.fb.sign_in(email, pwd)
            data = self.fb.fetch_user_data()
            return sess, data

        def ok(res):
            sess, data = res
            self.local_state["session"] = sess
            self.local_state["cached_user_data"] = data
            self.save_local_state()
            self.user_data = data
            self.connected = True
            self.login_btn.config(state="normal", text="Entrar a mi rinconcito ♡")
            self.pass_entry.delete(0, tk.END)
            self.set_sync_state("ok")
            self.set_toast("🌸 ¡Bienvenida, Elena! Sincronizado ♡")
            self.show_main_view()
            self.refresh_ui()

        def err(msg):
            self.login_btn.config(state="normal", text="Entrar a mi rinconcito ♡")
            self.login_err_lbl.config(text=msg)
            self.set_sync_state("err")

        self._run_bg(task, ok, err)

    def do_logout(self):
        self.fb.id_token = None
        self.fb.refresh_token = None
        self.fb.uid = None
        self.connected = False
        self.local_state.pop("session", None)
        self.save_local_state()
        self.set_sync_state("err")
        self.set_toast("Sesión cerrada.")
        self.show_login_view()

    def manual_sync(self):
        if not self.fb.refresh_token:
            self.show_login_view()
            return
        self.set_sync_state("busy")
        self.set_toast("↻ Actualizando datos...")

        def ok(data):
            self.user_data = data
            self.local_state["cached_user_data"] = data
            self.save_local_state()
            self.connected = True
            self.set_sync_state("ok")
            self.set_toast("🌸 Datos actualizados desde la nube")
            self.refresh_ui()

        def err(msg):
            self.set_sync_state("err")
            self.set_toast(f"No se pudo actualizar: {msg}", is_error=True)

        self._run_bg(self.fb.fetch_user_data, ok, err)

    def periodic_sync_loop(self):
        try:
            if self.fb.refresh_token and not self.is_busy:
                generation = self.sync_generation
                def ok(data):
                    if self.is_busy or generation != self.sync_generation:
                        return
                    self.user_data = data
                    self.local_state["cached_user_data"] = data
                    self.save_local_state()
                    self.connected = True
                    self.set_sync_state("ok")
                    self.refresh_ui()
                self._run_bg(self.fb.fetch_user_data, ok, None)
            self.root.after(45000, self.periodic_sync_loop)
        except Exception:
            pass

    def submit_delta(self, delta):
        if self.is_busy:
            return
        if not self.fb.refresh_token:
            self.show_login_view()
            return
        iso = self.current_date.isoformat()
        self.is_busy = True
        self.sync_generation += 1
        self.set_sync_state("busy")
        self.set_toast("✨ Guardando horitas...")

        def task():
            latest = self.fb.fetch_user_data()
            for attempt in range(3):
                updated, earned, actual = apply_minutes_delta(latest, iso, delta)
                try:
                    saved = self.fb.save_user_data(updated)
                    return saved, earned, actual
                except RuntimeError as exc:
                    if "cambiaron" not in str(exc) or attempt == 2:
                        raise
                    latest = self.fb.fetch_user_data()
            raise RuntimeError("No se pudo guardar por cambios simultáneos.")

        def ok(res):
            updated, earned, actual = res
            self.is_busy = False
            self.user_data = updated
            self.local_state["cached_user_data"] = updated
            self.save_local_state()
            self.connected = True
            self.set_sync_state("ok")
            if earned > 0:
                self.set_toast(f"🎉 ¡Has ganado {earned} monedita{'s' if earned > 1 else ''} para Michi!")
            elif delta < 0 and actual == 0:
                self.set_toast("Ese día ya está a cero 🌸")
            else:
                self.set_toast("🌸 ¡Horas guardadas! Qué campeona ♡" if delta > 0 else "Horas actualizadas ✨")
            self.refresh_ui()

        def err(msg):
            self.is_busy = False
            self.set_sync_state("err")
            self.set_toast(msg, is_error=True)

        self._run_bg(task, ok, err)

    def submit_schedule(self):
        try:
            br = int(self.e_break.get().strip() or "0")
            dur = compute_schedule_minutes(self.e_start.get(), self.e_end.get(), br)
        except ValueError as e:
            self.set_toast(str(e), is_error=True)
            return
        self.submit_delta(dur)

    def submit_manual(self, sign):
        try:
            h = int(self.e_hours.get().strip() or "0")
            m = int(self.e_mins.get().strip() or "0")
            if not (0 <= h <= 24 and 0 <= m <= 59):
                raise ValueError("Horas (0-24) y Minutos (0-59).")
            amount = h * 60 + m
            if amount == 0:
                raise ValueError("Escribe al menos un minuto.")
        except ValueError as e:
            self.set_toast(str(e), is_error=True)
            return
        self.submit_delta(sign * amount)

    def do_gacha(self):
        if self.is_busy:
            return
        if not self.fb.refresh_token:
            self.show_login_view()
            return
        self.is_busy = True
        self.sync_generation += 1
        self.set_sync_state("busy")
        self.set_toast("🎁 Abriendo cápsula sorpresa...")

        def task():
            latest = self.fb.fetch_user_data()
            for attempt in range(3):
                updated, prize = pull_gacha_logic(latest)
                try:
                    saved = self.fb.save_user_data(updated)
                    return saved, prize
                except RuntimeError as exc:
                    if "cambiaron" not in str(exc) or attempt == 2:
                        raise
                    latest = self.fb.fetch_user_data()
            raise RuntimeError("No se pudo guardar por cambios simultáneos.")

        def ok(res):
            updated, prize = res
            self.is_busy = False
            self.user_data = updated
            self.local_state["cached_user_data"] = updated
            self.save_local_state()
            self.set_sync_state("ok")
            self.set_toast(f"✨ ¡Te tocó {prize['emoji']} {prize['name']}! Ya puesto en Michi")
            self.refresh_ui()

        def err(msg):
            self.is_busy = False
            self.set_sync_state("err")
            self.set_toast(msg, is_error=True)

        self._run_bg(task, ok, err)

    # --- Refresco visual ---
    def _equipped_summary(self):
        eq = self.user_data.get("equippedItems", {})
        names = []
        for slot in ("shirt", "head", "neck", "hands"):
            item = OUTFIT_BY_ID.get(eq.get(slot))
            if item:
                names.append(item["name"])
        return " · ".join(names[:2]) if names else "Suéter de inicio"

    def refresh_ui(self):
        today = datetime.date.today()
        today_stats = compute_stats(self.user_data, today)
        view_stats = compute_stats(self.user_data, self.current_date)

        # Dock capsule
        if not self.fb.refresh_token:
            self.dock_top_lbl.config(text="🌸 Elena & Michi")
            self.dock_sub_lbl.config(text="Pulsa para iniciar sesión")
        else:
            self.dock_top_lbl.config(text=f"🌸 Hoy: {format_hours(today_stats['day_min'], compact=True)}")
            coin_txt = f"🪙 {today_stats['coins']}"
            self.dock_sub_lbl.config(text=f"{coin_txt} · {today_stats['prog_pct']}% · Abrir")

        draw_michi_pixel_art(
            self.dock_canvas, self.user_data, self.anim_frame,
            has_coin=(today_stats["coins"] > 0), px=2, bg_color="#fff0f6"
        )

        # Expanded panel
        dia_s = DIAS_CORTO[self.current_date.weekday()]
        mes_s = MESES_CORTO[self.current_date.month]
        star = " ★" if self.current_date == today else ""
        self.date_lbl.config(text=f"{dia_s} {self.current_date.day:02d} {mes_s}{star}")

        self.stat_day_lbl.config(text="Hoy" if self.current_date == today else "Día")
        self.stat_day_val.config(text=format_hours(view_stats["day_min"], compact=True))
        self.stat_week_val.config(text=format_hours(view_stats["week_min"], compact=True))
        self.stat_month_lbl.config(text=MESES_LARGO[self.current_date.month].capitalize())
        self.stat_month_val.config(text=format_hours(view_stats["month_min"], compact=True))

        self.coin_badge.config(text=f"🪙 {view_stats['coins']}")
        unlocked_n = len(self.user_data.get("unlockedOutfits", []))
        self.outfit_lbl.config(text=f"{self._equipped_summary()} · {unlocked_n}/{len(OUTFITS)}")
        self.prog_lbl.config(text=f"{format_hours(view_stats['prog_min'])} de 7 h ({view_stats['prog_pct']}%)")

        can_gacha = view_stats["coins"] >= 1 and unlocked_n < len(OUTFITS)
        self.gacha_btn.config(
            state="normal" if can_gacha else "disabled",
            bg=self.c_pink if can_gacha else "#dfc9d4",
            text="🎁 Abrir (1🪙)" if can_gacha else ("¡Completo!" if unlocked_n >= len(OUTFITS) else "🎁 1 🪙")
        )

        # Barra de progreso
        self.prog_canvas.delete("all")
        pw = max(120, self.prog_canvas.winfo_width())
        fill_w = int(pw * (view_stats["prog_pct"] / 100.0))
        if fill_w > 0:
            self.prog_canvas.create_rectangle(0, 0, fill_w, 8, fill=self.c_pink, outline="")

        draw_michi_pixel_art(
            self.michi_mini_canvas, self.user_data, self.anim_frame,
            has_coin=(view_stats["coins"] > 0), px=2, bg_color="#fff0f6"
        )

        email = self.fb.email or self.local_state.get("session", {}).get("email", "")
        self.account_lbl.config(text=f"♡ {email}" if email else "")

    def animate_loop(self):
        try:
            self.anim_frame = (self.anim_frame + 1) % 60
            coins = max(0, self.user_data.get("coins", {}).get("available", 0))
            if self.docked:
                draw_michi_pixel_art(self.dock_canvas, self.user_data, self.anim_frame, has_coin=(coins > 0), px=2)
            else:
                draw_michi_pixel_art(self.michi_mini_canvas, self.user_data, self.anim_frame, has_coin=(coins > 0), px=2)
            self.root.after(420, self.animate_loop)
        except Exception:
            pass


if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = ElenaKawaiiWidget(root)
        root.mainloop()
    except Exception:
        log_path = os.path.join(os.path.expanduser("~"), "elena_michi_widget_error.log")
        with open(log_path, "w", encoding="utf-8") as lf:
            lf.write(traceback.format_exc())
