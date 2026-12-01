"""10月版POPのスマホ部分の画像から画面だけを切り出し、QRをくっきりした画像に差し替える。
使い方: python3 make_phone.py スマホ画像.png assets/instagram_qr.png materials/phone_screen.png"""
import sys
from PIL import Image

src, qr_path, dst = sys.argv[1:4]
S = 3  # 印刷用に拡大する倍率
im = Image.open(src).convert("RGB")
w, h = im.size
g = im.convert("L")

# 画面（白い部分）の左右端を、真ん中の高さで探す
# 外側から内側へ：黒い枠を越えて白になったところが画面の端
row = [g.getpixel((x, h // 2)) for x in range(w)]
def edge(xs):
    seen_frame = False
    for x in xs:
        if row[x] < 60:
            seen_frame = True
        elif seen_frame and row[x] > 245:
            return x
left = edge(range(w)) + 3
right = edge(range(w - 1, 0, -1)) - 3
# 上はノッチの下、下は画面の白が終わる手前
col = [g.getpixel((w // 2, y)) for y in range(h)]
top = next(y for y in range(h // 4) if col[y] < 60 and all(c > 240 for c in col[y + 4:y + 12])) + 3
# 下は画面の白が終わるところ（スマホの下まで写っている画像にも対応）
seen = False
for y in range(h - 1, h // 2, -1):  # 下から：外の余白→黒い枠→画面の白
    if col[y] < 60:
        seen = True
    elif seen and col[y] > 245:
        bottom = y - 3
        break
else:
    bottom = h - 14
screen = im.crop((left, top, right, bottom))
screen = screen.resize((screen.width * S, screen.height * S), Image.LANCZOS)

# スクショ内のQRの位置（下半分の黒い部分）を探して差し替え
sg = screen.convert("L")
# QRは画面の下のほうで、黒い点が途切れずに続く一番下のかたまり（上の文字とは白い行で分かれる）
xs = range(int(screen.width * 0.15), int(screen.width * 0.85))
dark_rows = [y for y in range(int(screen.height * 0.6), int(screen.height * 0.99))
             if any(sg.getpixel((x, y)) < 80 for x in xs[::2])]
runs, cur = [], [dark_rows[0]]
for y in dark_rows[1:]:
    if y - cur[-1] <= S * 2:
        cur.append(y)
    else:
        runs.append(cur); cur = [y]
runs.append(cur)
rows = max(runs, key=len)
y0, y1 = rows[0], rows[-1]
cols = [x for x in xs if any(sg.getpixel((x, y)) < 80 for y in rows[::2])]
x0, x1 = cols[0], cols[-1]
qr = Image.open(qr_path).convert("L")
qbox = qr.point(lambda v: 255 if v < 128 else 0).getbbox()
qr = qr.crop(qbox).resize((x1 - x0 + 1, y1 - y0 + 1), Image.NEAREST).convert("RGB")
screen.paste(qr, (x0, y0))
screen.save(dst)
print("出力:", dst, screen.size, "QR:", (x0, y0, x1, y1))
