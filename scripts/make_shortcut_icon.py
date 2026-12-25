"""从端坐首帧生成快捷方式/托盘用的多尺寸 .ico。

用法：
    python make_shortcut_icon.py [工程根目录]

默认工程根为脚本所在目录的上两级；输入 <root>/src/assets/pet/idle-01.png，
输出 <root>/release/<应用目录>/icon.ico。落地新工程时按需改 SRC/OUT 常量。
"""
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "assets" / "pet" / "idle-01.png"
RELEASE = ROOT / "release"
# 找到 ready-to-run 目录；没有则直接写到 release 根
run_dirs = [p for p in RELEASE.iterdir() if p.is_dir()] if RELEASE.exists() else []
OUT_DIR = run_dirs[0] if run_dirs else RELEASE
OUT = OUT_DIR / "icon.ico"

img = Image.open(SRC).convert("RGBA")
alpha = img.getchannel("A")
box = alpha.getbbox()
if not box:
    raise SystemExit("empty foreground")
crop = img.crop(box)
w, h = crop.size
pad = round(max(w, h) * 0.07)
side = max(w, h) + pad * 2
canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
canvas.paste(crop, ((side - w) // 2, (side - h) // 2), crop)

OUT.parent.mkdir(parents=True, exist_ok=True)
sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
canvas.save(OUT, format="ICO", sizes=sizes)
print(f"ico saved: {OUT} ({OUT.stat().st_size} bytes)")
