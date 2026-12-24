"""三上句型練習學習單（網頁、可列印）。

用法：
  python3 tools/build_ws.py test   → t/ws/jx.html（測試）
  python3 tools/build_ws.py prod   → ws/jx.html（正式）

題目在 tools/ws_jx.py。注音用芫荽注音字型（IVS 指定破音），多音字規則沿用各課 zyrules.py。
"""
import html, os, re, sys, importlib.util, hashlib
from fontTools import subset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import zy
from ws_jx import WS
from ws_jx_pat import PAT

TEST = (sys.argv[1] if len(sys.argv) > 1 else "test") == "test"
FONTS = os.environ.get("GUOYU_FONTS", os.path.join(os.path.dirname(ROOT), "fonts_src"))
IANSUI = os.path.join(FONTS, "Iansui_400Regular.ttf")
BPMF = os.path.join(FONTS, "BpmfIansui_400Regular.ttf")
OUT = os.path.join(ROOT, "t", "ws") if TEST else os.path.join(ROOT, "ws")


def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


# 多音字規則：把各課規則合在一起（後面的課覆蓋前面的）
RULES = []
for lid in ["8", "9", "m3", "10", "11", "12"]:
    p = os.path.join(ROOT, "lessons_src", lid, "zyrules.py")
    if os.path.exists(p): RULES += load(p, "R" + lid).RULES
RULES += [("嚼", {0: "ㄐㄧㄠˊ"}), ("著涼", {0: "ㄓㄠˊ"}), ("得更", {0: "˙ㄉㄜ"}), ("得太", {0: "˙ㄉㄜ"}), ("長得", {0: "ㄓㄤˇ", 1: "˙ㄉㄜ"}),
          ("什麼", {1: "˙ㄇㄜ"}), ("答答", {0: "ㄉㄚ", 1: "ㄉㄚ"}), ("咳嗽", {0: "ㄎㄜˊ"}), ("籃子", {1: "˙ㄗ"}), ("自己種", {2: "ㄓㄨㄥˋ"})]

CHARS = set()
def Z(s):
    """標注音（回傳 HTML 安全字串）"""
    a = zy.apply(s, RULES); CHARS.update(a)
    # 標點、括號、底線用不帶注音的字型，才不會被撐成注音字的寬度
    return re.sub(r"([（）〔〕＿：、，。！？「」…—＋　]+)", r'<span class="pn">\1</span>', html.escape(a))
def P(s):
    """不標注音的文字（按鈕、說明）"""
    CHARS.update(s); return html.escape(s)


def blankify(t, cls="bl"):
    """{答案} → 括號空格，答案藏在裡面（老師版顯示）"""
    out, last = "", 0
    for m in re.finditer(r"\{([^}]*)\}", t):
        out += Z(t[last:m.start()]); ans = m.group(1)
        out += f'<span class="{cls}" style="min-width:{max(4.5, len(ans) * 2.1):.1f}em"><span class="ans">{Z(ans)}</span></span>'; last = m.end()
    return out + Z(t[last:])


