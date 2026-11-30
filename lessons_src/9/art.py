# 第九課插圖：簡單的圖示卡（SVG 內放表情符號），魚屋（巴拉告）自己畫。
def card(emoji, bg="#eef6fb"):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 120">'
            f'<rect width="100%" height="100%" rx="12" fill="{bg}"/>'
            f'<text x="80" y="82" font-size="68" text-anchor="middle">{emoji}</text></svg>')
def scene(items, bg="#eef6fb", ground=None):
    """情境圖：items 為 (表情符號, x, y, 大小)，ground 為地面顏色。畫布 320×200。"""
    g = f'<rect y="150" width="320" height="50" fill="{ground}"/>' if ground else ""
    t = "".join(f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="middle">{e}</text>' for e, x, y, z in items)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="{bg}"/>{g}{t}</svg>'
def strip(*panels):
    """連環圖：兩到三格，以箭頭連接。畫布 320×200。"""
    n = len(panels); w = 320 // n; out = ""
    for k, items in enumerate(panels):
        x0 = k * w; out += f'<rect x="{x0 + 4}" y="4" width="{w - 8}" height="192" rx="10" fill="#fff" stroke="#bcd"/>'
        out += "".join(f'<text x="{x0 + x}" y="{y}" font-size="{z}" text-anchor="middle">{e}</text>' for e, x, y, z in items)
        if k < n - 1: out += f'<text x="{x0 + w}" y="108" font-size="22" text-anchor="middle" fill="#789">▶</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="#eef3f6"/>{out}</svg>'

# ── 魚屋（巴拉告）：上層水生植物和葉子、中層細樹枝、底層中空的大竹子 ──
def layer_top(x0=20, w=280, y=40):
    leaves = "".join(f'<ellipse cx="{x0 + 18 + i * 34}" cy="{y + (i % 2) * 6}" rx="22" ry="9" fill="#5aa64a" stroke="#3d7d33" stroke-width="1.5" transform="rotate({-12 if i % 2 else 10} {x0 + 18 + i * 34} {y})"/>' for i in range(w // 34))
    return leaves + "".join(f'<path d="M{x0 + 30 + i * 60} {y + 4} q-6 -26 4 -34" fill="none" stroke="#3d7d33" stroke-width="3"/>' for i in range(w // 60))
def layer_mid(x0=20, w=280, y=95):
    out = ""
    for i in range(w // 14):
        x = x0 + 6 + i * 14
        out += f'<line x1="{x}" y1="{y - 18}" x2="{x + 18}" y2="{y + 18}" stroke="#8a5a3c" stroke-width="3" stroke-linecap="round"/>'
        out += f'<line x1="{x + 14}" y1="{y - 18}" x2="{x - 2}" y2="{y + 18}" stroke="#a7744c" stroke-width="2" stroke-linecap="round"/>'
    return out
def layer_bot(x0=20, w=280, y=150):
    return "".join(f'<rect x="{x0 + 4 + i * 30}" y="{y - 14}" width="28" height="28" rx="14" fill="#c9d66e" stroke="#7d8b2e" stroke-width="2"/><circle cx="{x0 + 18 + i * 30}" cy="{y}" r="8" fill="#3c4a2a"/>' for i in range(w // 30))
def fishhouse(mark=None, fish=True):
    """整座魚屋；mark 是要框起來的那一層（top／mid／bot）"""
    box = {"top": (16, 18, 288, 50), "mid": (16, 72, 288, 50), "bot": (16, 128, 288, 46)}
    hl = ""
    if mark: x, y, w, h = box[mark]; hl = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fff6" stroke="#e2735f" stroke-width="5"/>'
    f = ('<text x="250" y="46" font-size="26">🐟</text><text x="70" y="104" font-size="18">🐟</text><text x="200" y="110" font-size="16">🦐</text>'
         '<text x="120" y="162" font-size="22">🐟</text>') if fish else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="#cfe9f5"/>'
            '<rect y="22" width="320" height="160" fill="#8fc8e2"/><rect y="176" width="320" height="24" fill="#9b7b55"/>'
            f'{hl}{layer_top()}{layer_mid()}{layer_bot()}{f}</svg>')
def one_layer(kind, bg):
    inner = {"top": layer_top(30, 260, 70), "mid": layer_mid(30, 260, 70), "bot": layer_bot(25, 270, 70)}[kind]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 140"><rect width="100%" height="100%" rx="14" fill="{bg}"/>{inner}</svg>'

ART = {
    # 語詞情境圖
    "w_hualien": scene([("⛰️", 80, 130, 90), ("🌊", 230, 150, 70), ("🚂", 170, 70, 40)], bg="#e8f4ff"),
    "w_mataian": scene([("🌾", 60, 150, 50), ("🪷", 130, 160, 44), ("🦆", 210, 150, 46), ("⛰️", 260, 80, 60)], bg="#e6f4ea", ground="#8fc8e2"),
    "w_wetland": scene([("🌾", 50, 150, 54), ("🐸", 120, 165, 36), ("🪷", 180, 165, 40), ("🦆", 250, 150, 50), ("🐟", 150, 190, 22)], bg="#e6f4ea", ground="#8fc8e2"),
    "w_amis": scene([("🏞️", 90, 140, 90), ("🎣", 200, 130, 50), ("🐟", 260, 160, 40)], bg="#fff6e6"),
    "w_special": scene([("🐟", 70, 130, 44), ("🐟", 130, 130, 44), ("🐠", 220, 120, 70), ("⭐", 265, 60, 34)], bg="#e6f4ff"),
    "w_way": strip([("🪵", 53, 110, 50), ("🌿", 53, 160, 40)], [("🔨", 53, 120, 54)], [("🏠", 53, 130, 60)]),
    "w_build": scene([("🪵", 80, 150, 56), ("🔨", 150, 110, 50), ("🪑", 240, 140, 70)], bg="#fff6e6", ground="#e8d7a6"),
    "w_plant": scene([("🌱", 60, 150, 50), ("🌷", 130, 150, 54), ("🌳", 220, 140, 80), ("🪴", 285, 160, 40)], bg="#eefbea", ground="#cfe8b6"),
    "w_fishing": scene([("🧑", 80, 130, 70), ("🎣", 150, 100, 56), ("🐟", 240, 175, 40)], bg="#e6f4ff", ground="#8fc8e2"),
    "w_wisdom": scene([("🧠", 110, 120, 70), ("💡", 210, 100, 64)], bg="#fff8e0"),
    "w_eco": scene([("🌿", 60, 150, 50), ("🐛", 120, 160, 34), ("🐦", 190, 80, 44), ("🐟", 250, 170, 36), ("☀️", 280, 50, 36)], bg="#eefbea", ground="#8fc8e2"),
    "w_enjoy": scene([("🍲", 120, 140, 70), ("😋", 220, 120, 70)], bg="#fff6e6"),
    "w_endless": strip([("🌱", 53, 130, 50)], [("🌿", 53, 130, 60)], [("🌳", 53, 130, 70)]),
    "w_layer": scene([("🍰", 160, 150, 120)], bg="#fdecea"),

    # 背景知識、魚屋
    "wetland": scene([("🌾", 50, 150, 54), ("🐸", 120, 165, 36), ("🪷", 180, 165, 40), ("🦆", 250, 150, 50)], bg="#e6f4ea", ground="#8fc8e2"),
    "amis": scene([("🏞️", 90, 140, 90), ("🎣", 200, 130, 50), ("🐟", 260, 160, 40)], bg="#fff6e6"),
    "fishhouse": fishhouse(), "fh_top": fishhouse("top"), "fh_mid": fishhouse("mid"), "fh_bot": fishhouse("bot"),
    "layer_top": one_layer("top", "#dff0f7"), "layer_mid": one_layer("mid", "#dff0f7"), "layer_bot": one_layer("bot", "#dff0f7"),

    # 聽題選答的選項圖
    "desert": card("🏜️", "#fff4e0"), "mountain": card("🏔️", "#e6f2fb"), "net": card("🥅", "#e6f4ff"), "boat": card("🚣", "#e6f4ff"),
    "down": card("⬇️", "#e6f4ff"), "sky": card("☁️", "#e6f4ff"), "gone": card("❓", "#f3f3f3"), "bucket": card("🪣", "#f3f3f3"), "rod": card("🎣", "#e6f4ff"),
    "wisdom": card("💡", "#fff8e0"), "muscle": card("💪", "#fff0f0"), "money": card("💰", "#fff8e0"),

    # 句型看圖練習
    "zy_seed": strip([("🧒", 35, 120, 44), ("🚿", 75, 90, 30), ("🌱", 60, 165, 34)], [("🌻", 53, 130, 70)]),
    "zy_light": strip([("👆", 53, 120, 54)], [("💡", 53, 120, 60)]),
    "zy_study": strip([("🧒", 53, 120, 50), ("🎹", 53, 170, 34)], [("🏆", 53, 130, 60)]),
    "yw_cold": strip([("🥶", 53, 110, 54), ("❄️", 53, 170, 30)], [("🧥", 53, 130, 60)]),
    "yw_rain": strip([("🌧️", 53, 120, 60)], [("☂️", 53, 130, 60)]),
    "yw_hungry": strip([("😫", 53, 120, 56)], [("🍞", 53, 130, 60)]),
}
