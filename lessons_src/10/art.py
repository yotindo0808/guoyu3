# 第十課插圖：簡單的圖示卡（SVG 內放表情符號）；烏鴉自己畫，避免裝置沒有黑鳥表情符號。
def card(emoji, bg="#eef6fb"):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 120">'
            f'<rect width="100%" height="100%" rx="12" fill="{bg}"/>'
            f'<text x="80" y="82" font-size="68" text-anchor="middle">{emoji}</text></svg>')
def crow(x, y, s=1.0, beak_open=False, meat=False):
    """畫一隻黑色烏鴉（朝左），(x, y) 是身體中心"""
    b = (f'<path d="M{x-34*s} {y-14*s} l{-16*s} {-4*s} l{16*s} {8*s} z" fill="#f2b632"/>'
         + (f'<path d="M{x-34*s} {y-10*s} l{-14*s} {8*s} l{14*s} {-2*s} z" fill="#f2b632"/>' if beak_open else ""))
    m = f'<ellipse cx="{x-50*s}" cy="{y-8*s}" rx="{10*s}" ry="{7*s}" fill="#e07a7a" stroke="#b55" stroke-width="2"/>' if meat else ""
    return (f'<ellipse cx="{x}" cy="{y}" rx="{30*s}" ry="{20*s}" fill="#222"/>'
            f'<path d="M{x+22*s} {y-6*s} l{30*s} {-8*s} l{-6*s} {22*s} z" fill="#222"/>'
            f'<circle cx="{x-24*s}" cy="{y-14*s}" r="{14*s}" fill="#222"/>'
            f'<circle cx="{x-28*s}" cy="{y-18*s}" r="{3*s}" fill="#fff"/>' + b + m
            + f'<line x1="{x-6*s}" y1="{y+18*s}" x2="{x-8*s}" y2="{y+32*s}" stroke="#f2b632" stroke-width="{3*s}"/>'
            + f'<line x1="{x+6*s}" y1="{y+18*s}" x2="{x+8*s}" y2="{y+32*s}" stroke="#f2b632" stroke-width="{3*s}"/>')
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
BRANCH = '<path d="M150 70 Q230 60 320 40" stroke="#7a5230" stroke-width="10" fill="none"/>'