def pic_svg(items):
    body = "".join(f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="middle">{e}</text>' for e, x, y, z in items)
    return f'<svg class="pic" viewBox="0 0 320 200" xmlns="http://www.w3.org/2000/svg"><rect width="320" height="200" rx="16" fill="#fff8ef" stroke="#e8c9a3" stroke-width="3"/>{body}</svg>'


def frame_html(t):
    """照樣寫的格式：「＿＿＿」換成夠寬夠高的書寫格（一個＿約兩個字寬）"""
    out, last = "", 0
    for m in re.finditer(r"＿+", t):
        out += Z(t[last:m.start()]); out += f'<span class="fb" style="width:{max(3, len(m.group(0)) * 1.9):.1f}em"></span>'; last = m.end()
    out += Z(t[last:])
    return re.sub(r"〔(　+)〕", lambda m: f'〔<span class="fb" style="width:{max(3.5, len(m.group(1)) * 1.3):.1f}em"></span>〕', out)


def lines(n): return "".join('<div class="wl"></div>' for _ in range(n))


TAGRE = re.compile(r"\[([^|\]]*)\|([^\]]*)\]")


def tagged(t, mode, cm=None):
    """[文字|角色] → 框＋角色標籤。mode: show（框內有字）、blank（留白，老師版顯示答案）"""
    out, last, i = "", 0, 0
    for m in TAGRE.finditer(t):
        out += Z(t[last:m.start()]); tx, tg = m.group(1), m.group(2)
        if mode == "show":
            inner = Z(tx); w = ""
        else:
            inner = f'<span class="ans">{Z(tx)}</span>' if tx else ""
            w = f' style="min-width:{max(4.2, len(tx) * 1.9 if tx else 5.5):.1f}em"'
        box = f'<span class="tg c{(cm or {}).get(tg, i) % 4} {mode}"{w}><span class="lab">{P(tg)}</span>{inner}</span>'
        pm = re.match(r"[，。！？」：「]+", t[m.end():]); pu = pm.group(0) if pm else ""
        out += f'<span class="nw">{box}{Z(pu)}</span>' if pu else box
        last = m.end() + len(pu); i += 1
    return out + Z(t[last:])


def pattern_face(k, X, part):
    cm = {}
    for t in [X["ex"], X["l3"]] + [x[1] for x in X["l1"]] + X["l2"]["items"]:
        for m in TAGRE.finditer(t): cm.setdefault(m.group(2), len(cm))
    h = [f'<div class="ptop{"" if part == 1 else " sm"}"><span class="pnum">{P(f"句型{k}")}</span><span class="pbig">{Z(X["pat"])}</span><span class="kind">{P(X["kind"])}</span></div>']
    h.append(f'<div class="intro"><div class="say">🐝 {Z("這個句型是：" + X["say"])}</div>'
             f'<div class="ex2"><span class="exk">{Z("例句")}</span>{Z(X["ex2"])}</div>'
             f'<div class="tsent"><span class="exk">{Z("圖解")}</span>{tagged(X["ex"], "show", cm)}</div></div>')
    if part == 2: h = h[:1]
    if part == 1:
      h.append(f'<h3>{Z("練習一　照著提示，把語詞寫進框框裡。")}</h3><ol class="q tl">')
      for e, t in X["l1"]:
        w = TAGRE.search(t).group(1)
        h.append(f'<li><span class="hc"><span class="he">{e}</span>{Z(w)}</span><div class="tsent">{tagged(t, "blank", cm)}</div></li>')
      h.append("</ol>"); return "".join(h)
    h.append(f'<h3>{Z("練習二　圈出適合的詞卡，寫進框框裡。")}</h3>')
    h.append('<div class="wc">' + "".join(f'<span class="cdn"><i>{j + 1}</i>{Z(c)}</span>' for j, c in enumerate(X["l2"]["cards"])) + '</div><ol class="q tl">')
    h += [f'<li><div class="tsent">{tagged(t, "blank", cm)}</div></li>' for t in X["l2"]["items"]]
    h.append(f'</ol><h3>{Z("練習三　自己想一想，照句型造句。")}</h3>')
    h.append(f'<ol class="q tl l3"><li><div class="tsent l3">{tagged(X["l3"], "blank", cm)}</div><div class="ansl3"><span class="ans">{Z("參考：" + X["ans"])}</span></div></li>'
             + (f'<li><div class="tsent l3">{tagged(X["l3"], "blank", cm)}</div></li>' if len(TAGRE.findall(X["l3"])) < 4 else "") + '</ol>')
    h.append(f'<div class="chal">{Z("挑戰：遮住上面，你能自己想出一句嗎？")}</div><div class="wl"></div><div class="wl"></div>')
    h.append('<div class="self">' + "".join(f'<span>□{P(x)}</span>' for x in ["能完成抄寫", "能自行圈選", "能依提示造句", "能背誦例句", "能自創新句"]) + "</div>")
    return "".join(h)


def sheet(L):
    T = Z("三上國語句型練習") + "　<b>" + Z(L["no"] + "〈" + L["title"] + "〉") + "</b>"
    h, n = [], [0]
    def newpage():
        n[0] += 1; k = n[0]
        if k > 1: h.append("</section>")
        sid = f'ws{L["id"]}' if k == 1 else f'ws{L["id"]}-{k}'
        h.append(f'<section class="sheet" id="{sid}">')
        if k == 1:
            h.append(f'<header><div class="ttl">{T}</div><div class="who">{P("（　）年（　）班　座號（　　）　姓名：")}<span class="nm"></span></div></header>')
            h.append(f'<div class="pats">{Z("本課句型：")}' + "".join(f'<span class="pat">{Z(p)}</span>' for p in L["pats"]) + "</div>")
        else:
            h.append(f'<header class="h2"><div class="ttl">{T}　{P(f"（{k}）")}</div></header>')
    # 句型：一個句型一面
    for i, X in enumerate(PAT.get(L["id"], [])):
        newpage(); h.append(pattern_face(i + 1, X, 1)); newpage(); h.append(pattern_face(i + 1, X, 2))
    # 綜合練習
    def copy_item(c):
        ex = f'<div class="ex"><span class="exk">{Z("例")}</span>{Z(c["ex"])}</div>'
        key = f'<div class="ansl"><span class="ans">{Z("參考：" + c["ans"])}</span></div>'
        if c.get("prac"):
            rows = "".join(f'<div class="pr2"><span class="pe">{x["e"]}</span><div class="prb"><div class="pq">{Z(x["q"])}'
                           f'<span class="pbank">' + "".join(f'<span class="hw">{Z(w)}</span>' for w in x["bank"]) + "</span></div>"
                           f'<div class="frame">{frame_html(x["frame"])}</div></div></div>' for x in c["prac"])
            return ex + f'<div class="tip">💡 {Z(c["tip"])}</div><div class="frames">{key}{rows}</div>'
        fr = "".join(f'<div class="frame">{frame_html(c["frame"])}</div>' for _ in range(c["n"]))
        hint = (f'<div class="hint">{Z("第一句可以用：")}' + "".join(f'<span class="hw">{Z(w)}</span>' for w in c["hint"]) + "</div>") if c.get("hint") else ""
        return ex + hint + f'<div class="frames n{c["n"]}">{key}{fr}</div>'
    ph = [c for c in L["copy"] if c["kind"] == "短語"]; se = [c for c in L["copy"] if c["kind"] == "句子"]
    newpage()
    h.append(f'<div class="zh">{Z("綜合練習")}</div>')
    F = L["fill"]
    h.append(f'<h2>{Z("一、選詞填空：選出適合的詞語，填在（　）裡。")}</h2>')
    h.append('<div class="bank">' + "".join(f'<span class="bw">{Z(w)}</span>' for w in F["bank"]) + "</div><ol class='q fill'>")
    h += [f"<li>{blankify(t)}</li>" for t in F["items"]]
    h.append("</ol>")
    h.append(f'<h2>{Z("二、照樣寫短語。")}</h2><div class="q copy">' + "".join(copy_item(c) for c in ph) + "</div>")
    newpage()
    h.append(f'<h2>{Z("三、句子重組：把語詞排成通順的句子，寫在線上。")}</h2><ol class="q ord">')
    for o in L["ord"]:
        h.append('<li><div class="cards">' + "".join(f'<span class="cd">{Z(c)}</span>' for c in o["cards"]) + "</div>"
                 f'<div class="wl"><span class="ans">{Z(o["ans"])}</span></div><div class="wl"></div></li>')
    h.append("</ol>")
    h.append(f'<h2>{Z("四、照樣造句。")}</h2><div class="q copy">' + "".join(copy_item(c) for c in se) + "</div>")
    newpage()
    h.append(f'<h2>{Z("五、看圖造句：用指定的句型和提示詞，寫一個句子。")}</h2><ol class="q pics">')
    for p in L["pic"]:
        h.append(f'<li>{pic_svg(p["pic"])}<div class="pr"><div class="pp">{Z("句型：")}<b>{Z(p["pat"])}</b></div>'
                 f'<div class="hint">{Z("提示：")}' + "".join(f'<span class="hw">{Z(w)}</span>' for w in p["hint"]) + "</div>"
                 f'<div class="wl"><span class="ans">{Z(p["ans"])}</span></div><div class="wl"></div><div class="wl"></div><div class="wl"></div></div></li>')
    h.append("</ol></section>")
    if n[0] % 2:   # 雙面列印：補一面空白，下一課從新的一張開始
        h.append(f'<section class="sheet blank" id="ws{L["id"]}-{n[0] + 1}"></section>')
    return "\n".join(h)


CSS = """
@font-face { font-family: "Z"; src: url("z.woff2?v=__ZV__") format("woff2"); }
@font-face { font-family: "N"; src: url("n.woff2?v=__NV__") format("woff2"); }
:root { --c: #d9822b; --ink: #2b2b2b; }
* { box-sizing: border-box; }
body { margin: 0; background: #efe9df; color: var(--ink); font-family: "Z", "N", sans-serif; }
body.nozy, body.nozy * { font-family: "N", sans-serif !important; }
.bar { position: sticky; top: 0; z-index: 5; display: flex; flex-wrap: wrap; gap: .4em; align-items: center; padding: .5em .8em; background: #1f5e58; color: #fff; font-family: "N", sans-serif; }
.bar b { margin-right: .5em; font-size: 1.1em; }
.bar button { font: inherit; font-family: "N", sans-serif; padding: .3em .8em; border-radius: 999px; border: 2px solid #fff6; background: #ffffff18; color: #fff; cursor: pointer; }
.bar button.on { background: #fff; color: #1f5e58; border-color: #fff; }
.bar .sp { flex: 1; }
.sheets { padding: 1em 0 3em; }
.sheet { width: 210mm; height: 297mm; overflow: hidden; margin: 0 auto 1.2em; background: #fff; padding: 12mm 14mm 10mm; box-shadow: 0 2px 10px #0002; font-size: 17pt; line-height: 1.6; }
.pn { font-family: "N", sans-serif; }
header { display: flex; flex-direction: column; gap: 1mm; border-bottom: 3px solid var(--c); padding-bottom: 2mm; }
.ttl { font-size: 15pt; } .ttl b { font-size: 17pt; }
.who { font-size: 12pt; font-family: "N", sans-serif; text-align: right; } .who .nm { display: inline-block; width: 26mm; border-bottom: 1px solid #555; }
.pats { margin: 2mm 0 1mm; font-size: 11.5pt; white-space: nowrap; }
.pat { display: inline-block; margin: 0 .2em; padding: 0 .35em; border: 1.5px solid var(--c); border-radius: 8px; color: #8a4a0c; }
h2 { font-size: 14.5pt; margin: 5mm 0 2mm; padding-left: .4em; border-left: 6px solid var(--c); font-weight: 700; }
ol.q { margin: 0; padding-left: 1.6em; }
div.q { padding-left: .6em; }
ol.q > li { margin: 2mm 0 4mm; }
.bank { display: flex; flex-wrap: wrap; gap: .5em; margin: 0 0 1mm 1.2em; padding: 1mm 3mm; border: 2px dashed #b9a58a; border-radius: 10px; width: max-content; }
.bank .bw { padding: 0 .3em; }
.bl { display: inline-block; height: 2.1em; line-height: 2.1em; vertical-align: middle; margin: .15em .2em; border: 1.8px solid #555; border-radius: 8px; text-align: center; }
.cards { display: flex; flex-wrap: wrap; gap: .6em; margin-bottom: 1mm; }
.cd { border: 1.5px solid #8aa9a5; background: #f1f7f6; border-radius: 8px; padding: 0 .4em; }
.wl { position: relative; height: 15mm; border-bottom: 1.6px solid #888; }
.ex { font-size: 14pt; } .exk { display: inline-block; background: var(--c); color: #fff; border-radius: 6px; padding: 0 .35em; margin-right: .4em; font-size: .85em; }
.frames { display: flex; flex-direction: column; gap: 4mm; margin-top: 3mm; }
.fb { display: inline-block; height: 2.3em; vertical-align: middle; border-bottom: 1.8px solid #555; margin: 0 .15em; }
.frame { line-height: 2.6; }
.tip { margin: 1.5mm 0 1mm .2em; padding: 1.5mm 3mm; background: #fff7e6; border-radius: 8px; font-size: 13pt; line-height: 1.5; }
.pr2 { display: flex; gap: 3mm; align-items: center; margin: 1mm 0; }
.pe { font-size: 30pt; line-height: 1; width: 1.3em; text-align: center; }
.prb { flex: 1; } .pq { font-size: 13pt; } .pbank { margin-left: .5em; } .pbank .hw { font-size: 12.5pt; }
.frame { white-space: normal; }
.ansl { min-height: 0; }
ol.pics > li { display: flex; gap: 5mm; align-items: flex-start; margin-bottom: 12mm; }
.pic { width: 70mm; flex: none; }
.pr { flex: 1; }
.pp b { color: #8a4a0c; }
.hint .hw, .pbank .hw { display: inline-block; margin: 0 .25em; padding: 0 .4em; border-radius: 8px; background: #fff3d6; border: 1px solid #e8c98a; }
.ans { visibility: hidden; color: #d12f2f; font-weight: 700; }
body.key .ans { visibility: visible; }
.wl .ans { position: absolute; left: .3em; right: .3em; bottom: .15em; }
.pr .wl .ans { font-size: .78em; }
.bl .ans { display: inline-block; }
.frames { position: relative; } .ansl { position: absolute; right: 0; top: -1.7em; font-size: .8em; }
@media print {
  @page { size: A4; margin: 0; }
  body { background: #fff; } .bar { display: none; } .sheets { padding: 0; }
  .sheet { margin: 0; box-shadow: none; page-break-after: always; break-after: page; }
  .sheet.off { display: none; }
}
.sheet.off { display: none; }
.ptop { display: flex; align-items: center; gap: 3mm; margin: 3mm 0 2mm; }
.pnum { font-family: "N", sans-serif; background: #1f5e58; color: #fff; border-radius: 8px; padding: 0 .5em; font-size: 13pt; }
.pbig { font-size: 21pt; font-weight: 700; color: #8a4a0c; }
.kind { font-family: "N", sans-serif; font-size: 11pt; border: 1.5px solid #1f5e58; color: #1f5e58; border-radius: 999px; padding: 0 .6em; }
.intro { border: 2.5px dashed #e3b75b; background: #fffbf0; border-radius: 14px; padding: 2mm 4mm 2mm; }
.say { font-size: 14pt; line-height: 1.5; } .ex2 { font-size: 15pt; margin: 1mm 0; }
.tsent { line-height: 1; padding: 6mm 0 1mm; font-size: 17pt; }
.tsent > .pn, .tsent { white-space: normal; }
.tg { position: relative; display: inline-block; min-height: 2.25em; line-height: 2.25em; padding: 0 .3em; margin: 4.5mm .12em 1mm; border: 2.2px solid; border-radius: 9px; text-align: center; vertical-align: middle; }
.tg .lab { position: absolute; left: -2px; top: -1.55em; white-space: nowrap; font-family: "N", sans-serif; font-size: 9.5pt; line-height: 1.35; padding: 0 .4em; border-radius: 6px; color: #fff; }
.tg.show { padding: 0 .35em; }
.c0 { border-color: #e07a1f; } .c0 .lab { background: #e07a1f; } .c0.show { background: #fff1e2; }
.c1 { border-color: #2f9a5b; } .c1 .lab { background: #2f9a5b; } .c1.show { background: #e8f7ee; }
.c2 { border-color: #8a4fc0; } .c2 .lab { background: #8a4fc0; } .c2.show { background: #f3ebfb; }
.c3 { border-color: #2d78c4; } .c3 .lab { background: #2d78c4; } .c3.show { background: #e8f1fb; }
.tg .ans { font-size: .9em; } .nw { white-space: nowrap; }
h3 { font-size: 13.5pt; margin: 3.5mm 0 0; font-weight: 700; color: #1f5e58; }
ol.tl { margin: 0; padding-left: 1.5em; } ol.tl > li { margin: 0; }
ol.tl > li::marker { font-family: "N", sans-serif; }
.hc { display: inline-flex; align-items: center; gap: .2em; font-size: 14pt; padding: 0 .5em; border-radius: 999px; background: #fff3d6; border: 1px solid #e8c98a; margin-top: 2mm; }
.he { font-size: 20pt; line-height: 1.2; }
.wc { display: flex; flex-wrap: wrap; gap: 2.5mm; margin: 2mm 0 0 1.2em; }
.cdn { border: 2px solid #8aa9a5; background: #f1f7f6; border-radius: 9px; padding: 0 .45em; font-size: 15pt; }
.cdn i { font-style: normal; font-family: "N", sans-serif; display: inline-block; background: #1f5e58; color: #fff; border-radius: 50%; width: 1.35em; height: 1.35em; line-height: 1.35em; text-align: center; font-size: 10pt; margin-right: .3em; vertical-align: middle; }
.tsent.l3 { padding-left: 0; } .l3 .tg.blank { min-width: 6.5em !important; min-height: 2.6em; } ol.tl.l3 > li { margin-bottom: 6mm; }
.ansl3 { margin-left: 1em; font-size: 13pt; min-height: 0; }
.chal { margin: 2mm 0 0; font-size: 13pt; color: #555; }
.self { position: absolute; left: 14mm; right: 14mm; bottom: 8mm; display: flex; flex-wrap: wrap; gap: 1mm 4mm; font-family: "N", sans-serif; font-size: 11pt; color: #444; border-top: 1.5px dashed #bbb; padding-top: 1.5mm; }
.sheet { position: relative; }
.zh { display: inline-block; margin-top: 3mm; font-family: "N", sans-serif; background: #1f5e58; color: #fff; border-radius: 8px; padding: 0 .6em; font-size: 13pt; }
.pats { white-space: normal; line-height: 1.9; }
header.h2 .ttl { font-size: 13pt; white-space: nowrap; } header.h2 .ttl b { font-size: 14pt; }
.ptop.sm .pbig { font-size: 17pt; }
.intro { margin-bottom: 2mm; } .tl .tsent { padding-top: 4mm; } ol.tl > li { margin-bottom: 9mm; }
.chal + .wl { height: 18mm; } .wl + .wl { }
.sheet.blank { display: none; }
@media print { body.all .sheet.blank { display: block; } }
"""

JS = """
const B = document.body, S = [...document.querySelectorAll('.sheet')];
const pick = id => { document.querySelectorAll('.lb').forEach(b => b.classList.toggle('on', b.dataset.id === id));
  S.forEach(s => s.classList.toggle('off', id !== 'all' && s.id !== 'ws' + id && !s.id.startsWith('ws' + id + '-'))); B.classList.toggle('all', id === 'all'); history.replaceState(null, '', '#' + id); };
document.querySelectorAll('.lb').forEach(b => b.onclick = () => pick(b.dataset.id));
const tg = (id, cls) => { const b = document.getElementById(id); b.onclick = () => { B.classList.toggle(cls); b.classList.toggle('on'); }; };
tg('bzy', 'nozy'); tg('bkey', 'key');
document.getElementById('bpr').onclick = () => print();
pick((location.hash || '#all').slice(1));
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    body = "\n".join(sheet(L) for L in WS)
    bar = (f'<div class="bar"><b>{P("三上句型練習學習單")}</b>'
           f'<button class="lb" data-id="all">{P("全部")}</button>'
           + "".join(f'<button class="lb" data-id="{L["id"]}">{P(L["no"])}</button>' for L in WS)
           + f'<span class="sp"></span><button id="bzy">{P("不要注音")}</button><button id="bkey">{P("老師版（顯示答案）")}</button><button id="bpr">{P("🖨 列印")}</button></div>')
    CHARS.update("（）〔〕＿：、，。！？「」…—")
    zc = "".join(sorted(CHARS))
    z = os.path.join(OUT, "z.woff2"); n = os.path.join(OUT, "n.woff2")
    for src, out, ivs in [(BPMF, z, True), (IANSUI, n, False)]:
        opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["*"]; opts.name_IDs = ["*"]; opts.notdef_outline = True
        f = subset.load_font(src, opts); sb = subset.Subsetter(opts)
        us = {ord(c) for c in zc if ord(c) < 0xE0100} | set(range(0x20, 0x7F))
        if ivs: us |= set(range(0xE0100, 0xE01F0))
        sb.populate(unicodes=us); sb.subset(f); subset.save_font(f, out, opts)
    v = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()[:8]
    css = CSS.replace("__ZV__", v(z)).replace("__NV__", v(n))
    page = f"""<!DOCTYPE html>
<html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{'【測試版】' if TEST else ''}三上句型練習學習單｜快樂學國語</title><meta name="robots" content="noindex">
<style>{css}</style></head><body>
{bar}
<main class="sheets">
{body}
</main>
<script>{JS}</script></body></html>"""
    open(os.path.join(OUT, "jx.html"), "w", encoding="utf-8").write(page)
    print("句型學習單：", os.path.join(OUT, "jx.html"), f"{os.path.getsize(z)//1024}KB / {os.path.getsize(n)//1024}KB", len(zc), "字")


main()
