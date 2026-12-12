"""評価シート(v2) を items.json から生成する。
使い方: python3 build_sheet.py items.json 出力.xlsx
"""
import json
import sys

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

items = json.load(open(sys.argv[1], encoding="utf-8"))
out_path = sys.argv[2]

S1, S2, S3, S4, S5, CFG = "1.行動指針評価", "2.役割と実績", "3.振り返り", "4.次の半年", "5.評価者総評", "設定"
GRADES = [
    ("G1", "スタッフ（基礎）", "決められた業務を、手順どおりに正しく行う"),
    ("G2", "スタッフ（自立）", "一人で店舗業務を回し、自分で考えて相談・改善する"),
    ("G3", "リーダー", "他スタッフを指導し、改善と売上施策を立案する"),
    ("G4", "店長", "店舗の数値・人・顧客・設備の全体を管理する"),
    ("G5", "統括（エリアマネージャー）", "複数店舗・店長を指導し、経営資源を配分する"),
]

thin = Side(style="thin", color="999999")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
HEAD = PatternFill("solid", fgColor="1F4E78")
SUB = PatternFill("solid", fgColor="DDEBF7")
INPUT = PatternFill("solid", fgColor="FFF2CC")
GREY = PatternFill("solid", fgColor="D9D9D9")
WHITE = Font(bold=True, color="FFFFFF", name="Meiryo UI", size=10)
BOLD = Font(bold=True, name="Meiryo UI", size=10)
BASE = Font(name="Meiryo UI", size=10)
TITLE = Font(bold=True, name="Meiryo UI", size=14)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
NOWRAP = Alignment(horizontal="left", vertical="center")
TOP = Alignment(horizontal="left", vertical="top", wrap_text=True)

wb = Workbook()


def put(ws, ref, value=None, font=BASE, fill=None, align=LEFT, border=True, fmt=None):
    c = ws[ref]
    if value is not None:
        c.value = value
    c.font = font
    c.alignment = align
    if fill:
        c.fill = fill
    if border:
        c.border = BORDER
    if fmt:
        c.number_format = fmt
    return c


def box(ws, rng, value=None, font=BASE, fill=None, align=LEFT):
    """範囲を結合し、全セルに罫線を付ける。"""
    cells = ws[rng]
    for row in cells:
        for c in row:
            c.border = BORDER
            if fill:
                c.fill = fill
    ws.merge_cells(rng)
    first = cells[0][0]
    if value is not None:
        first.value = value
    first.font = font
    first.alignment = align
    return first


def dv(ws, formula, rng):
    v = DataValidation(type="list", formula1=formula, allow_blank=True)
    ws.add_data_validation(v)
    v.add(rng)


def page(ws, landscape=False):
    ws.page_setup.paperSize = 9
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.sheet_view.showGridLines = False


# ---------------------------------------------------------------- 設定
cfg = wb.active
cfg.title = CFG
put(cfg, "B2", "設定（点数・判定の基準）※ここを変えると全シートの計算が変わります", TITLE, border=False, align=NOWRAP)
put(cfg, "B4", "要素＼評価", WHITE, HEAD, CENTER)
for i, s in enumerate(["◎", "〇", "□", "△", "✕"]):
    put(cfg, f"{'CDEFG'[i]}4", s, WHITE, HEAD, CENTER)
POINTS = {"能力": [120, 100, 70, 30, 0], "熱意": [120, 100, 70, 30, 0], "考え方": [120, 100, 70, 0, -100]}
for r, (k, pts) in enumerate(POINTS.items(), start=5):
    put(cfg, f"B{r}", k, BOLD, SUB, CENTER)
    for i, p in enumerate(pts):
        put(cfg, f"{'CDEFG'[i]}{r}", p, fill=INPUT, align=CENTER)
put(cfg, "B8", "※〇（完璧にできている）＝100点が標準。考え方の✕はマイナス点。", border=False)

