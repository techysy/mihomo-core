#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成全平台 Mihomo Core 架构图（iOS 27 悬浮胶囊亮色与暗色 SVG）。"""
import html
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(ROOT, "docs")

PALETTES = {
    "light": {
        "canvas": "#ece9e3",
        "glow_a": "#ff6a00",
        "glow_a_op": "0.10",
        "glow_b": "#7896dc",
        "glow_b_op": "0.11",
        "col_bg": "#f7f5f1",
        "col_bg_op": "0.86",
        "col_border": "#e2ddd5",
        "col_title": "#57534e",
        "card_bg": "#ffffff",
        "card_border": "#e7e5e0",
        "accent_bg": "#fffaf5",
        "accent_border": "#fdba74",
        "core_bg": "#f4fdf8",
        "core_border": "#86efac",
        "title": "#1c1917",
        "sub": "#57534e",
        "muted": "#78716c",
        "arrow": "#78716c",
        "arrow_accent": "#ff6a00",
        "badge_bg": "#fff0e3",
        "badge_fg": "#c2410c",
        "badge_core_bg": "#dcfce7",
        "badge_core_fg": "#15803d",
        "badge_neu_bg": "#f0eee9",
        "badge_neu_fg": "#57534e",
        "shadow_color": "#3c322d",
        "shadow_op": "0.11",
        "inner_hi": "#ffffff",
        "inner_hi_op": "0.9",
    },
    "dark": {
        "canvas": "#16161a",
        "glow_a": "#ff8533",
        "glow_a_op": "0.18",
        "glow_b": "#6e91eb",
        "glow_b_op": "0.18",
        "col_bg": "#1e1e24",
        "col_bg_op": "0.94",
        "col_border": "#33333d",
        "col_title": "#b4b4c0",
        "card_bg": "#27272f",
        "card_border": "#3c3c48",
        "accent_bg": "#2e221b",
        "accent_border": "#c2581d",
        "core_bg": "#1a2b24",
        "core_border": "#22915c",
        "title": "#f5f5f7",
        "sub": "#d4d4dc",
        "muted": "#a1a1ad",
        "arrow": "#9e9eaa",
        "arrow_accent": "#ff9147",
        "badge_bg": "#452411",
        "badge_fg": "#fdba74",
        "badge_core_bg": "#163827",
        "badge_core_fg": "#6ee7b7",
        "badge_neu_bg": "#34343f",
        "badge_neu_fg": "#d4d4dc",
        "shadow_color": "#000000",
        "shadow_op": "0.34",
        "inner_hi": "#ffffff",
        "inner_hi_op": "0.10",
    },
}


def _esc(s):
    return html.escape(str(s), quote=True)


def _brand_mark(x, y, s=36):
    k = s / 64.0
    return (
        f'<g transform="translate({x},{y}) scale({k:.5f})">'
        '<rect x="4" y="4" width="56" height="56" rx="14" fill="url(#mhBase)"/>'
        '<rect x="4.5" y="4.5" width="55" height="55" rx="13.5" fill="none" stroke="#FFFFFF" stroke-opacity="0.24" stroke-width="1"/>'
        '<rect x="15" y="19" width="7.2" height="26" rx="3.6" fill="#FFFFFF" fill-opacity="0.68"/>'
        '<rect x="41.8" y="19" width="7.2" height="26" rx="3.6" fill="#FFFFFF" fill-opacity="0.68"/>'
        '<path d="M18.6 22.6L32 36L45.4 22.6" fill="none" stroke="#FFFFFF" stroke-width="7.2" stroke-linecap="round" stroke-linejoin="round"/>'
        '</g>'
    )


