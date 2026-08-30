"""
Ru-Online — hält den PC als "aktiv" markiert.

Sendet in einem festen Intervall (Standard: 4 Minuten) ein unsichtbares
Tastensignal (F15) und kann optional Energiesparmodus und Bildschirmschoner
sperren. Damit erreicht die von Windows gemessene Leerlaufzeit nie den
Schwellwert, ab dem Präsenz-Anzeigen auf "abwesend" springen.

Nur Windows. Oberfläche nach dem Ru-Services-Designsystem (theme.py / widgets.py).

Autor: Finn Rummel
"""

import os
import sys
import time
import ctypes
from ctypes import wintypes

import customtkinter as ctk

import theme as t
import widgets as w


# ---------------------------------------------------------------------------
# Ressourcen (funktioniert im Skript und in der gebündelten PyInstaller-EXE)
# ---------------------------------------------------------------------------
def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


# ---------------------------------------------------------------------------
# Windows-Eingabe: F15 über SendInput (kein Zeichen, kein Fokuswechsel)
# ---------------------------------------------------------------------------
_user32 = ctypes.WinDLL("user32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

ULONG_PTR = wintypes.WPARAM


class _KEYBDINPUT(ctypes.Structure):
    _fields_ = (
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    )


class _MOUSEINPUT(ctypes.Structure):
    _fields_ = (
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    )


class _INPUTUNION(ctypes.Union):
    _fields_ = (("ki", _KEYBDINPUT), ("mi", _MOUSEINPUT))


class _INPUT(ctypes.Structure):
    _fields_ = (("type", wintypes.DWORD), ("u", _INPUTUNION))


_INPUT_KEYBOARD = 1
_KEYEVENTF_KEYUP = 0x0002
_VK_F15 = 0x7E

_user32.SendInput.argtypes = (wintypes.UINT, ctypes.c_void_p, ctypes.c_int)
_user32.SendInput.restype = wintypes.UINT

# SetThreadExecutionState — Standby / Bildschirm wach halten
_ES_CONTINUOUS = 0x80000000
_ES_SYSTEM_REQUIRED = 0x00000001
_ES_DISPLAY_REQUIRED = 0x00000002
_kernel32.SetThreadExecutionState.argtypes = (wintypes.DWORD,)
_kernel32.SetThreadExecutionState.restype = wintypes.DWORD


def send_signal() -> bool:
    """Ein unsichtbares F15 (Runter + Hoch). True bei Erfolg."""
    down = _INPUT(type=_INPUT_KEYBOARD,
                  u=_INPUTUNION(ki=_KEYBDINPUT(wVk=_VK_F15, wScan=0, dwFlags=0,
                                               time=0, dwExtraInfo=0)))
    up = _INPUT(type=_INPUT_KEYBOARD,
                u=_INPUTUNION(ki=_KEYBDINPUT(wVk=_VK_F15, wScan=0,
                                             dwFlags=_KEYEVENTF_KEYUP,
                                             time=0, dwExtraInfo=0)))
    arr = (_INPUT * 2)(down, up)
    sent = _user32.SendInput(2, arr, ctypes.sizeof(_INPUT))
    return sent == 2


def set_keep_awake(active: bool) -> None:
    if active:
        _kernel32.SetThreadExecutionState(
            _ES_CONTINUOUS | _ES_SYSTEM_REQUIRED | _ES_DISPLAY_REQUIRED)
    else:
        _kernel32.SetThreadExecutionState(_ES_CONTINUOUS)


# ---------------------------------------------------------------------------
# Oberfläche
# ---------------------------------------------------------------------------
INTERVALS = ["2 Min", "4 Min", "5 Min", "10 Min"]
DEFAULT_INTERVAL = "4 Min"


class RuOnlineApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Ru-Online")
        self.geometry("470x486")
        self.minsize(430, 470)
        self.configure(fg_color=t.BG)
        try:
            self.iconbitmap(resource_path("icon.ico"))
        except Exception:
            pass

        # --- Zustand ---
        self.running = False
        self.interval_seconds = self._parse_minutes(DEFAULT_INTERVAL) * 60
        self.remaining = self.interval_seconds
        self.signal_count = 0
        self.last_signal_at = None
        self._job = None

        self._build_ui()
        self._render_state()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        pad = t.PAD_WINDOW

        header = ctk.CTkFrame(self, fg_color=t.BG)
        header.pack(fill="x", padx=pad, pady=(pad, t.PAD_GROUP))
        ctk.CTkLabel(header, text="●", text_color=t.PRIMARY,
                     font=t.font(ctk, 14, "bold")).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(header, text="Ru-Online", text_color=t.INK,
                     font=t.font(ctk, t.SIZE_H3, "bold", display=True)
                     ).pack(side="left")
        self.pill = w.status_pill(header, "Pausiert", "archived")
        self.pill.pack(side="right")

        w.divider(self).pack(fill="x", padx=pad)

        body = ctk.CTkFrame(self, fg_color=t.BG)
        body.pack(fill="both", expand=True, padx=pad, pady=t.PAD_GROUP)

        self.state_head = w.heading(body, "Angehalten", level=2)
        self.state_head.pack(fill="x")
        self.state_sub = w.label(body, "Starte, um aktiv zu bleiben.")
        self.state_sub.pack(fill="x", pady=(4, t.PAD_GROUP))

        # Einstellungs-Karte
        card = w.card(body)
        card.pack(fill="x")
        inner = ctk.CTkFrame(card, fg_color=t.BG)
        inner.pack(fill="x", padx=22, pady=20)

        w.label(inner, "Intervall", soft=False).pack(anchor="w", pady=(0, 6))
        self.interval_seg = w.segmented(inner, INTERVALS,
                                        command=self._on_interval_change)
        self.interval_seg.set(DEFAULT_INTERVAL)
        self.interval_seg.pack(fill="x", pady=(0, t.PAD_GROUP))

        self.awake_switch = ctk.CTkSwitch(
            inner, text="Standby verhindern",
            font=t.font(ctk, t.SIZE_BODY), text_color=t.INK,
            progress_color=t.PRIMARY, button_color=t.WHITE,
            fg_color=t.BG_SOFT_2, command=self._on_awake_toggle,
        )
        self.awake_switch.select()
        self.awake_switch.pack(anchor="w")

        self.stats = ctk.CTkLabel(
            body, text="", anchor="w", text_color=t.INK_FAINT,
            font=t.font(ctk, t.SIZE_LABEL),
        )
        self.stats.pack(fill="x", pady=(t.PAD_GROUP, 0))

        self.toggle_btn = w.primary_button(body, "Starten",
                                           command=self._toggle)
        self.toggle_btn.pack(fill="x", pady=(t.PAD_GROUP, 0))

        hint = ctk.CTkLabel(
            body,
            text="Wirkt nicht bei gesperrtem Bildschirm (Win+L) oder\n"
                 "manuell festgelegtem Status.",
            justify="left", anchor="w", text_color=t.INK_SOFT,
            font=t.font(ctk, t.SIZE_LABEL),
        )
        hint.pack(fill="x", pady=(t.PAD_TIGHT, 0))

    # --------------------------------------------------------------- Logik
    @staticmethod
    def _parse_minutes(label: str) -> int:
        return int(label.split()[0])

    def _toggle(self):
        self._stop() if self.running else self._start()

    def _start(self):
        self.running = True
        self.remaining = self.interval_seconds
        set_keep_awake(bool(self.awake_switch.get()))
        self._fire_signal()          # sofort ein Signal, dann im Takt
        self._schedule_tick()
        self._render_state()

    def _stop(self):
        self.running = False
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None
        set_keep_awake(False)
        self._render_state()

    def _schedule_tick(self):
        self._job = self.after(1000, self._tick)

    def _tick(self):
        if not self.running:
            return
        self.remaining -= 1
        if self.remaining <= 0:
            self._fire_signal()
            self.remaining = self.interval_seconds
        self._render_state()
        self._schedule_tick()

    def _fire_signal(self):
        if send_signal():
            self.signal_count += 1
            self.last_signal_at = time.strftime("%H:%M")

    def _on_interval_change(self, label: str):
        self.interval_seconds = self._parse_minutes(label) * 60
        if self.running:
            self.remaining = self.interval_seconds
        self._render_state()

    def _on_awake_toggle(self):
        if self.running:
            set_keep_awake(bool(self.awake_switch.get()))

    # ------------------------------------------------------------- Anzeige
    def _render_state(self):
        if self.running:
            self.pill.configure(text="  Aktiv  ", text_color=t.SUCCESS,
                                fg_color=t.SUCCESS_TINT)
            self.state_head.configure(text="Du wirst aktiv gehalten")
            m, s = divmod(max(self.remaining, 0), 60)
            self.state_sub.configure(text=f"Nächstes Signal in {m}:{s:02d}")
            self.toggle_btn.configure(text="Stoppen")
        else:
            self.pill.configure(text="  Pausiert  ", text_color=t.INK_SOFT,
                                fg_color=t.BG_SOFT_2)
            self.state_head.configure(text="Angehalten")
            self.state_sub.configure(text="Starte, um aktiv zu bleiben.")
            self.toggle_btn.configure(text="Starten")

        if self.signal_count:
            self.stats.configure(
                text=f"Signale gesendet: {self.signal_count} · "
                     f"zuletzt {self.last_signal_at}")
        else:
            self.stats.configure(text="Noch kein Signal gesendet.")

    def _on_close(self):
        set_keep_awake(False)
        self.destroy()


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    t.register_fonts()
    RuOnlineApp().mainloop()