put(cfg, "B10", "ランク", WHITE, HEAD, CENTER)
put(cfg, "C10", "行動指針スコア下限", WHITE, HEAD, CENTER)
put(cfg, "D10", "ランク点", WHITE, HEAD, CENTER)
put(cfg, "E10", "最終点の下限", WHITE, HEAD, CENTER)
put(cfg, "F10", "意味", WHITE, HEAD, CENTER)
RANKS = [("S", 110, 5, 4.5, "Excellent！"), ("A", 85, 4, 3.5, "期待値を上回った"), ("B", 60, 3, 2.5, "期待値通りだった"),
         ("C", 30, 2, 1.5, "期待値を下回った"), ("D", -999, 1, 0, "役割を果たせなかった")]
for r, (k, lo, pt, flo, mean) in enumerate(RANKS, start=11):
    put(cfg, f"B{r}", k, BOLD, SUB, CENTER)
    put(cfg, f"C{r}", lo, fill=INPUT, align=CENTER)
    put(cfg, f"D{r}", pt, align=CENTER)
    put(cfg, f"E{r}", flo, fill=INPUT, align=CENTER)
    put(cfg, f"F{r}", mean)

put(cfg, "B18", "等級", WHITE, HEAD, CENTER)
put(cfg, "C18", "番号", WHITE, HEAD, CENTER)
put(cfg, "D18", "行動指針の重み", WHITE, HEAD, CENTER)
put(cfg, "E18", "役割・実績の重み", WHITE, HEAD, CENTER)
put(cfg, "F18", "呼称", WHITE, HEAD, CENTER)
put(cfg, "G18", "求められる役割", WHITE, HEAD, CENTER)
WEIGHTS = [0.8, 0.7, 0.6, 0.4, 0.3]
for r, ((g, name, role), w) in enumerate(zip(GRADES, WEIGHTS), start=19):
    put(cfg, f"B{r}", g, BOLD, SUB, CENTER)
    put(cfg, f"C{r}", r - 18, align=CENTER)
    put(cfg, f"D{r}", w, fill=INPUT, align=CENTER, fmt="0%")
    put(cfg, f"E{r}", f"=1-D{r}", align=CENTER, fmt="0%")
    put(cfg, f"F{r}", name)
    put(cfg, f"G{r}", role)
put(cfg, "B26", "選択中の等級番号", BOLD, SUB)
put(cfg, "C26", f"=IFERROR(MATCH('{S1}'!$D$3,$B$19:$B$23,0),0)", align=CENTER)
put(cfg, "D26", "←「1.行動指針評価」の等級から自動", border=False)
for col, w in zip("ABCDEFG", [2, 20, 20, 16, 18, 26, 52]):
    cfg.column_dimensions[col].width = w
page(cfg, True)

# ---------------------------------------------------------------- 1.行動指針評価
ws = wb.create_sheet(S1, 0)
for col, w in zip("ABCDEFGHIJK", [1.5, 6, 7, 7, 8, 62, 10, 8, 10, 8, 9]):
    ws.column_dimensions[col].width = w
put(ws, "B1", "１．行動指針評価", TITLE, border=False, align=NOWRAP)
labels = ["氏名", "等級", "トレーナー業務", "評価期間", "評価者"]
for i, lab in enumerate(labels):
    r = 2 + i
    box(ws, f"B{r}:C{r}", lab, BOLD, SUB, CENTER)
    box(ws, f"D{r}:E{r}", None, BASE, INPUT, CENTER)
    ws.row_dimensions[r].height = 22
dv(ws, '"G1,G2,G3,G4,G5"', "D3")
dv(ws, '"あり,なし"', "D4")
dv(ws, '"上期（4〜9月）,下期（10〜3月）"', "D5")
legend = ("【評価の基準】\n◎：下位者に教えることができる\n〇：完璧にできている\n□：ほぼできている\n"
          "△：たまにできている（一部だけできる）\n✕：できていない（常に上位者・周囲の助けが必要）\n－：該当する業務がない（採点対象外）")
box(ws, "F2:F6", legend, BASE, None, TOP)
box(ws, "G2:K6",
    f'=IF({CFG}!$C$26=0,"← まず等級を選んでください","対象：G1〜"&$D$3&" の項目を採点します。\n'
    'グレーの行は上位等級の項目です（記入すると昇格判断の参考になります）。")',
    BOLD, None, TOP)

HDR = ["項目", "等級", "分類", "要素", "職務遂行のための基準", "自己評価", "Pt", "上司評価", "Pt", "ギャップ"]
SYM = '"◎,〇,□,△,✕,－"'
GN = f"{CFG}!$C$26"


