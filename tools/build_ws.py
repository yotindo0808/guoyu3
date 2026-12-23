"""三上句型練習學習單（網頁、可列印）。

用法：
  python3 tools/build_ws.py test   → t/ws/jx.html（測試）
  python3 tools/build_ws.py prod   → ws/jx.html（正式，老師確認後才做）

題目在 tools/ws_jx.py。注音用芫荽注音字型（IVS 指定破音），多音字規則沿用各課 zyrules.py。
"""
import html, os, re, sys, importlib.util, hashlib
from fontTools import subset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import zy
from ws_jx import WS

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


def sheet(L):
    h = [f'<section class="sheet" id="ws{L["id"]}">']
    h.append(f'<header><div class="ttl">{Z("三上國語句型練習")}　<b>{Z(L["no"] + "〈" + L["title"] + "〉")}</b></div>'
             f'<div class="who">{P("（　）年（　）班　座號（　　）　姓名：")}<span class="nm"></span></div></header>')
    h.append(f'<div class="pats">{Z("本課句型：")}' + "".join(f'<span class="pat">{Z(p)}</span>' for p in L["pats"]) + "</div>")
    def newpage(n):
        h.append("</section>")
        h.append(f'<section class="sheet p{n}" id="ws{L["id"]}-{n}"><header class="h2"><div class="ttl">{Z("三上國語句型練習")}　<b>{Z(L["no"] + "〈" + L["title"] + "〉")}</b>　{P(f"（{n}）")}</div></header>')
    # 一、選詞填空
    F = L["fill"]
    h.append(f'<h2>{Z("一、選詞填空：選出適合的詞語，填在（　）裡。")}</h2>')
    h.append('<div class="bank">' + "".join(f'<span class="bw">{Z(w)}</span>' for w in F["bank"]) + "</div><ol class='q fill'>")
    h += [f"<li>{blankify(t)}</li>" for t in F["items"]]
    h.append("</ol>")
    # 二、照樣寫短語
    def copy_item(c, num=False):
        ex = f'<div class="ex"><span class="exk">{Z("例")}</span>{Z(c["ex"])}</div>'
        key = f'<div class="ansl"><span class="ans">{Z("參考：" + c["ans"])}</span></div>'
        if c.get("prac"):   # 短語：先說策略，再看圖、從詞庫選字寫
            rows = "".join(f'<div class="pr2"><span class="pe">{x["e"]}</span><div class="prb"><div class="pq">{Z(x["q"])}'
                           f'<span class="pbank">' + "".join(f'<span class="hw">{Z(w)}</span>' for w in x["bank"]) + "</span></div>"
                           f'<div class="frame">{frame_html(x["frame"])}</div></div></div>' for x in c["prac"])
            return ex + f'<div class="tip">💡 {Z(c["tip"])}</div><div class="frames">{key}{rows}</div>'
        fr = "".join(f'<div class="frame">{frame_html(c["frame"])}</div>' for _ in range(c["n"]))
        hint = (f'<div class="hint">{Z("第一句可以用：")}' + "".join(f'<span class="hw">{Z(w)}</span>' for w in c["hint"]) + "</div>") if c.get("hint") else ""
        return ex + hint + f'<div class="frames n{c["n"]}">{key}{fr}</div>'
    ph = [c for c in L["copy"] if c["kind"] == "短語"]; se = [c for c in L["copy"] if c["kind"] == "句子"]
    h.append(f'<h2>{Z("二、照樣寫短語。")}</h2><div class="q copy">' + "".join(copy_item(c) for c in ph) + "</div>")
    newpage(2)
    # 三、句子重組
    h.append(f'<h2>{Z("三、句子重組：把語詞排成通順的句子，寫在線上。")}</h2><ol class="q ord">')
    for o in L["ord"]:
        h.append('<li><div class="cards">' + "".join(f'<span class="cd">{Z(c)}</span>' for c in o["cards"]) + "</div>"
                 f'<div class="wl"><span class="ans">{Z(o["ans"])}</span></div><div class="wl"></div></li>')
    h.append("</ol>")
    # 四、照樣寫句子
    h.append(f'<h2>{Z("四、照樣寫句子。")}</h2><div class="q copy">' + "".join(copy_item(c) for c in se) + "</div>")
    newpage(3)
    # 四、看圖造句
    h.append(f'<h2>{Z("五、看圖造句：用指定的句型和提示詞，寫一個句子。")}</h2><ol class="q pics">')
    for p in L["pic"]:
        h.append(f'<li>{pic_svg(p["pic"])}<div class="pr"><div class="pp">{Z("句型：")}<b>{Z(p["pat"])}</b></div>'
                 f'<div class="hint">{Z("提示：")}' + "".join(f'<span class="hw">{Z(w)}</span>' for w in p["hint"]) + "</div>"
                 f'<div class="wl"><span class="ans">{Z(p["ans"])}</span></div><div class="wl"></div><div class="wl"></div><div class="wl"></div></div></li>')
    h.append("</ol></section>")
    h.append(f'<section class="sheet blank" id="ws{L["id"]}-4"></section>')   # 雙面列印：第四面留白，下一課從新的一張開始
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
