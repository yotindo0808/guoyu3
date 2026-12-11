# 第十二課插圖：簡單的圖示卡（SVG 內放表情符號）。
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
def svg(body, bg="#eef6fb", ground=None):
    g = f'<rect y="150" width="320" height="50" fill="{ground}"/>' if ground else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="{bg}"/>{g}{body}</svg>'
def em(e, x, y, z): return f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="middle">{e}</text>'
CAT = "🐈‍⬛"

ART = {
    # 語詞情境圖
    "w_farm": scene([("🚜", 90, 160, 60), ("🐓", 170, 160, 50), ("🐄", 250, 160, 60), ("🌾", 60, 90, 40)], bg="#eaf8ee", ground="#cde8b5"),
    "w_envy": scene([(CAT, 100, 150, 80), ("😍", 150, 70, 40), ("🐓", 240, 150, 70)], bg="#fff4e6"),
    "w_copy": strip([("🐓", 53, 130, 60), ("📣", 85, 70, 30)], [(CAT, 53, 130, 60), ("📣", 85, 70, 30)]),
    "w_comb": scene([("🐓", 160, 150, 110)], bg="#fff0e6", ground="#e9dcc3"),
    "w_hoarse": scene([(CAT, 110, 150, 80), ("😖", 160, 70, 40), ("💨", 230, 110, 50)], bg="#f3f3f3"),
    "w_shy": scene([("😳", 130, 140, 90), ("💦", 210, 80, 40)], bg="#fdecf3"),
    "w_grace": scene([("🦢", 160, 130, 100)], bg="#dff1fb", extra='<path d="M0 160 Q80 150 160 160 T320 160 V200 H0 Z" fill="#9fd3ef"/>'),
    "w_wet": scene([(CAT, 150, 150, 90), ("💧", 230, 120, 30), ("💧", 90, 110, 26), ("💧", 210, 170, 24)], bg="#e6f0fb"),
    "w_like": scene([("💧", 100, 130, 70), ("🟰", 160, 120, 40), ("😢", 230, 130, 70)], bg="#eef3f6"),
    "w_down": scene([("😞", 140, 140, 90), ("🌧️", 230, 70, 54)], bg="#e3e9f0"),
    "w_squirrel": scene([("🐿️", 150, 150, 100), ("🌰", 240, 160, 40)], bg="#fdf1e6", ground="#d9c7a7"),
    "w_feather": scene([("🪶", 160, 140, 100)], bg="#f3ecff"),
    "w_show": scene([("🌟", 120, 120, 70), ("💪", 220, 140, 70)], bg="#fff8e0"),
    "w_clap": scene([("👏", 120, 140, 80), ("👏", 220, 120, 60), ("🎉", 270, 60, 40)], bg="#fff4e6"),

    # 背景知識、三次模仿
    "farm": scene([("🏡", 70, 140, 70), ("🐓", 150, 165, 44), ("🦢", 210, 165, 44), (CAT, 270, 170, 44), ("🌳", 280, 90, 50)], bg="#e6f4ff", ground="#cde8b5"),
    "copy": strip([("🐿️", 53, 130, 60)], [(CAT, 53, 130, 60), ("❓", 80, 70, 30)]),
    "star": scene([("🌟", 110, 120, 70), ("🏃", 200, 160, 50), ("🎨", 260, 100, 44)], bg="#fff8e0"),
    "rooster": scene([("🐓", 130, 150, 90), ("🎵", 220, 80, 44), (CAT, 260, 170, 40)], bg="#fff4e6", ground="#e9dcc3"),
    "goose": scene([("🦢", 120, 130, 80), (CAT, 240, 140, 50), ("💦", 250, 90, 30)], bg="#dff1fb", extra='<path d="M0 150 Q80 140 160 150 T320 150 V200 H0 Z" fill="#9fd3ef"/>'),
    "squirrel": scene([("🌳", 100, 140, 110), ("🐿️", 120, 80, 40), ("🌰", 200, 160, 30), (CAT, 260, 170, 44)], bg="#eaf8ee", ground="#cde8b5"),

    # 聽題選答的選項圖
    "black": card("🐈‍⬛", "#f3f3f3"), "white": card("🤍", "#eef6fb"), "yellow": card("💛", "#fff8e0"),
    "sink": card("⬇️", "#dff1fb"), "swim": card("🏊", "#dff1fb"), "fly": card("🕊️", "#e6f4ff"),
    "teeth": card("🦷", "#fdf1e6"), "hand": card("✋", "#fdf1e6"), "rock": card("🪨", "#f3f3f3"),
    "tail": card("〰️", "#f3ecff"), "ear": card("👂", "#fdf1e6"), "nose": card("👃", "#fdf1e6"),
    "clap": card("👏", "#fff8e0"), "hole": card("🕳️", "#f5ecdf"),

    # 句型看圖練習
    "jy_cat": scene([(CAT, 120, 150, 90), ("👏", 220, 90, 50), ("🌟", 260, 150, 40)], bg="#fff8e0"),
    "jy_run": scene([("🏃", 130, 150, 90), ("💪", 230, 100, 54)], bg="#eaf8ee", ground="#cde8b5"),
    "jy_water": scene([("🥤", 130, 140, 90), ("😊", 230, 110, 54)], bg="#e6f0fb"),
    "dx_nut": strip([("🌰", 53, 130, 64)], [("🪨", 53, 130, 64)]),
    "dx_apple": strip([("😊", 53, 130, 64)], [("🍎", 53, 130, 64)]),
    "dx_ice": strip([("🥛", 53, 130, 64)], [("🧊", 53, 130, 64)]),
    "yz_goose": scene([("🦢", 120, 140, 80), ("💭", 210, 90, 60), (CAT, 214, 98, 28)], bg="#dff1fb"),
    "yz_rain": scene([("🌧️", 120, 110, 80), ("🙏", 230, 150, 60)], bg="#e6f0fb"),
    "yz_wing": scene([("🧒", 120, 150, 80), ("💭", 220, 90, 70), ("🕊️", 222, 98, 36)], bg="#e6f4ff"),
}