def section(start, title, rows, trainer):
    box(ws, f"B{start}:K{start}", title, BOLD, SUB, LEFT)
    h = start + 1
    for i, t in enumerate(HDR):
        put(ws, f"{'BCDEFGHIJK'[i]}{h}", t, WHITE, HEAD, CENTER)
    first = h + 1
    r = first
    extra = ',$D$4<>"あり"' if trainer else ""
    for it in rows:
        put(ws, f"B{r}", it["no"], align=CENTER)
        put(ws, f"C{r}", it["grade"], align=CENTER, fmt='"G"0')
        put(ws, f"D{r}", it["bunrui"], align=CENTER)
        put(ws, f"E{r}", it["youso"], align=CENTER)
        put(ws, f"F{r}", it["text"])
        for ev, pt in (("G", "H"), ("I", "J")):
            put(ws, f"{ev}{r}", None, fill=INPUT, align=CENTER)
            put(ws, f"{pt}{r}",
                f'=IF(OR({ev}{r}="",{ev}{r}="－",$C{r}>{GN}{extra}),"",'
                f"INDEX({CFG}!$C$5:$G$7,MATCH($E{r},{CFG}!$B$5:$B$7,0),MATCH({ev}{r},{CFG}!$C$4:$G$4,0)))",
                align=CENTER)
        put(ws, f"K{r}", f'=IF(OR(H{r}="",J{r}=""),"",H{r}-J{r})', align=CENTER)
        n = len(it["text"])
        ws.row_dimensions[r].height = 20 if n <= 34 else 30 if n <= 68 else 44
        r += 1
    last = r - 1
    dv(ws, SYM, f"G{first}:G{last}")
    dv(ws, SYM, f"I{first}:I{last}")
    cond = f"$C{first}>{GN}" + (f',$D$4<>"あり"' if trainer else "")
    ws.conditional_formatting.add(f"B{first}:K{last}", FormulaRule(formula=[f"OR({cond})"], fill=GREY))
    return first, last


common = [i for i in items if i["unit"] == "共通"]
trainer = [i for i in items if i["unit"] != "共通"]
c_first, c_last = section(8, "Ⅰ．職務遂行のための基準　共通能力ユニット", common, False)
t_first, t_last = section(c_last + 2, "Ⅱ．職務遂行のための基準　選択能力ユニット（トレーニングジム）※トレーナー業務「あり」の人のみ", trainer, True)
F, L = c_first, t_last


def rng(col):
    return f"${col}${F}:${col}${L}"


# 集計
r0 = t_last + 2
box(ws, f"B{r0}:K{r0}", "集計（自動計算）", BOLD, SUB, LEFT)
box(ws, f"B{r0+1}:F{r0+1}", "項目", WHITE, HEAD, CENTER)
box(ws, f"G{r0+1}:H{r0+1}", "自己評価", WHITE, HEAD, CENTER)
box(ws, f"I{r0+1}:J{r0+1}", "上司評価", WHITE, HEAD, CENTER)
put(ws, f"K{r0+1}", "ギャップ", WHITE, HEAD, CENTER)
ROW = {}
for i, k in enumerate(["能力", "熱意", "考え方"]):
    r = r0 + 2 + i
    ROW[k] = r
    box(ws, f"B{r}:F{r}", f"{k}の平均点（〇＝100）", BASE, None, LEFT)
    for a, b, p in (("G", "H", "H"), ("I", "J", "J")):
        box(ws, f"{a}{r}:{b}{r}", f'=IFERROR(ROUND(AVERAGEIFS({rng(p)},{rng("E")},"{k}"),1),"")', BOLD, None, CENTER)
    put(ws, f"K{r}", f'=IF(OR(G{r}="",I{r}=""),"",ROUND(G{r}-I{r},1))', align=CENTER)
