"""计时器设置 — 自定义快捷键、颜色、时间格式、字体大小、按钮大小、布局"""

import tkinter as tk
from tkinter import colorchooser
import json
import os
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


def save_config():
    cfg = {
        "hotkeys": {
            "toggle": entry_toggle.get().strip(),
            "reset": entry_reset.get().strip(),
            "lock": entry_lock.get().strip()
        },
        "color": color_var.get(),
        "format": format_var.get(),
        "fontsize": fontsize_var.get(),
        "btnsize": btnsize_var.get(),
        "layout": layout_var.get(),
        "show_btns": show_btns_var.get(),
        "hotkey_hide": entry_hotkey_hide.get().strip()
    }
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    root.destroy()


def pick_color():
    color = colorchooser.askcolor(title="选择颜色", initialcolor=color_var.get())[1]
    if color:
        color_var.set(color)
        color_preview.config(bg=color)


# ── 加载配置 ──────────────────────────────────────────
cfg = load_config()
hk = cfg.get("hotkeys", DEFAULT_CONFIG["hotkeys"])

# ── UI ────────────────────────────────────────────────
root = tk.Tk()
root.title("计时器设置")
root.geometry("360x500")
root.resizable(False, False)

pad = dict(padx=16, pady=6)

# 标题
tk.Label(root, text="计时器设置", font=("Microsoft YaHei", 12, "bold")).pack(pady=(16, 8))

# 开始/暂停
f1 = tk.Frame(root)
f1.pack(**pad)
tk.Label(f1, text="开始/暂停", width=10, anchor="e").pack(side="left")
entry_toggle = tk.Entry(f1, width=24)
entry_toggle.pack(side="left", padx=(8, 0))
entry_toggle.insert(0, hk.get("toggle", "ctrl+shift+t"))

# 重置
f2 = tk.Frame(root)
f2.pack(**pad)
tk.Label(f2, text="重置", width=10, anchor="e").pack(side="left")
entry_reset = tk.Entry(f2, width=24)
entry_reset.pack(side="left", padx=(8, 0))
entry_reset.insert(0, hk.get("reset", "ctrl+shift+r"))

# 锁定/解锁
f3 = tk.Frame(root)
f3.pack(**pad)
tk.Label(f3, text="锁定/解锁", width=10, anchor="e").pack(side="left")
entry_lock = tk.Entry(f3, width=24)
entry_lock.pack(side="left", padx=(8, 0))
entry_lock.insert(0, hk.get("lock", "ctrl+alt+e"))

# 颜色
f4 = tk.Frame(root)
f4.pack(**pad)
tk.Label(f4, text="颜色", width=10, anchor="e").pack(side="left")
color_var = tk.StringVar(value=cfg.get("color", "#00ff88"))
color_preview = tk.Label(f4, width=3, bg=color_var.get(), relief="solid")
color_preview.pack(side="left", padx=(8, 4))
tk.Button(f4, text="选择颜色", command=pick_color).pack(side="left")

# 时间格式
f5 = tk.Frame(root)
f5.pack(**pad)
tk.Label(f5, text="时间格式", width=10, anchor="e").pack(side="left")
format_var = tk.StringVar(value=cfg.get("format", "MM:SS"))
formats = ["HH:MM:SS", "MM:SS", "HH:MM:SS.ms", "MM:SS.ms"]
format_menu = tk.OptionMenu(f5, format_var, *formats)
format_menu.config(width=18)
format_menu.pack(side="left", padx=(8, 0))

# 字体大小
f6 = tk.Frame(root)
f6.pack(**pad)
tk.Label(f6, text="字体大小", width=10, anchor="e").pack(side="left")
fontsize_var = tk.IntVar(value=cfg.get("fontsize", 34))
fontsize_spin = tk.Spinbox(f6, from_=16, to=120, textvariable=fontsize_var, width=6)
fontsize_spin.pack(side="left", padx=(8, 0))

# 按钮大小（0=自动）
f7 = tk.Frame(root)
f7.pack(**pad)
tk.Label(f7, text="按钮大小", width=10, anchor="e").pack(side="left")
btnsize_var = tk.IntVar(value=cfg.get("btnsize", 0))
btnsize_spin = tk.Spinbox(f7, from_=0, to=60, textvariable=btnsize_var, width=6)
btnsize_spin.pack(side="left", padx=(8, 0))
tk.Label(f7, text="0=自动", fg="#888888").pack(side="left", padx=(4, 0))

# 按钮布局
f8 = tk.Frame(root)
f8.pack(**pad)
tk.Label(f8, text="按钮布局", width=10, anchor="e").pack(side="left")
layout_var = tk.StringVar(value=cfg.get("layout", "horizontal"))
layouts = ["horizontal", "vertical"]
layout_menu = tk.OptionMenu(f8, layout_var, *layouts)
layout_menu.config(width=18)
layout_menu.pack(side="left", padx=(8, 0))

# 隐藏按钮
f9 = tk.Frame(root)
f9.pack(**pad)
show_btns_var = tk.BooleanVar(value=cfg.get("show_btns", True))
tk.Checkbutton(f9, text="显示按钮（悬停时）", variable=show_btns_var).pack(side="left")
tk.Label(f9, text="快捷键").pack(side="left", padx=(12, 0))
entry_hotkey_hide = tk.Entry(f9, width=12)
entry_hotkey_hide.pack(side="left", padx=(4, 0))
entry_hotkey_hide.insert(0, cfg.get("hotkey_hide", "ctrl+alt+h"))

# 说明
tk.Label(root, text="横排=数字上方  竖排=数字两侧", font=("Microsoft YaHei", 8),
         fg="#888888").pack()

# 保存按钮
tk.Button(root, text="保存", command=save_config, width=12,
          font=("Microsoft YaHei", 10)).pack(pady=8)

# 关于
tk.Label(root, text="计时器 1.0  by 飘渺", font=("Microsoft YaHei", 8),
         fg="#666666").pack(side="bottom", pady=6)

root.mainloop()
