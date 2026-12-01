#!/usr/bin/env python3
"""把單頁 HTML 渲染成 PNG,並自動做「風格 / 版面」檢查。

用法(在專案根目錄執行):
    python3 skills/html-to-png/render.py html/*.html
    python3 skills/html-to-png/render.py html/01-card-diffusion.html --scale 2
    python3 skills/html-to-png/render.py html/*.html --strict      # 有警告就回傳錯誤碼 1

做的事:
  1. 以 .page 元素的實際尺寸開啟頁面(圖卡 / 海報 / 簡報尺寸由 CSS 決定)
  2. 等字體載入完成後,只截 .page 元素 → png/<同檔名>.png
  3. 檢查 A:有沒有顏色不在 7 色色票內          (風格一致)
  4. 檢查 B:淺色面積比例是否足夠、深色是否過多  (淺色系)
  5. 檢查 C:有沒有物件或文字超出外框 / 被切掉   (版面)

需求:python3 + playwright,以及系統上的 Chrome / Chromium(或 playwright 自帶的 chromium)。
"""
import argparse
import os
import pathlib
import shutil
import sys

from playwright.sync_api import sync_playwright

# 色票(與 STYLE.md §1、assets/style.css 完全相同)。只比對 RGB,不看透明度。
PALETTE_NAMED = [
    ("暖白牆", "#FBF8F3"), ("白", "#FFFFFF"), ("奶油", "#F3EBDF"), ("淺奶茶", "#E4D5C3"),
    ("奶茶", "#C4AB8F"), ("深暖灰棕", "#5C4D42"), ("腮紅", "#EBCFC5"),
]
PALETTE = {h for _, h in PALETTE_NAMED}

# 色彩比例上限 / 下限(單位 %,見 STYLE.md §1)。以「最接近的色票色」統計每個像素。
LIGHT_MIN = 80      # 暖白 + 白 + 奶油 至少
LIMITS_MAX = {"淺奶茶": 12, "奶茶": 10, "深暖灰棕": 6, "腮紅": 1}


def color_shares(png_path):
    """回傳 {色名: 百分比};沒有安裝 Pillow 時回傳 None(略過這項檢查)。"""
    try:
        from PIL import Image
    except ImportError:
        return None
    flat = []
    for _, h in PALETTE_NAMED:
        flat += [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    flat += [0] * (768 - len(flat))
    pal = Image.new("P", (1, 1)); pal.putpalette(flat)
    im = Image.open(png_path).convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE)
    hist = im.histogram()[:len(PALETTE_NAMED)]
    total = sum(hist) or 1
    return {name: hist[i] * 100 / total for i, (name, _) in enumerate(PALETTE_NAMED)}


CHECK_JS = r"""
(palette) => {
  const page = document.querySelector('.page');
  if (!page) return {error: '找不到 .page 元素'};
  const pr = page.getBoundingClientRect();
  const frame = parseFloat(getComputedStyle(page).getPropertyValue('--frame')) || 0;
  const hex = (c) => {
    const m = c.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
    if (!m) return null;
    if (m[4] !== undefined && parseFloat(m[4]) === 0) return null;      // 全透明不算
    return '#' + [m[1], m[2], m[3]].map(n => (+n).toString(16).padStart(2, '0')).join('').toUpperCase();
  };
  const badColors = {}, overflow = [], clipped = [];
  const tag = (el) => el.tagName.toLowerCase() + (el.className && el.className.baseVal === undefined && el.className ? '.' + String(el.className).split(' ')[0] : '');
  for (const el of page.querySelectorAll('*')) {
    const cs = getComputedStyle(el);
    const props = ['color', 'backgroundColor', 'borderTopColor', 'borderBottomColor', 'borderLeftColor', 'borderRightColor'];
    // SVG 的 fill / stroke 只檢查真正會畫出來的圖形(根 <svg> 與 <g> 的預設黑色不算)
    if (el instanceof SVGElement && !['svg', 'g'].includes(el.tagName.toLowerCase())) { props.push('fill', 'stroke'); }
    for (const p of props) {
      const v = cs[p]; if (!v || v === 'none' || v.startsWith('url(')) continue;
      if (p.startsWith('border') && parseFloat(cs[p.replace('Color', 'Width')]) === 0) continue;
      const h = hex(v);
      if (h && !palette.includes(h)) (badColors[h] = badColors[h] || new Set()).add(tag(el));
    }
    // 版面:是否超出虛線外框(裝飾用的 .tape / .deco / svg 內部元素除外)
    if (el.classList.contains('content') || el.closest('.tape, .deco') || (el instanceof SVGElement && el.tagName.toLowerCase() !== 'svg')) continue;
    const r = el.getBoundingClientRect(); if (r.width === 0 || r.height === 0) continue;
    const tol = 2;
    if (r.left < pr.left + frame - tol || r.top < pr.top + frame - tol ||
        r.right > pr.right - frame + tol || r.bottom > pr.bottom - frame + tol) {
      overflow.push(tag(el) + ' → ' + (el.textContent || '').trim().slice(0, 18));
    }
    // 版面:文字被容器切掉
    if ((cs.overflow !== 'visible') && (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1) && !el.classList.contains('page')) {
      clipped.push(tag(el));
    }
  }
  return {
    w: Math.round(pr.width), h: Math.round(pr.height),
    badColors: Object.fromEntries(Object.entries(badColors).map(([k, v]) => [k, [...v].slice(0, 4)])),
    overflow, clipped,
  };
}
"""


