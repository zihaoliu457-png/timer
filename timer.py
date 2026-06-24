"""极简悬浮正计时器（透明背景）
快捷键从 timer.json 读取，运行 timer_settings.py 可自定义
"""

import tkinter as tk
from tkinter import colorchooser
import keyboard
import json
import os
import subprocess
import sys

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(BASE_DIR, "timer.json")

DEFAULT_CONFIG = {
    "hotkeys": {
        "toggle": "ctrl+shift+t",
        "reset": "ctrl+shift+r",
        "lock": "ctrl+alt+e"
    },
    "color": "#00ff88",
    "format": "MM:SS",
    "fontsize": 34,
    "btnsize": 0,
    "layout": "horizontal",
    "show_btns": True,
    "hotkey_hide": "ctrl+alt+h"
}


def load_config():
    if os.path.exists(CONFIG):
        with open(CONFIG, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_CONFIG.copy()


cfg = load_config()

# ── 状态 ──────────────────────────────────────────────
running = False
elapsed = 0
locked = False

btns_visible = False
btn_force_hidden = False
current_color = cfg.get("color", "#00ff88")
font_size = cfg.get("fontsize", 34)
btn_size_cfg = cfg.get("btnsize", 0)
btn_layout = cfg.get("layout", "horizontal")
show_btns = cfg.get("show_btns", True)
H = font_size * 2 + 20
time_format = cfg.get("format", "MM:SS")
use_ms = ".ms" in time_format
tick_interval = 100 if use_ms else 1000

# 根据格式计算窗口宽度
FORMAT_WIDTHS = {
    "MM:SS": 240,
    "MM:SS.ms": 280,
    "HH:MM:SS": 300,
    "HH:MM:SS.ms": 340,
}
W = FORMAT_WIDTHS.get(time_format, 300)


def resize_window():
    global W, H
    base_w = FORMAT_WIDTHS.get(time_format, 300)
    bs = btn_size_cfg if btn_size_cfg > 0 else max(16, font_size // 4)
    W = max(base_w, font_size * 5, (bs + 8) * 5 + 80)
    H = font_size * 2 + bs + 40
    time_label.place(relx=0.5, rely=0.55, anchor="center")
    root.geometry(f"{W}x{H}")


# ── 配置热更新 ────────────────────────────────────────
def watch_config():
    global cfg, current_color, time_format, use_ms, tick_interval, font_size, btn_size_cfg, btn_layout, show_btns
    try:
        with open(CONFIG, "r", encoding="utf-8") as f:
            new_cfg = json.load(f)
    except Exception:
        new_cfg = None

    if new_cfg:
        cfg = new_cfg
        color = cfg.get("color", "#00ff88")
        if color != current_color:
            apply_color(color)
        fs = cfg.get("fontsize", 34)
        if fs != font_size:
            font_size = fs
            time_label.config(font=("SimSun", font_size, "bold"))
            bfs = max(10, font_size // 4)
            btn_lock.config(font=("Segoe UI Emoji", bfs))
            btn_toggle.config(font=("Segoe UI", bfs))
            btn_reset.config(font=("Segoe UI", bfs))
            btn_close.config(font=("Segoe UI", bfs))
            btn_settings.config(font=("Segoe UI", bfs))
            resize_window()
        new_bs = cfg.get("btnsize", 0)
        if new_bs != btn_size_cfg:
            btn_size_cfg = new_bs
        new_layout = cfg.get("layout", "horizontal")
        if new_layout != btn_layout:
            btn_layout = new_layout
        new_show = cfg.get("show_btns", True)
        if new_show != show_btns:
            show_btns = new_show
        fmt = cfg.get("format", "MM:SS")
        if fmt != time_format:
            time_format = fmt
            use_ms = ".ms" in fmt
            tick_interval = 100 if use_ms else 1000
            resize_window()
            update_display()

    root.after(500, watch_config)


# ── 计时逻辑 ──────────────────────────────────────────
def tick():
    global elapsed, running
    if running:
        elapsed += 1
        update_display()
    root.after(tick_interval, tick)


def update_display():
    if use_ms:
        total_cs = elapsed
        ms = total_cs % 10
        total_s = total_cs // 10
        h, rem = divmod(total_s, 3600)
        m, s = divmod(rem, 60)
    else:
        h, rem = divmod(elapsed, 3600)
        m, s = divmod(rem, 60)
        ms = 0

    if time_format == "MM:SS":
        text = f"{m:02d}:{s:02d}"
    elif time_format == "MM:SS.ms":
        text = f"{m:02d}:{s:02d}.{ms}"
    elif time_format == "HH:MM:SS.ms":
        text = f"{h:02d}:{m:02d}:{s:02d}.{ms}"
    else:
        text = f"{h:02d}:{m:02d}:{s:02d}"

    time_label.config(text=text)


def toggle(_=None):
    global running
    running = not running


def reset(_=None):
    global running, elapsed
    running = False
    elapsed = 0
    update_display()


def toggle_lock(_=None):
    global locked
    locked = not locked
    btn_lock.config(text="🔒" if locked else "🔓")


def pick_color():
    color = colorchooser.askcolor(title="选择颜色", initialcolor=current_color)[1]
    if color:
        apply_color(color)
        cfg["color"] = color
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)


def open_settings():
    if getattr(sys, 'frozen', False):
        exe = os.path.join(BASE_DIR, "TimerSettings.exe")
        subprocess.Popen([exe])
    else:
        script = os.path.join(BASE_DIR, "timer_settings.py")
        subprocess.Popen([sys.executable, script])


def apply_color(color):
    global current_color
    current_color = color
    for w in [time_label, btn_lock, btn_toggle, btn_reset, btn_close, btn_settings]:
        w.config(fg=color)


# ── 窗口拖动 ─────────────────────────────────────────
def start_drag(e):
    if locked:
        return
    root._drag_x = e.x
    root._drag_y = e.y


def do_drag(e):
    if locked:
        return
    x = root.winfo_x() + e.x - root._drag_x
    y = root.winfo_y() + e.y - root._drag_y
    root.geometry(f"+{x}+{y}")


# ── 悬停检测 ──────────────────────────────────────────
def check_hover():
    global btns_visible, btn_force_hidden
    try:
        mx, my = root.winfo_pointerx(), root.winfo_pointery()
        wx, wy = root.winfo_rootx(), root.winfo_rooty()
        inside = wx <= mx <= wx + W and wy <= my <= wy + H
    except Exception:
        inside = False

    if not inside and btn_force_hidden:
        btn_force_hidden = False
    if inside and not btns_visible and show_btns and not btn_force_hidden:
        btns_visible = True
        bs = btn_size_cfg if btn_size_cfg > 0 else max(16, font_size // 4)
        if btn_layout == "horizontal":
            gap = 8
            total_w = (bs + 4) * 5 + gap * 4
            sx = (W - total_w) // 2
            y = 4
            btn_lock.place(x=sx, y=y, width=bs + 4, height=bs + 4)
            btn_settings.place(x=sx + (bs + 4 + gap), y=y, width=bs + 4, height=bs + 4)
            btn_toggle.place(x=sx + (bs + 4 + gap) * 2, y=y, width=bs + 4, height=bs + 4)
            btn_reset.place(x=sx + (bs + 4 + gap) * 3, y=y, width=bs + 4, height=bs + 4)
            btn_close.place(x=sx + (bs + 4 + gap) * 4, y=y, width=bs + 4, height=bs + 4)
        else:
            char_w = font_size * 0.55
            fmt_len = {"MM:SS": 5, "MM:SS.ms": 8, "HH:MM:SS": 8, "HH:MM:SS.ms": 11}
            tw = fmt_len.get(time_format, 8) * char_w
            lx = int((W - tw) / 2) - bs - 50
            rx = int((W + tw) / 2) + 50
            ty = (H - bs * 3 - 12) // 2
            gap = bs + 12
            btn_lock.place(x=lx, y=ty, width=bs + 4, height=bs + 4)
            btn_settings.place(x=lx, y=ty + gap, width=bs + 4, height=bs + 4)
            btn_toggle.place(x=rx, y=ty, width=bs + 4, height=bs + 4)
            btn_reset.place(x=rx, y=ty + gap, width=bs + 4, height=bs + 4)
            btn_close.place(x=rx, y=ty + gap * 2, width=bs + 4, height=bs + 4)
    elif not inside and btns_visible:
        hide_buttons()

    root.after(80, check_hover)


def hide_buttons():
    global btns_visible
    btns_visible = False
    btn_lock.place_forget()
    btn_settings.place_forget()
    btn_toggle.place_forget()
    btn_reset.place_forget()
    btn_close.place_forget()


# ── 热键回调 ──────────────────────────────────────────
def hotkey_toggle():
    root.after(0, toggle)


def hotkey_reset():
    root.after(0, reset)


def hotkey_lock():
    root.after(0, toggle_lock)


def hotkey_hide():
    root.after(0, toggle_show_btns)


def toggle_show_btns():
    global show_btns, btn_force_hidden
    show_btns = not show_btns
    if not show_btns:
        btn_force_hidden = True
        hide_buttons()
    else:
        btn_force_hidden = False


# ── UI ────────────────────────────────────────────────
BG = "#010101"

root = tk.Tk()
root.title("Timer")
root.overrideredirect(True)
root.attributes("-topmost", True)
root.attributes("-transparentcolor", BG)
root.configure(bg=BG)
root.geometry(f"{W}x{H}+100+100")

root.bind("<Button-1>", start_drag)
root.bind("<B1-Motion>", do_drag)

# 时间
time_label = tk.Label(root, text="00:00", font=("SimSun", font_size, "bold"),
                       fg=current_color, bg=BG)
time_label.place(relx=0.5, rely=0.5, anchor="center")

# 锁定按钮
btn_font_size = max(10, font_size // 4)
btn_lock = tk.Button(root, text="🔓", font=("Segoe UI Emoji", btn_font_size),
                     fg=current_color, bg=BG, activebackground=BG,
                     activeforeground="#ffffff", bd=0, relief="flat",
                     highlightthickness=0, cursor="hand2",
                     command=toggle_lock)

# 控制按钮
btn_style = dict(font=("Segoe UI", btn_font_size), fg=current_color, bg=BG,
                 activebackground=BG, activeforeground="#ffffff",
                 bd=0, relief="flat", highlightthickness=0, cursor="hand2")

btn_toggle = tk.Button(root, text="▶", command=toggle, **btn_style)
btn_reset = tk.Button(root, text="⟲", command=reset, **btn_style)
btn_close = tk.Button(root, text="✕", command=root.destroy, **btn_style)
btn_settings = tk.Button(root, text="⚙", command=open_settings, **btn_style)

# ── 注册热键 ──────────────────────────────────────────
hk = cfg.get("hotkeys", DEFAULT_CONFIG["hotkeys"])
keyboard.add_hotkey(hk.get("toggle", "ctrl+shift+t"), hotkey_toggle)
keyboard.add_hotkey(hk.get("reset", "ctrl+shift+r"), hotkey_reset)
keyboard.add_hotkey(hk.get("lock", "ctrl+alt+e"), hotkey_lock)
keyboard.add_hotkey(cfg.get("hotkey_hide", "ctrl+alt+h"), hotkey_hide)

# ── 启动 ──────────────────────────────────────────────
resize_window()
tick()
check_hover()
watch_config()
root.mainloop()