rs = r0 + 5
rr = r0 + 6
ROW["score"], ROW["rank"] = rs, rr
box(ws, f"B{rs}:F{rs}", "行動指針スコア ＝ 考え方 × 熱意 × 能力（全部〇で100）", BOLD, None, LEFT)
box(ws, f"B{rr}:F{rr}", "行動指針ランク", BOLD, None, LEFT)
for a, b, p in (("G", "H", "H"), ("I", "J", "J")):
    n, e, k = (f"{a}{ROW[x]}" for x in ("能力", "熱意", "考え方"))
    box(ws, f"{a}{rs}:{b}{rs}",
        f'=IF(COUNT({rng(p)})=0,"",ROUND(IF({k}="",100,{k})*IF({e}="",100,{e})*IF({n}="",100,{n})/10000,1))',
        BOLD, INPUT if False else None, CENTER)
    box(ws, f"{a}{rr}:{b}{rr}",
        f'=IF({a}{rs}="","",IF({a}{rs}>={CFG}!$C$11,"S",IF({a}{rs}>={CFG}!$C$12,"A",IF({a}{rs}>={CFG}!$C$13,"B",IF({a}{rs}>={CFG}!$C$14,"C","D")))))',
        Font(bold=True, name="Meiryo UI", size=14), None, CENTER)
put(ws, f"K{rs}", f'=IF(OR(G{rs}="",I{rs}=""),"",ROUND(G{rs}-I{rs},1))', align=CENTER)
put(ws, f"K{rr}", None)

# 記号別の件数
r1 = rr + 2
box(ws, f"B{r1}:F{r1}", "評価の内訳（採点対象のみ・件数）", WHITE, HEAD, CENTER)
box(ws, f"G{r1}:H{r1}", "自己評価", WHITE, HEAD, CENTER)
box(ws, f"I{r1}:J{r1}", "上司評価", WHITE, HEAD, CENTER)
put(ws, f"K{r1}", "", WHITE, HEAD, CENTER)
r = r1 + 1
for bun in ("姿勢", "行動"):
    for s in ["◎", "〇", "□", "△", "✕"]:
        box(ws, f"B{r}:F{r}", f"『{bun}』における {s} の数", BASE, None, LEFT)
        for a, b, p in (("G", "H", "H"), ("I", "J", "J")):
            box(ws, f"{a}{r}:{b}{r}",
                f'=SUMPRODUCT(({rng("D")}="{bun}")*({rng(a)}="{s}")*ISNUMBER({rng(p)}))', BASE, None, CENTER)
        put(ws, f"K{r}", None)
        r += 1

# 昇格の参考
r2 = r + 1
box(ws, f"B{r2}:K{r2}", "昇格判断の参考（上司評価ベース・自動計算）", BOLD, SUB, LEFT)
cg = f"$C${c_first}:$C${c_last}"
ci = f"$I${c_first}:$I${c_last}"
box(ws, f"B{r2+1}:F{r2+1}", "現等級までの項目で △・✕ が付いた数（0 が昇格の条件）", BASE, None, LEFT)
box(ws, f"G{r2+1}:K{r2+1}",
    f'=IF({GN}=0,"",SUMPRODUCT(ISNUMBER({rng("J")})*(({rng("I")}="△")+({rng("I")}="✕"))))', BOLD, None, CENTER)
box(ws, f"B{r2+2}:F{r2+2}", "次の等級の項目のうち 〇 以上の割合（共通ユニット・50%以上が昇格の条件）", BASE, None, LEFT)
c = box(ws, f"G{r2+2}:K{r2+2}",
        f'=IF(OR({GN}=0,{GN}>=5),"",(COUNTIFS({cg},{GN}+1,{ci},"◎")+COUNTIFS({cg},{GN}+1,{ci},"〇"))/COUNTIFS({cg},{GN}+1))',
        BOLD, None, CENTER)
c.number_format = "0%"
ROW["ng"], ROW["next"] = r2 + 1, r2 + 2
ws.freeze_panes = f"A{c_first}"
ws.print_title_rows = f"{c_first-1}:{c_first-1}"
page(ws)

# ---------------------------------------------------------------- 2〜5 共通
def std(ws):
    for col, w in zip("ABCDEFGHIJK", [1.5, 14, 14, 14, 14, 14, 14, 11, 14, 14, 14]):
        ws.column_dimensions[col].width = w
    page(ws, True)


RANK5 = '"S,A,B,C,D"'


