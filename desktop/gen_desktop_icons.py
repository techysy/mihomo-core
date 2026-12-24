#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 Mihomo Core 桌面版图标（现代极简双柱叠层 M 几何标，依赖 Pillow）：
  - desktop/icon.png          (512x512 应用图标，macOS / 通用)
  - desktop/icon.ico          (多尺寸 Windows 图标)
  - desktop/icon.icns         (macOS .app 图标)
  - desktop/icon-tray-on.png  (64x64 托盘在线态图标：极简橙渐变底 + 叠层白色 M)
  - desktop/icon-tray-off.png (64x64 托盘离线态图标：石板灰渐变底 + 叠层白色 M)
  - desktop/icon-template.png (32x32 macOS 菜单栏单色模板图标)
几何与配色严格对齐 assets/icons/brand-icon*.svg 与状态页品牌 Logo。
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

ORANGE_A = (255, 140, 51)   # #FF8C33
ORANGE_B = (242, 78, 0)     # #F24E00

GREY_A = (138, 147, 162)    # #8A93A2
GREY_B = (94, 102, 115)     # #5E6673


def _clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _draw_capsule_polyline(draw, pts, width, color):
    draw.line(pts, fill=color, width=max(1, round(width)), joint="curve")
    r = width / 2.0
    for px, py in pts:
        draw.ellipse([px - r, py - r, px + r, py + r], fill=color)


def draw_brand_icon(
    size=512,
    c_start=ORANGE_A,
    c_end=ORANGE_B,
    pad_units=4.0,
    radius_units=14.0,
    bar_x=15.0,
    bar_y=19.0,
    bar_w=7.2,
    bar_h=26.0,
    bar_alpha=0.68,
    v_mid_y=36.0,
    rim_top_alpha=0.28,
    rim_bot_alpha=0.06,
):
    """在 64×64 设计坐标系下绘制现代极简品牌图标（超采样抗锯齿）。"""
    ss = 2 if size >= 256 else 4
    S = size * ss
    k = S / 64.0

    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bw = (64.0 - 2.0 * pad_units) * k
    bw_i = max(1, int(round(bw)))
    rad = radius_units * k

    # 纯净对角双色微渐变（去除了繁杂高光气泡与厚描边）
    tex_n = max(64, min(256, int(round(bw / ss))))
    tex = Image.new("RGBA", (tex_n, tex_n), (0, 0, 0, 255))
    px = tex.load()
    inv = 1.0 / max(1, tex_n - 1)
    for y in range(tex_n):
        ny = y * inv
        for x in range(tex_n):
            nx = x * inv
            t = _clamp01(0.45 * nx + 0.55 * ny)
            r = round(c_start[0] + (c_end[0] - c_start[0]) * t)
            g = round(c_start[1] + (c_end[1] - c_start[1]) * t)
            b = round(c_start[2] + (c_end[2] - c_start[2]) * t)
            px[x, y] = (r, g, b, 255)

    grad = tex.resize((bw_i, bw_i), Image.BICUBIC)
    mask = Image.new("L", (bw_i, bw_i), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw_i - 1, bw_i - 1], radius=rad, fill=255)
    tile = Image.new("RGBA", (bw_i, bw_i), (0, 0, 0, 0))
    tile.paste(grad, (0, 0), mask)

    # 极细微内边缘描边（仅在大图标上呈现，保持克制极简）
    if rim_top_alpha > 0:
        rim_w = max(1, int(round(1.0 * k)))
        rim_mask = Image.new("L", (bw_i, bw_i), 0)
        ImageDraw.Draw(rim_mask).rounded_rectangle(
            [rim_w / 2.0, rim_w / 2.0, bw_i - 1 - rim_w / 2.0, bw_i - 1 - rim_w / 2.0],
            radius=max(1.0, rad - rim_w / 2.0), outline=255, width=rim_w
        )
        rg = Image.new("RGBA", (1, bw_i), (255, 255, 255, 0))
        rg_px = rg.load()
        for y in range(bw_i):
            ny = y / max(1, bw_i - 1)
            a = rim_top_alpha * (1.0 - ny) + rim_bot_alpha * ny
            rg_px[0, y] = (255, 255, 255, int(round(a * 255)))
        rim_layer = Image.new("RGBA", (bw_i, bw_i), (0, 0, 0, 0))
        rim_layer.paste(rg.resize((bw_i, bw_i), Image.BILINEAR), (0, 0), rim_mask)
        tile = Image.alpha_composite(tile, rim_layer)

    # 后层：左右两条柔和半透明白色竖向胶囊柱
    off = pad_units * k
    lx = lambda u: u * k - off
    ly = lambda v: v * k - off
    bar_r = (bar_w / 2.0) * k
    bar_rgba = (255, 255, 255, int(round(bar_alpha * 255)))
    back = Image.new("RGBA", (bw_i, bw_i), (0, 0, 0, 0))
    bd = ImageDraw.Draw(back)
    rx = 64.0 - bar_x - bar_w
    bd.rounded_rectangle([lx(bar_x), ly(bar_y), lx(bar_x + bar_w), ly(bar_y + bar_h)],
                         radius=bar_r, fill=bar_rgba)
    bd.rounded_rectangle([lx(rx), ly(bar_y), lx(rx + bar_w), ly(bar_y + bar_h)],
                         radius=bar_r, fill=bar_rgba)
    tile = Image.alpha_composite(tile, back)

    # 前层：纯白锐净 V 折线，与后柱交叠成现代极简 M（代表路由汇流）
    front = Image.new("RGBA", (bw_i, bw_i), (0, 0, 0, 0))
    fd = ImageDraw.Draw(front)
    vx_l = bar_x + bar_w / 2.0
    vx_r = 64.0 - vx_l
    vy_top = bar_y + bar_w / 2.0
    _draw_capsule_polyline(fd, [(lx(vx_l), ly(vy_top)), (lx(32.0), ly(v_mid_y)), (lx(vx_r), ly(vy_top))],
                           bar_w * k, (255, 255, 255, 255))
    tile = Image.alpha_composite(tile, front)

    ox = int(round(off))
    img.paste(tile, (ox, ox), tile)
    return img.resize((size, size), Image.LANCZOS)


