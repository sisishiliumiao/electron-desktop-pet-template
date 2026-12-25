"""走路横幅帧围绕底锚等比补偿到门禁内最大体型。

姿态像素不变，只做整体等比缩放；底锚 x=0.5、y=0.95 固定。直接作用于运行帧。
用法：
    python rescale_walk_frames.py [工程根目录] [目标等效面积]

默认工程根为脚本上两级；TARGET_EQ 对齐同状态组内尺度，最长边受占用阈值约束。
"""
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
PET = ROOT / "src" / "assets" / "pet"
TARGET_EQ = float(sys.argv[2]) if len(sys.argv) > 2 else 268.0

ANCHOR_X = round(0.5 * 511)
ANCHOR_Y = round(0.95 * 511)
# 对齐 QA 占用阈值：最长边 ≤ (targetOccupancy 0.78 + 0.025) * 512 ≈ 412
MAX_W = 412
MAX_H = 412

PREFIXES = ("walk-left-", "walk-right-")

for img_path in sorted(PET.glob("walk-*.png")):
    if not img_path.name.startswith(PREFIXES):
        continue
    im = Image.open(img_path).convert("RGBA")
    box = im.getchannel("A").getbbox()
    if not box:
        raise SystemExit(f"empty: {img_path.name}")
    l, t, r, b = box
    w, h = r - l, b - t
    eq = math.sqrt(w * h)
    k = min(TARGET_EQ / eq, MAX_W / w, MAX_H / h)
    nw, nh = max(1, round(w * k)), max(1, round(h * k))
    crop = im.crop(box)
    resized = crop.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    left = round(ANCHOR_X - nw / 2)
    top = ANCHOR_Y - nh
    if left < 0 or top < 0 or left + nw > 512 or top + nh > 512:
        raise SystemExit(f"overflow {img_path.name}: left={left} top={top} {nw}x{nh}")
    canvas.paste(resized, (left, top), resized)
    canvas.save(img_path)
    print(f"{img_path.name:22s} {w}x{h} eq={eq:.1f} k={k:.3f} -> {nw}x{nh} eq={math.sqrt(nw*nh):.1f}")

print("walk rescale done")
