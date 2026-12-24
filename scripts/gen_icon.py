#!/usr/bin/env python3
"""生成 Mihomo Core 应用图标（现代极简双柱叠层 M 几何标）。

两处产物：
  1. 根目录 ICON.PNG / ICON_256.PNG — fnpack 打包要求，仓库不提交
     （gitignore 排除），打包时生成。
  2. app/ui/images/icon_{64,128,256}.png — 桌面窗口图标资源。

修复了旧版几何条件误写成「|X|」而非「M」且无抗锯齿边缘的缺陷；
优先复用桌面端 Pillow 渲染器保持全端像素完全一致，若运行环境无 Pillow
（如最小化 CI 容器），自动回退到内置纯标准库 SDF 抗锯齿渲染器。

用法：python3 scripts/gen_icon.py [输出目录] [--ui-only]
  输出目录默认当前目录（根目录图标落在那里）；--ui-only 只生成 app/ui/images。
"""
import math
import os
import struct
import sys
import zlib

SIZES = (64, 128, 256)
UI_REL = os.path.join("app", "ui", "images")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _chunk(t, d):
    c = t + d
    return struct.pack(">I", len(d)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)


def _clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _seg_dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 <= 1e-12:
        return math.hypot(px - x1, py - y1)
    t = _clamp01(((px - x1) * dx + (py - y1) * dy) / l2)
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def _rounded_box_sdf(px, py, cx, cy, hw, hh, r):
    qx = abs(px - cx) - (hw - r)
    qy = abs(py - cy) - (hh - r)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def _png_bytes_stdlib(size):
    """纯标准库 SDF 抗锯齿渲染（无 Pillow 环境兜底，对齐极简叠层 M）。"""
    aa = 64.0 / size * 0.9
    raw = bytearray()
    for iy in range(size):
        raw.append(0)
        py = (iy + 0.5) * 64.0 / size
        for ix in range(size):
            px = (ix + 0.5) * 64.0 / size
            sd = _rounded_box_sdf(px, py, 32.0, 32.0, 28.0, 28.0, 14.0)
            cov = _clamp01(0.5 - sd / aa)
            if cov <= 0.0:
                raw += b"\x00\x00\x00\x00"
                continue
            nx = (px - 4.0) / 56.0
            ny = (py - 4.0) / 56.0
            t = _clamp01(0.45 * nx + 0.55 * ny)
            r = 255.0 + (242.0 - 255.0) * t
            g = 140.0 + (78.0 - 140.0) * t
            b = 51.0 + (0.0 - 51.0) * t
            # 极细微内缘高光
            if -1.3 < sd < 0.0:
                rim_t = _clamp01(1.0 - abs(sd + 0.5) / 0.55)
                ra = (0.28 * (1.0 - ny) + 0.06 * ny) * rim_t
                r, g, b = r * (1 - ra) + 255 * ra, g * (1 - ra) + 255 * ra, b * (1 - ra) + 255 * ra
            # 后层半透明双竖柱
            dl = _rounded_box_sdf(px, py, 18.6, 32.0, 3.6, 13.0, 3.6)
            dr = _rounded_box_sdf(px, py, 45.4, 32.0, 3.6, 13.0, 3.6)
            ab = 0.68 * _clamp01(0.5 - min(dl, dr) / aa)
            if ab > 0.0:
                r, g, b = r * (1 - ab) + 255 * ab, g * (1 - ab) + 255 * ab, b * (1 - ab) + 255 * ab
            # 前层纯白 V 折线
            dv = min(_seg_dist(px, py, 18.6, 22.6, 32.0, 36.0),
                     _seg_dist(px, py, 32.0, 36.0, 45.4, 22.6))
            av = _clamp01(0.5 - (dv - 3.6) / aa)
            if av > 0.0:
                r, g, b = r * (1 - av) + 255 * av, g * (1 - av) + 255 * av, b * (1 - av) + 255 * av
            raw += bytes((int(round(max(0, min(255, r)))),
                          int(round(max(0, min(255, g)))),
                          int(round(max(0, min(255, b)))),
                          int(round(cov * 255))))
    idat = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    png += _chunk(b"IDAT", idat)
    png += _chunk(b"IEND", b"")
    return png


def _try_make_pillow_master(size):
    try:
        desk = os.path.join(ROOT, "desktop")
        if desk not in sys.path:
            sys.path.insert(0, desk)
        import gen_desktop_icons as gdi
        import io
        im = gdi.draw_brand_icon(512).resize((size, size), gdi.Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=True)
        return buf.getvalue()
    except Exception:
        return None


def png_bytes(size):
    data = _try_make_pillow_master(size)
    if data is not None:
        return data
    return _png_bytes_stdlib(size)


def write_png(path, size):
    data = png_bytes(size)
    with open(path, "wb") as f:
        f.write(data)
    print("生成", path, len(data), "bytes")


def main():
    out_dir = "."
    ui_only = "--ui-only" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        out_dir = args[0]

    if not ui_only:
        write_png(os.path.join(out_dir, "ICON.PNG"), 256)
        write_png(os.path.join(out_dir, "ICON_256.PNG"), 256)

    ui_dir = os.path.join(out_dir, UI_REL)
    os.makedirs(ui_dir, exist_ok=True)
    for size in SIZES:
        write_png(os.path.join(ui_dir, "icon_%d.png" % size), size)


if __name__ == "__main__":
    main()
