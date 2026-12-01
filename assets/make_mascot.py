#!/usr/bin/env python3
"""產生原創角色「拱拱」(一座會動的小拱門)的各姿勢 SVG,以及 scene.svg / noise.svg。

設計重點:身體(拱門 + 基座 + 拱心石)、臉、配色全部共用同一組常數,
只有「手臂與道具」隨姿勢改變,所以每個姿勢看起來都是同一個角色。
配色全部取自色票(淺色系),不使用任何飽和色。

用法:  python3 assets/make_mascot.py
"""
import pathlib

OUT = pathlib.Path(__file__).parent
# 色票(與 STYLE.md §1、assets/style.css 相同)
WALL, WHITE, CREAM, LATTE, TEA, INK, BLUSH = (
    "#FBF8F3", "#FFFFFF", "#F3EBDF", "#E4D5C3", "#C4AB8F", "#5C4D42", "#EBCFC5")

# ---- 共用零件(身體與臉) -----------------------------------------------------
PLINTH = f'<rect x="52" y="274" width="196" height="26" rx="3" fill="{CREAM}" stroke="{TEA}" stroke-width="5" stroke-linejoin="round"/>'
BODY = (f'<path d="M72 276 V112 A78 78 0 0 1 228 112 V276 Z" fill="{LATTE}" '
        f'stroke="{TEA}" stroke-width="5" stroke-linejoin="round"/>')
INNER = (f'<path d="M94 276 V116 A56 56 0 0 1 206 116 V276 Z" fill="{WHITE}" '
         f'stroke="{TEA}" stroke-width="3" stroke-linejoin="round"/>')
KEYSTONE = (f'<path d="M135 26 L165 26 L161 53 L139 53 Z" fill="{CREAM}" '
            f'stroke="{TEA}" stroke-width="4" stroke-linejoin="round"/>')
CHEEKS = "".join(f'<ellipse cx="{x}" cy="196" rx="12" ry="7.5" fill="{BLUSH}"/>' for x in (111, 189))


def arm(d):
    """有外框的圓管手臂:外層奶茶、內層淺奶茶(與身體同色)。"""
    return (f'<path d="{d}" fill="none" stroke="{TEA}" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{LATTE}" stroke-width="8" stroke-linecap="round"/>')


def eyes(kind="dot"):
    if kind == "happy":
        return "".join(
            f'<path d="M{x-10} 176 Q{x} 160 {x+10} 176" fill="none" stroke="{INK}" '
            f'stroke-width="5" stroke-linecap="round"/>' for x in (128, 172))
    dx, dy = (4, -4) if kind == "look" else (0, 0)
    return "".join(
        f'<circle cx="{x+dx}" cy="{170+dy}" r="8.5" fill="{INK}"/>'
        f'<circle cx="{x+dx+3}" cy="{170+dy-3}" r="2.8" fill="{WHITE}"/>' for x in (128, 172))


def mouth(kind="smile"):
    if kind == "open":
        return (f'<path d="M139 190 Q150 214 161 190 Z" fill="{BLUSH}" stroke="{INK}" '
                f'stroke-width="4" stroke-linejoin="round"/>')
    if kind == "o":
        return f'<ellipse cx="150" cy="198" rx="5" ry="6.5" fill="{INK}"/>'
    return (f'<path d="M140 191 Q150 203 160 191" fill="none" stroke="{INK}" '
            f'stroke-width="5" stroke-linecap="round"/>')


def sparkle(cx, cy, s=14):
    k = s * 0.28
    d = (f"M{cx} {cy-s} Q{cx+k} {cy-k} {cx+s} {cy} Q{cx+k} {cy+k} {cx} {cy+s} "
         f"Q{cx-k} {cy+k} {cx-s} {cy} Q{cx-k} {cy-k} {cx} {cy-s} Z")
    return f'<path d="{d}" fill="{CREAM}" stroke="{TEA}" stroke-width="3.5" stroke-linejoin="round"/>'


def arcs(*ds):
    return "".join(f'<path d="{d}" fill="none" stroke="{TEA}" stroke-width="5" stroke-linecap="round"/>' for d in ds)


def svg(inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 0 340 316" '
            f'width="340" height="316">{inner}</svg>\n')


def build(back="", front="", eye="dot", mth="smile"):
    return svg(back + PLINTH + BODY + INNER + KEYSTONE + CHEEKS + eyes(eye) + mouth(mth) + front)


