# 第十一課插圖：簡單的圖示卡（SVG 內放表情符號）；圍牆自己畫。
def card(emoji, bg="#eef6fb"):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 120">'
            f'<rect width="100%" height="100%" rx="12" fill="{bg}"/>'
            f'<text x="80" y="82" font-size="68" text-anchor="middle">{emoji}</text></svg>')
def scene(items, bg="#eef6fb", ground=None, extra=""):
    g = f'<rect y="150" width="320" height="50" fill="{ground}"/>' if ground else ""
    t = "".join(f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="middle">{e}</text>' for e, x, y, z in items)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="{bg}"/>{g}{extra}{t}</svg>'
def strip(*panels):
    n = len(panels); w = 320 // n; out = ""
    for k, items in enumerate(panels):
        x0 = k * w; out += f'<rect x="{x0 + 4}" y="4" width="{w - 8}" height="192" rx="10" fill="#fff" stroke="#bcd"/>'
        out += "".join(f'<text x="{x0 + x}" y="{y}" font-size="{z}" text-anchor="middle">{e}</text>' for e, x, y, z in items)
        if k < n - 1: out += f'<text x="{x0 + w}" y="108" font-size="22" text-anchor="middle" fill="#789">▶</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="#eef3f6"/>{out}</svg>'
def wall(x, y, w, h, c="#b5674d"):
    """一道磚牆"""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
    for r in range(0, h, 14):
        out += f'<line x1="{x}" y1="{y+r}" x2="{x+w}" y2="{y+r}" stroke="#8a4a36" stroke-width="2"/>'
        off = 0 if (r // 14) % 2 == 0 else 14
        for k in range(off, w, 28): out += f'<line x1="{x+k}" y1="{y+r}" x2="{x+k}" y2="{y+min(r+14,h)}" stroke="#8a4a36" stroke-width="2"/>'
    return out
def svg(body, bg="#eef6fb", ground=None):
    g = f'<rect y="150" width="320" height="50" fill="{ground}"/>' if ground else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="{bg}"/>{g}{body}</svg>'
def em(e, x, y, z): return f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="middle">{e}</text>'

ART = {
    # 語詞情境圖
    "w_song": scene([("🐦", 120, 120, 80), ("🎵", 210, 80, 50), ("🎶", 250, 140, 44)], bg="#eaf6ff"),
    "w_happy": scene([("😊", 120, 140, 90), ("🌷", 230, 160, 60), ("🌼", 270, 110, 40)], bg="#fff6e0"),
    "w_visit": strip([("🚶", 53, 140, 60)], [("🏠", 60, 120, 60), ("👋", 30, 170, 36)]),
    "w_avoid": scene([("☔", 120, 140, 90), ("🌧️", 230, 80, 54)], bg="#e6f0fb"),
    "w_only": strip([("⚽", 53, 110, 50), ("🌧️", 53, 60, 34)], [("🏠", 60, 100, 50), ("🧩", 50, 160, 36)]),
    "w_leave": svg(em("🚪", 90, 140, 80) + em("🚶", 200, 160, 64) + em("➡️", 270, 110, 40), bg="#f3f3f3"),
    "w_long": scene([("❄️", 90, 80, 50), ("⏳", 170, 140, 80), ("❄️", 260, 70, 40)], bg="#e8f0fa"),
    "w_dry": scene([("🥀", 110, 150, 90), ("🍂", 220, 150, 60)], bg="#f5ecdf"),
    "w_bloom": strip([("🌱", 53, 140, 56)], [("🌸", 53, 130, 70)]),
    "w_aha": scene([("😮", 120, 140, 90), ("💡", 220, 80, 64)], bg="#fff8e0"),
    "w_tear": svg(wall(40, 70, 110, 80) + em("➡️", 180, 120, 36) + em("🧱", 250, 150, 50) + em("🧱", 290, 160, 34), bg="#eef6fb", ground="#cde8b5"),
    "w_free": scene([("🐟", 110, 120, 70), ("🐦", 220, 80, 60), ("☁️", 260, 150, 44)], bg="#dff1fb"),
    "w_flowers": scene([("🌸", 70, 150, 54), ("🌷", 130, 160, 54), ("🌼", 190, 150, 54), ("🌺", 250, 160, 54)], bg="#e6f6e6", ground="#cde8b5"),
    "w_birds": scene([("🐦", 100, 80, 54), ("🎵", 170, 60, 36), ("🌸", 130, 160, 54), ("🌷", 230, 160, 54)], bg="#eaf8ee", ground="#cde8b5"),

    # 背景知識、圍牆前後
    "author": scene([("📖", 110, 140, 90), ("👨‍🦰", 220, 140, 70)], bg="#fdf1e6"),
    "seasons": strip([("🌸", 53, 120, 60)], [("❄️", 53, 120, 60)]),
    "wall": svg(wall(60, 60, 200, 90) + em("🌳", 160, 50, 40) + em("🧒", 290, 175, 40), bg="#e6f4ff", ground="#cde8b5"),
    "wall_up": svg(em("🌳", 150, 70, 60) + em("❄️", 80, 50, 30) + wall(20, 100, 280, 70) + em("😢", 290, 190, 30), bg="#e3e9f0", ground="#d9d9d9"),
    "wall_down": svg(em("🌸", 70, 150, 50) + em("🧒", 140, 170, 50) + em("👧", 200, 170, 50) + em("🌷", 260, 150, 50) + em("🐦", 250, 60, 40), bg="#eaf8ee", ground="#cde8b5"),

    # 聽題選答的選項圖
    "garden": card("🌷", "#eaf8ee"), "school": card("🏫", "#eef6fb"), "castle": card("🏰", "#f3ecff"),
    "visit": card("🚪", "#fdf1e6"), "flower": card("💐", "#fff0f5"), "tree": card("🌳", "#eaf8ee"),
    "house": card("🏠", "#f3f3f3"), "hole": card("🕳️", "#f5ecdf"), "door": card("🚪", "#eef6fb"),
    "window": card("🪟", "#eef6fb"), "tear": card("🔨", "#fdf1e6"), "paint": card("🎨", "#fff8e0"),
    "laugh": card("😆", "#fff8e0"), "rain": card("🌧️", "#e6f4ff"), "song": card("🎤", "#f3ecff"),

    # 句型看圖練習
    "mf_wall": svg(wall(120, 70, 160, 80) + em("🧔", 70, 150, 80) + em("🧒", 300, 185, 30), bg="#e6f4ff", ground="#cde8b5"),
    "mf_rain": scene([("☂️", 120, 140, 80), ("🧒", 200, 160, 64), ("🌧️", 250, 70, 50)], bg="#e6f0fb"),
    "mf_coat": scene([("🧥", 120, 140, 80), ("🥶", 220, 120, 60), ("❄️", 270, 60, 36)], bg="#e8f0fa"),
    "gd_grass": scene([("👣", 110, 150, 60), ("🌿", 200, 150, 60), ("🌱", 260, 160, 44)], bg="#eaf8ee", ground="#cde8b5"),
    "gd_flower": scene([("🏃", 100, 150, 64), ("🌸", 200, 150, 54), ("🌼", 260, 160, 44)], bg="#eaf8ee", ground="#cde8b5"),
    "gd_bird": scene([("🤸", 100, 150, 64), ("🐦", 210, 80, 54), ("🐦", 270, 60, 36)], bg="#dff1fb", ground="#cde8b5"),
    "zc_dog": scene([("🐶", 110, 150, 80), ("🏠", 220, 130, 70), ("🎉", 270, 60, 36)], bg="#fff4e6"),
    "zc_bike": scene([("🚲", 140, 150, 90), ("😄", 240, 90, 50)], bg="#eef6fb", ground="#d9d9d9"),
    "zc_garden": scene([("🧱", 70, 160, 44), ("🧒", 150, 160, 54), ("🌸", 220, 150, 54), ("🐦", 260, 60, 40)], bg="#eaf8ee", ground="#cde8b5"),
}