def find_chrome():
    for env in ("CHROME_PATH",):
        if os.environ.get(env):
            return os.environ[env]
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    return None  # 交給 playwright 自帶的 chromium


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", nargs="+", help="要渲染的 HTML 檔")
    ap.add_argument("--out", default="png", help="輸出資料夾(預設 png)")
    ap.add_argument("--scale", type=float, default=1.0, help="解析度倍率(預設 1,想要更清晰用 2)")
    ap.add_argument("--strict", action="store_true", help="有任何警告就以錯誤碼 1 結束")
    args = ap.parse_args()

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    warnings = 0

    with sync_playwright() as p:
        chrome = find_chrome()
        kw = {"args": ["--no-sandbox", "--allow-file-access-from-files"]}
        if chrome:
            kw["executable_path"] = chrome
        browser = p.chromium.launch(**kw)
        for f in args.html:
            path = pathlib.Path(f).resolve()
            page = browser.new_page(viewport={"width": 2400, "height": 2000}, device_scale_factor=args.scale)
            page.goto(path.as_uri())
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(150)
            res = page.evaluate(CHECK_JS, sorted(PALETTE))
            if "error" in res:
                print(f"✗ {path.name}: {res['error']}")
                warnings += 1
                page.close()
                continue
            target = out / (path.stem + ".png")
            page.locator(".page").screenshot(path=str(target))
            page.close()

            problems = []
            shares = color_shares(target)
            if shares:
                light = shares["暖白牆"] + shares["白"] + shares["奶油"]
                if light < LIGHT_MIN:
                    problems.append(f"淺色(暖白+白+奶油)只佔 {light:.0f}%,低於 {LIGHT_MIN}%")
                for name, cap in LIMITS_MAX.items():
                    if shares[name] > cap:
                        problems.append(f"{name} 佔 {shares[name]:.1f}%,超過 {cap}%")
            for color, who in res["badColors"].items():
                problems.append(f"色票外的顏色 {color}(在 {', '.join(who)})")
            if res["overflow"]:
                problems.append("超出外框:" + "；".join(res["overflow"][:6]))
            if res["clipped"]:
                problems.append("內容被切掉:" + ", ".join(res["clipped"][:6]))
            status = "✓" if not problems else "⚠"
            print(f"{status} {path.name} → {target}  ({res['w']}×{res['h']} @ {args.scale}x)")
            if shares:
                print("    色彩比例:亮部 {:.0f}%｜淺奶茶 {:.0f}%｜奶茶線條 {:.0f}%｜文字 {:.0f}%｜腮紅 {:.1f}%".format(
                    shares["暖白牆"] + shares["白"] + shares["奶油"], shares["淺奶茶"], shares["奶茶"],
                    shares["深暖灰棕"], shares["腮紅"]))
            for pr in problems:
                print("    -", pr)
            warnings += len(problems)
        browser.close()

    print(f"\n完成。警告 {warnings} 項。")
    if args.strict and warnings:
        sys.exit(1)


if __name__ == "__main__":
    main()