def _box(x, y, w, h, title, lines, p, kind="normal", badge=None):
    if kind == "accent":
        bg, bd = p["accent_bg"], p["accent_border"]
        bbg, bfg = p["badge_bg"], p["badge_fg"]
    elif kind == "core":
        bg, bd = p["core_bg"], p["core_border"]
        bbg, bfg = p["badge_core_bg"], p["badge_core_fg"]
    else:
        bg, bd = p["card_bg"], p["card_border"]
        bbg, bfg = p["badge_neu_bg"], p["badge_neu_fg"]
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{bg}" stroke="{bd}" stroke-width="1.2" filter="url(#cardShadow)"/>',
        f'<line x1="{x + 16}" y1="{y + 0.8}" x2="{x + w - 16}" y2="{y + 0.8}" stroke="{p["inner_hi"]}" stroke-opacity="{p["inner_hi_op"]}" stroke-width="1"/>',
        f'<text x="{x + 18}" y="{y + 28}" font-size="14.2" font-weight="700" fill="{p["title"]}">{_esc(title)}</text>',
    ]
    if badge:
        bw = max(56, len(badge) * 7.6 + 18)
        bx = x + w - bw - 12
        out.append(
            f'<rect x="{bx:.1f}" y="{y + 11}" width="{bw:.1f}" height="22" rx="11" fill="{bbg}"/>'
            f'<text x="{bx + bw / 2:.1f}" y="{y + 25.5}" text-anchor="middle" font-size="10.6" font-weight="700" fill="{bfg}">{_esc(badge)}</text>'
        )
    cy = y + 51
    for ln in lines:
        out.append(
            f'<text x="{x + 18}" y="{cy}" font-size="12" fill="{p["sub"]}">{_esc(ln)}</text>'
        )
        cy += 19
    return "\n".join(out)


def _arrow(x1, y1, x2, y2, color, marker="arr", dashed=False, label=None, label_bg=None, label_dy=0):
    mx = (x1 + x2) / 2
    dash = ' stroke-dasharray="5,4"' if dashed else ""
    path = f'<path d="M {x1} {y1} C {mx} {y1}, {mx} {y2}, {x2} {y2}" fill="none" stroke="{color}" stroke-width="1.85" stroke-linecap="round"{dash} marker-end="url(#{marker})"/>'
    if label:
        lx = mx
        ly = (y1 + y2) / 2 + label_dy
        lw = max(44, sum(11.5 if ord(ch) > 127 else 6.6 for ch in label) + 12)
        bg = label_bg or "#ffffff"
        path += (
            f'\n<rect x="{lx - lw / 2:.1f}" y="{ly - 12:.1f}" width="{lw:.1f}" height="17" rx="8.5" fill="{bg}" fill-opacity="0.94"/>'
            f'\n<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="10.4" font-weight="700" fill="{color}">{_esc(label)}</text>'
        )
    return path