ART = {
    # 語詞情境圖
    "w_clear": scene([("☀️", 230, 80, 70), ("🏞️", 110, 170, 80)], bg="#cfeaff"),
    "w_fox": scene([("🦊", 160, 140, 110)], bg="#fff4e0", ground="#cde8b5"),
    "w_bros": scene([("🦊", 110, 150, 90), ("🦊", 220, 160, 64)], bg="#fff4e0", ground="#cde8b5"),
    "w_secret": scene([("🤫", 110, 130, 80), ("👂", 220, 120, 60)], bg="#f3ecff"),
    "w_grape": scene([("🍇", 160, 140, 110)], bg="#f3ecff"),
    "w_giveup": strip([("🦊", 53, 140, 54), ("🍇", 80, 70, 40)], [("🦊", 53, 150, 50), ("🏳️", 70, 80, 40)]),
    "w_mind": scene([("😟", 110, 130, 80), ("💭", 220, 90, 60)], bg="#fdf1e6"),
    "w_crow": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="#dff1fb"/>{BRANCH}{crow(200, 70, 1.4)}</svg>',
    "w_think": scene([("🤔", 120, 130, 90), ("❓", 230, 80, 50), ("💭", 250, 140, 40)], bg="#fdf6e3"),
    "w_idea": scene([("🦊", 120, 150, 80), ("💡", 210, 80, 70)], bg="#fff8e0"),
    "w_strong": scene([("💪", 160, 140, 100)], bg="#fff0f0"),
    "w_sure": scene([("✅", 160, 140, 100)], bg="#eaf8ee"),
    "w_late": strip([("⏰", 53, 120, 60)], [("🚌", 70, 120, 54), ("🏃", 30, 160, 40)]),
    "w_wanli": scene([("☀️", 160, 110, 90)], bg="#bfe4ff"),

    # 背景知識、兩兄弟的故事
    "fable": scene([("📖", 110, 140, 90), ("🦊", 220, 140, 60), ("🍇", 270, 90, 40)], bg="#fdf1e6"),
    "foxes": scene([("🌳", 70, 150, 110), ("🦊", 180, 165, 64), ("🦊", 260, 170, 50)], bg="#e6f4ff", ground="#cde8b5"),
    "fox_grape": scene([("🍇", 120, 60, 50), ("🍇", 200, 50, 44), ("🦊", 160, 170, 80)], bg="#f3ecff", ground="#cde8b5",
                       extra='<path d="M60 40 Q160 20 260 40" stroke="#6a8f3a" stroke-width="8" fill="none"/>'),
    "fox_crow": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="#dff1fb"/><rect y="160" width="320" height="40" fill="#cde8b5"/>{BRANCH}{crow(230, 56, 1.1, meat=True)}<text x="100" y="185" font-size="80" text-anchor="middle">🦊</text></svg>',
    "crow_sing": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="#dff1fb"/><rect y="160" width="320" height="40" fill="#cde8b5"/>{BRANCH}{crow(230, 56, 1.1, beak_open=True)}<text x="160" y="40" font-size="30">🎵</text><ellipse cx="150" cy="170" rx="14" ry="9" fill="#e07a7a"/><text x="80" y="185" font-size="70" text-anchor="middle">🦊</text></svg>',

    # 聽題選答的選項圖
    "tree_talk": card("🌳", "#e6f4ff"), "grape": card("🍇", "#f3ecff"), "meat": card("🍖", "#fff0e6"),
    "mud": card("🟫", "#f5ecdf"), "fly": card("🕊️", "#e6f4ff"), "sing": card("🎵", "#fff8e0"),
    "praise": card("👏", "#fff8e0"), "fight": card("🥊", "#fff0f0"), "sleep": card("😴", "#f3f3f3"),
    "giveup": card("🏳️", "#f3f3f3"), "eat": card("😋", "#fff8e0"), "story": card("📖", "#fdf1e6"),
    "home": card("🏠", "#f3f3f3"), "rain": card("🌧️", "#e6f4ff"),

    # 句型看圖練習
    "dlg_fox": scene([("🦊", 100, 150, 90), ("🙌", 100, 70, 40), ("😄", 200, 90, 40), ("💬", 250, 150, 50)], bg="#fff8e0"),
    "dlg_sad": scene([("🦊", 110, 160, 80), ("😞", 210, 90, 50), ("🍇", 260, 60, 40)], bg="#f3ecff"),
    "dlg_crow": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="#fdecea"/>{crow(160, 110, 1.6, beak_open=True)}<text x="240" y="60" font-size="40">💢</text></svg>',
    "yo_mom": scene([("👩", 110, 150, 90), ("😊", 220, 90, 46), ("✨", 250, 150, 40)], bg="#fdecf3"),
    "yo_cake": scene([("🍰", 140, 150, 90), ("😋", 240, 110, 50)], bg="#fff4e6"),
    "yo_dog": scene([("🐶", 130, 150, 90), ("💡", 230, 80, 44), ("💕", 250, 150, 40)], bg="#eef6fb"),
    "lb_bus": strip([("😴", 53, 120, 54), ("⏰", 75, 70, 30)], [("🚌", 75, 120, 54), ("🏃", 30, 160, 40)]),
    "lb_eat": strip([("🛏️", 53, 130, 60)], [("🍳", 40, 110, 40), ("🎒", 70, 160, 40)]),
    "lb_crow": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200"><rect width="100%" height="100%" rx="14" fill="#dff1fb"/><rect y="160" width="320" height="40" fill="#cde8b5"/>{crow(200, 80, 1.2, beak_open=True)}<text x="200" y="30" font-size="30">😱</text><ellipse cx="120" cy="168" rx="14" ry="9" fill="#e07a7a"/><text x="70" y="190" font-size="60" text-anchor="middle">🦊</text></svg>',
}