# ---- 各姿勢 -----------------------------------------------------------------
PENCIL = (f'<g transform="rotate(24 276 112)">'
          f'<rect x="266" y="74" width="20" height="56" rx="2" fill="{CREAM}" stroke="{TEA}" stroke-width="4" stroke-linejoin="round"/>'
          f'<rect x="266" y="62" width="20" height="14" rx="3" fill="{BLUSH}" stroke="{TEA}" stroke-width="4" stroke-linejoin="round"/>'
          f'<path d="M266 130 L276 152 L286 130 Z" fill="{LATTE}" stroke="{TEA}" stroke-width="4" stroke-linejoin="round"/>'
          f'<path d="M272.5 144 L276 152 L279.5 144 Z" fill="{INK}"/></g>')

POSES = {
    # 揮手打招呼
    "wave": build(
        back=arm("M72 208 Q44 218 46 246") + arm("M228 198 Q264 184 260 140"),
        front=arcs("M274 112 Q286 126 282 144", "M287 102 Q304 122 298 148") + sparkle(-2, 66),
        eye="dot", mth="open"),
    # 思考中:手托下巴、頭上有問號
    "think": build(
        back=arm("M72 208 Q44 218 46 246"),
        front=arm("M228 204 Q238 232 196 230")
        + f'<path d="M236 60 Q236 42 252 42 Q268 42 268 58 Q268 70 254 76 Q249 80 249 90" '
          f'fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
          f'<circle cx="249" cy="106" r="4.5" fill="{INK}"/>',
        eye="look", mth="o"),
    # 用小棒子指向旁邊
    "point": build(
        back=arm("M72 208 Q44 218 46 246") + arm("M228 204 L270 198")
        + f'<path d="M270 198 L298 152" stroke="{TEA}" stroke-width="7" stroke-linecap="round"/>'
          f'<circle cx="300" cy="148" r="8" fill="{BLUSH}" stroke="{TEA}" stroke-width="4"/>',
        eye="dot", mth="smile"),
    # 拿鉛筆畫圖
    "draw": build(
        back=arm("M72 208 Q44 218 46 246") + arm("M228 200 Q262 192 260 156"),
        front=PENCIL + sparkle(-2, 62, 12),
        eye="dot", mth="smile"),
    # 開心舉雙手
    "cheer": build(
        back=arm("M72 196 Q36 184 40 138") + arm("M228 196 Q264 184 260 138"),
        front=sparkle(-2, 56) + sparkle(290, 48, 16) + sparkle(280, 196, 10),
        eye="happy", mth="open"),
}

# ---- 示意圖:scene(一座歐式立面)與 noise(雜訊顆粒) ---------------------------
SCENE = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 180" width="140" height="180">
<rect width="140" height="180" fill="{CREAM}"/>
<circle cx="108" cy="36" r="13" fill="{WHITE}" stroke="{TEA}" stroke-width="2.5"/>
<path d="M12 86 L70 54 L128 86 Z" fill="{LATTE}" stroke="{TEA}" stroke-width="2.5" stroke-linejoin="round"/>
<rect x="18" y="86" width="104" height="84" fill="{WHITE}" stroke="{TEA}" stroke-width="2.5"/>
<rect x="24" y="92" width="9" height="78" fill="{CREAM}" stroke="{TEA}" stroke-width="2"/>
<rect x="107" y="92" width="9" height="78" fill="{CREAM}" stroke="{TEA}" stroke-width="2"/>
<path d="M54 170 V124 A16 16 0 0 1 86 124 V170 Z" fill="{LATTE}" stroke="{TEA}" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M38 120 V110 A7 7 0 0 1 52 110 V120 Z" fill="{LATTE}" stroke="{TEA}" stroke-width="2" stroke-linejoin="round"/>
<path d="M88 120 V110 A7 7 0 0 1 102 110 V120 Z" fill="{LATTE}" stroke="{TEA}" stroke-width="2" stroke-linejoin="round"/>
<rect x="10" y="170" width="120" height="10" fill="{LATTE}" stroke="{TEA}" stroke-width="2.5"/>
</svg>
'''
NOISE = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 180" width="140" height="180">
<filter id="n" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="11" result="t"/>
  <feColorMatrix type="matrix" values="0.62 0 0 0 0.46  0 0.60 0 0 0.42  0 0 0.56 0 0.36  0 0 0 0 1"/>
</filter>
<rect width="140" height="180" filter="url(#n)"/>
</svg>
'''

if __name__ == "__main__":
    for old in OUT.glob("momo-*.svg"):      # 清掉舊角色,避免混用
        old.unlink()
    for name, content in POSES.items():
        (OUT / f"arch-{name}.svg").write_text(content, encoding="utf-8")
    (OUT / "scene.svg").write_text(SCENE, encoding="utf-8")
    (OUT / "noise.svg").write_text(NOISE, encoding="utf-8")
    print("已產生:", ", ".join(f"arch-{n}.svg" for n in POSES), "scene.svg noise.svg")