def rank_legend(ws, row):
    for i, (k, _, _, _, mean) in enumerate(RANKS):
        col = "BCDEF"[i]
        put(ws, f"{col}{row}", f"{k}：{mean}", BASE, SUB, CENTER)
    ws.row_dimensions[row].height = 32


# ---------------------------------------------------------------- 2.役割と実績
w2 = wb.create_sheet(S2)
std(w2)
put(w2, "B1", "２．求められる役割定義とギャップの確認＋実績記入", TITLE, border=False, align=NOWRAP)
box(w2, "B2:D2", "今回の評価期間での私の評価は（自己評価）", BOLD, SUB, CENTER)
put(w2, "E2", None, Font(bold=True, name="Meiryo UI", size=14), INPUT, CENTER)
dv(w2, RANK5, "E2")
rank_legend(w2, 3)
box(w2, "B4:F4", "自分自身が考える求められる役割とゴール（何を達成する為に取り組んできたか）", WHITE, HEAD, CENTER)
box(w2, "G4:K4", "評価者が考える求められる役割", WHITE, HEAD, CENTER)
box(w2, "B5:F7", None, BASE, INPUT, TOP)
box(w2, "G5:K7", None, BASE, INPUT, TOP)
for r in (5, 6, 7):
    w2.row_dimensions[r].height = 30
r = 9
for m in range(6):
    box(w2, f"B{r}:C{r+1}",
        f"=IF(LEFT('{S1}'!$D$5,2)=\"上期\",{4+m},{(9+m)%12+1})&\"月の取り組み\"", WHITE, HEAD, CENTER)
    box(w2, f"D{r}:E{r}", "達成の為の行動", WHITE, HEAD, CENTER)
    box(w2, f"F{r}:G{r}", "行動によってどんな実績や影響があったか", WHITE, HEAD, CENTER)
    put(w2, f"H{r}", "自己評価", WHITE, HEAD, CENTER)
    box(w2, f"I{r}:K{r}", "評価コメント（評価者）", WHITE, HEAD, CENTER)
    box(w2, f"D{r+1}:E{r+1}", "詳細", BASE, SUB, CENTER)
    box(w2, f"F{r+1}:G{r+1}", "詳細（できるだけ数字で）", BASE, SUB, CENTER)
    put(w2, f"H{r+1}", "S〜D", BASE, SUB, CENTER)
    box(w2, f"I{r+1}:K{r+1}", "", BASE, SUB, CENTER)
    box(w2, f"B{r+2}:C{r+4}", None, BASE, INPUT, TOP)
    for k in range(3):
        rr_ = r + 2 + k
        box(w2, f"D{rr_}:E{rr_}", None, BASE, INPUT, TOP)
        box(w2, f"F{rr_}:G{rr_}", None, BASE, INPUT, TOP)
        put(w2, f"H{rr_}", None, BOLD, INPUT, CENTER)
        w2.row_dimensions[rr_].height = 36
    dv(w2, RANK5, f"H{r+2}:H{r+4}")
    box(w2, f"I{r+2}:K{r+4}", None, BASE, INPUT, TOP)
    r += 6

# ---------------------------------------------------------------- 3.振り返り
w3 = wb.create_sheet(S3)
std(w3)
put(w3, "B1", "３．全体を振り返って自身の良かった点・反省点・次のチャレンジ", TITLE, border=False, align=NOWRAP)
box(w3, "B3:F3", "良かった点", WHITE, HEAD, CENTER)
box(w3, "G3:K3", "反省すべき点", WHITE, HEAD, CENTER)
box(w3, "B4:F12", None, BASE, INPUT, TOP)
box(w3, "G4:K12", None, BASE, INPUT, TOP)
box(w3, "B14:K14", "次のチャレンジ", WHITE, HEAD, CENTER)
box(w3, "B15:K20", None, BASE, INPUT, TOP)

# ---------------------------------------------------------------- 4.次の半年
w4 = wb.create_sheet(S4)
std(w4)
put(w4, "B1", "４．次の半年後のゴールについて", TITLE, border=False, align=NOWRAP)
box(w4, "B3:E3", "次の6ヶ月が経過した後に、自分が何を成し遂げられているか", WHITE, HEAD, CENTER)
box(w4, "F3:H3", "その為に自分に必要なチャレンジは何か", WHITE, HEAD, CENTER)
box(w4, "I3:K3", "困りごと・サポートが必要なところ", WHITE, HEAD, CENTER)
w4.row_dimensions[3].height = 34
box(w4, "B4:E14", None, BASE, INPUT, TOP)
box(w4, "F4:H14", None, BASE, INPUT, TOP)
box(w4, "I4:K14", None, BASE, INPUT, TOP)