def draw_template_icon(size=32):
    """macOS 菜单栏单色透明模板图标（极简圆角框 + 干净 M）。"""
    s = size * 8
    k = s / 64.0
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        [5 * k, 5 * k, 59 * k, 59 * k],
        radius=14 * k, outline=(0, 0, 0, 255), width=max(4, round(4.5 * k))
    )
    pts = [(19 * k, 42.5 * k), (19 * k, 22.5 * k), (32 * k, 35.5 * k),
           (45 * k, 22.5 * k), (45 * k, 42.5 * k)]
    _draw_capsule_polyline(draw, pts, 6.5 * k, (0, 0, 0, 255))
    return img.resize((size, size), Image.LANCZOS)


def main():
    master = draw_brand_icon(512, ORANGE_A, ORANGE_B)
    master.save(HERE / "icon.png")
    ico_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    master.resize((256, 256), Image.LANCZOS).save(HERE / "icon.ico", sizes=ico_sizes)
    try:
        master.save(HERE / "icon.icns", format="ICNS")
    except Exception as e:
        print("WARN: icon.icns save skipped:", e)

    tray_on = draw_brand_icon(64, ORANGE_A, ORANGE_B, pad_units=2.0, radius_units=15.0,
                              bar_x=14.0, bar_y=18.5, bar_w=7.6, bar_h=27.0,
                              bar_alpha=0.68, v_mid_y=36.5, rim_top_alpha=0.0, rim_bot_alpha=0.0)
    tray_off = draw_brand_icon(64, GREY_A, GREY_B, pad_units=2.0, radius_units=15.0,
                               bar_x=14.0, bar_y=18.5, bar_w=7.6, bar_h=27.0,
                               bar_alpha=0.62, v_mid_y=36.5, rim_top_alpha=0.0, rim_bot_alpha=0.0)
    tray_on.save(HERE / "icon-tray-on.png")
    tray_off.save(HERE / "icon-tray-off.png")
    draw_template_icon(32).save(HERE / "icon-template.png")
    print("Generated minimalist desktop icons in", HERE)


if __name__ == "__main__":
    main()