def render_svg(theme):
    p = PALETTES[theme]
    W, H = 1200, 580
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Mihomo Core Cross-Platform Architecture">',
        '<style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"PingFang SC","Microsoft YaHei",sans-serif;}</style>',
        "<defs>",
        f'<filter id="cardShadow" x="-10%" y="-10%" width="120%" height="132%">'
        f'<feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="{p["shadow_color"]}" flood-opacity="{p["shadow_op"]}"/>'
        f'</filter>',
        f'<filter id="panelShadow" x="-5%" y="-5%" width="110%" height="114%">'
        f'<feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="{p["shadow_color"]}" flood-opacity="{p["shadow_op"]}"/>'
        f'</filter>',
        f'<radialGradient id="glowA" cx="8%" cy="0%" r="58%">'
        f'<stop offset="0%" stop-color="{p["glow_a"]}" stop-opacity="{p["glow_a_op"]}"/>'
        f'<stop offset="100%" stop-color="{p["glow_a"]}" stop-opacity="0"/>'
        f'</radialGradient>',
        f'<radialGradient id="glowB" cx="94%" cy="6%" r="52%">'
        f'<stop offset="0%" stop-color="{p["glow_b"]}" stop-opacity="{p["glow_b_op"]}"/>'
        f'<stop offset="100%" stop-color="{p["glow_b"]}" stop-opacity="0"/>'
        f'</radialGradient>',
        '<linearGradient id="mhBase" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#FF8C33"/><stop offset="100%" stop-color="#F24E00"/></linearGradient>',
        f'<marker id="arr" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M 1 1.6 L 8.6 5 L 1 8.4" fill="none" stroke="{p["arrow"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></marker>',
        f'<marker id="arrAccent" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M 1 1.6 L 8.6 5 L 1 8.4" fill="none" stroke="{p["arrow_accent"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></marker>',
        "</defs>",
        # Canvas background with iOS 27 radial tints
        f'<rect width="{W}" height="{H}" rx="24" fill="{p["canvas"]}"/>',
        f'<rect width="{W}" height="{H}" rx="24" fill="url(#glowA)"/>',
        f'<rect width="{W}" height="{H}" rx="24" fill="url(#glowB)"/>',
        # Header with brand icon
        _brand_mark(28, 18, 38),
        f'<text x="78" y="38" font-size="20" font-weight="800" fill="{p["title"]}">Mihomo Core 全平台架构</text>',
        f'<text x="328" y="38" font-size="12.8" fill="{p["muted"]}">轻量托盘 · 同源面板反代 · 状态页初始化 · Agent CLI · 一份引擎全端运行</text>',
        f'<rect x="1084" y="21" width="88" height="26" rx="13" fill="{p["badge_bg"]}"/>',
        f'<text x="1128" y="38" text-anchor="middle" font-size="11.5" font-weight="700" fill="{p["badge_fg"]}">iOS 27 UI</text>',
        # 3 Floating Panel Columns
        f'<rect x="28" y="68" width="352" height="486" rx="22" fill="{p["col_bg"]}" fill-opacity="{p["col_bg_op"]}" stroke="{p["col_border"]}" stroke-width="1.2" filter="url(#panelShadow)"/>',
        f'<text x="48" y="94" font-size="11.8" font-weight="700" letter-spacing="0.5" fill="{p["col_title"]}">1. 控制入口与交互层</text>',
        f'<rect x="424" y="68" width="356" height="486" rx="22" fill="{p["col_bg"]}" fill-opacity="{p["col_bg_op"]}" stroke="{p["col_border"]}" stroke-width="1.2" filter="url(#panelShadow)"/>',
        f'<text x="444" y="94" font-size="11.8" font-weight="700" letter-spacing="0.5" fill="{p["col_title"]}">2. 跨平台管理引擎（Python）</text>',
        f'<rect x="824" y="68" width="348" height="486" rx="22" fill="{p["col_bg"]}" fill-opacity="{p["col_bg_op"]}" stroke="{p["col_border"]}" stroke-width="1.2" filter="url(#panelShadow)"/>',
        f'<text x="844" y="94" font-size="11.8" font-weight="700" letter-spacing="0.5" fill="{p["col_title"]}">3. 内核运行时与分发产物</text>',
        # Column 1 Cards
        _box(44, 110, 320, 98, "桌面轻量托盘 (Win / macOS)", [
            "pystray + Pillow · 默认监听 127.0.0.1",
            "一键开关系统代理 / 允许局域网 / 规则模式",
            "首次无订阅自动打开 /setup 初始化向导",
        ], p, kind="accent", badge="Desktop"),
        _box(44, 221, 320, 98, "Web 状态页与初始化 (:9092)", [
            "/ · /setup · /init — 订阅初始化与更换",
            "自定义规则弹窗 · 内核与面板一键热更新",
            "悬浮胶囊 UI + /ui/ & /_api/ 同源反代",
        ], p, kind="accent", badge=":9092"),
        _box(44, 332, 320, 98, "CLI 与 Agent 接口 (mihomoctl)", [
            "doctor / status / sub / rules / sysproxy / api",
            "--json 结构化输出 · --yes 非交互确认",
            "本地直调引擎或 --remote 远程 HTTP 控制",
        ], p, badge="CLI"),
        _box(44, 443, 320, 94, "平台配置入口与环境变量", [
            "fnOS 应用设置 (config_callback) · Docker Env",
            "MIHOMO_DATA_DIR / MIHOMO_ALLOW_LAN / KEY",
        ], p),
        # Column 2 Cards
        _box(440, 110, 324, 132, "CoreManager 运行时", [
            "按平台隔离数据目录 (DATA_DIR)：",
            "  fnOS @appdata · Win %APPDATA% · ~/.mihomo-core",
            "自动探测/提取内核 (.gz/.zip) + 预置 Geo 数据",
            "桌面/容器托管内核子进程与 Win/Mac 系统代理",
        ], p, badge="core_manager"),
        _box(440, 256, 324, 136, "订阅校验 · 规则注入 · 原子落盘", [
            "拉取订阅并适配当前端口与 allow-lan 策略",
            "保留 custom-rules.txt，幂等注入自定义规则组",
            "mihomo -t 校验通过才替换 config.yaml",
            "失败自动回滚保留原配置，不破坏代理链路",
        ], p, kind="accent", badge="校验闭环"),
        _box(440, 406, 324, 131, "同源反代与跨端更新引擎", [
            ":9092/ui/* 与 /_api/* 同源 HTTP + WS 透传",
            "局域网 HTTP 与外网 HTTPS (FN Connect) 即连",
            "内核 & MetaCubeXD 只读目录降级落盘热更新",
        ], p, badge="status_server"),
        # Column 3 Cards
        _box(840, 110, 316, 150, "mihomo 内核 & MetaCubeXD", [
            "Mixed 代理 :7890 (HTTP + SOCKS5)",
            "Clash RESTful API :9090",
            "内置 MetaCubeXD 面板 (:9090/ui/)",
            "桌面走 127.0.0.1 · 服务端走局域网 0.0.0.0",
        ], p, kind="core", badge="Core"),
        _box(840, 274, 316, 263, "全平台交付矩阵 (v2.1.0)", [
            "• Windows：Setup 安装器 / Portable / mihomoctl.exe",
            "• macOS：arm64 & x64 .dmg (ad-hoc 签名)",
            "• Docker：ghcr.io/techysy/mihomo-core (多架构)",
            "• Linux Server：独立 .tar.gz + systemd unit",
            "• 包管理器：PyPI · Homebrew · winget",
            "• 飞牛 fnOS：x86 / ARM (.fpk & iframe)",
            "  保留 appname=mihomo-core，无缝升级",
        ], p, badge="6 大渠道"),
        # Arrows Col 1 -> Col 2
        _arrow(364, 159, 440, 165, p["arrow_accent"], marker="arrAccent"),
        _arrow(364, 270, 440, 320, p["arrow_accent"], marker="arrAccent"),
        _arrow(364, 286, 440, 458, p["arrow"], dashed=True),
        _arrow(364, 381, 440, 341, p["arrow"]),
        _arrow(364, 490, 440, 214, p["arrow"], dashed=True),
        # Arrows Col 2 -> Col 3
        _arrow(764, 175, 840, 162, p["arrow"]),
        _arrow(764, 322, 840, 195, p["arrow_accent"], marker="arrAccent", label="热重载", label_bg=p["canvas"], label_dy=-8),
        _arrow(764, 464, 840, 229, p["arrow"], label="/ui/ /_api/", label_bg=p["canvas"], label_dy=4),
        _arrow(764, 488, 840, 404, p["arrow"], dashed=True),
        "</svg>",
    ]
    return "\n".join(parts)


def main():
    os.makedirs(DOCS_DIR, exist_ok=True)
    for name, fname in (("light", "architecture-light.svg"), ("dark", "architecture.svg")):
        out = os.path.join(DOCS_DIR, fname)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(render_svg(name))
        print("Wrote", out)


if __name__ == "__main__":
    main()