# ---------------------------------------------------------------- 5.評価者総評
w5 = wb.create_sheet(S5)
std(w5)
put(w5, "B1", "５．評価者総評", TITLE, border=False, align=NOWRAP)
BIG = Font(bold=True, name="Meiryo UI", size=14)
rows5 = [
    ("① 行動指針ランク（上司評価・自動）", f"='{S1}'!I{ROW['rank']}", None),
    ("② 役割・実績ランク（評価者が選択）", None, INPUT),
    ("③ 最終点（①×重み＋②×重み・自動）",
     f'=IF(OR(E3="",E4="",{GN}=0),"",ROUND(INDEX({CFG}!$D$11:$D$15,MATCH(E3,{CFG}!$B$11:$B$15,0))*INDEX({CFG}!$D$19:$D$23,{GN})'
     f'+INDEX({CFG}!$D$11:$D$15,MATCH(E4,{CFG}!$B$11:$B$15,0))*INDEX({CFG}!$E$19:$E$23,{GN}),2))', None),
    ("④ 最終評価（自動）",
     f'=IF(E5="","",IF(E5>={CFG}!$E$11,"S",IF(E5>={CFG}!$E$12,"A",IF(E5>={CFG}!$E$13,"B",IF(E5>={CFG}!$E$14,"C","D")))))', None),
]
for i, (lab, f, fill) in enumerate(rows5):
    r = 3 + i
    box(w5, f"B{r}:D{r}", lab, BOLD, SUB, LEFT)
    put(w5, f"E{r}", f, BIG, fill, CENTER)
    w5.row_dimensions[r].height = 26
dv(w5, RANK5, "E4")
box(w5, "F3:K3", f"=\"本人の自己評価： 行動指針 \"&'{S1}'!G{ROW['rank']}&\" ／ 役割・実績 \"&'{S2}'!E2", BASE, None, LEFT)
box(w5, "F4:K4", "シート2の月ごとの実績と評価コメントをもとに、期待値に対してどうだったかで選ぶ", BASE, None, LEFT)
box(w5, "F5:K5", f'=IF({GN}=0,"","重み：行動指針 "&TEXT(INDEX({CFG}!$D$19:$D$23,{GN}),"0%")&" ／ 役割・実績 "&TEXT(INDEX({CFG}!$E$19:$E$23,{GN}),"0%"))', BASE, None, LEFT)
box(w5, "F6:K6",
    f"=\"昇格の参考： △✕の数 \"&'{S1}'!G{ROW['ng']}&\" ／ 次等級の〇以上 \"&IF('{S1}'!G{ROW['next']}=\"\",\"－\",TEXT('{S1}'!G{ROW['next']},\"0%\"))",
    BASE, None, LEFT)
rank_legend(w5, 8)
blocks = [(10, "評価総評"), (15, "被評価者に求めていること"), (20, "前回の評価MTGでの課題と、その達成状況"), (25, "次回評価MTGまでの課題（本人と合意した内容）")]
for r, t in blocks:
    box(w5, f"B{r}:K{r}", t, WHITE, HEAD, CENTER)
    box(w5, f"B{r+1}:K{r+3}", None, BASE, INPUT, TOP)
    for k in (1, 2, 3):
        w5.row_dimensions[r + k].height = 30
box(w5, "B30:C30", "評価MTG実施日", BOLD, SUB, CENTER)
box(w5, "D30:E30", None, BASE, INPUT, CENTER)
box(w5, "F30:G30", "本人確認", BOLD, SUB, CENTER)
box(w5, "H30:I30", None, BASE, INPUT, CENTER)
put(w5, "J30", "評価者", BOLD, SUB, CENTER)
put(w5, "K30", None, BASE, INPUT, CENTER)

wb.move_sheet(CFG, offset=len(wb.sheetnames))
wb.save(out_path)
print("saved", out_path, "items", F, L, ROW)
