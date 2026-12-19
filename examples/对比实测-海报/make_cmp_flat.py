import sys
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]
F = "C:/Windows/Fonts/msyh.ttc"; FB = "C:/Windows/Fonts/msyhbd.ttc"
f = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
CREAM, NAVY, BLUE, GRAY, RED = (250, 247, 240), (14, 22, 48), (0, 87, 255), (120, 120, 120), (200, 60, 60)
W_IMG, H_IMG = 430, 573
GAP, PAD = 18, 40
W = PAD * 2 + 4 * W_IMG + 3 * GAP + 40
H = 1060
c = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(c)
d.text((PAD, 30), "同一句需求，做一张花店开业海报", font=f(46, True), fill=NAVY)
d.text((PAD, 96), "Nano Banana 出图，每组 2 张全放，不挑图不修图。左边原话直接给 AI，右边先让反问器问一轮（第一题选「E 其他：像 Claude 那种平面二维」）再出图。", font=f(24), fill=GRAY)
groups = [("原话直接给 AI", ["原话-1.png", "原话-2.png"], RED,
           ["满版花框装饰，信息挤", "中英混排：GRAND OPENING", "没写营业时间"]),
          ("反问一轮后再出图", ["扁平版/反问器扁平-1.png", "扁平版/反问器扁平-2.png"], BLUE,
           ["扁平色块，无渐变无阴影", "只用米白、陶土橙、墨绿三色", "营业时间写上了，没编日期"])]
x = PAD
top = 170
for gi, (title, files, col, tags) in enumerate(groups):
    gx = x + gi * (2 * W_IMG + GAP + 40 + GAP)
    d.rounded_rectangle((gx, top, gx + 2 * W_IMG + GAP, top + 60), 14, fill=col)
    tw = d.textlength(title, font=f(32, True))
    d.text((gx + (2 * W_IMG + GAP - tw) / 2, top + 9), title, font=f(32, True), fill="white")
    for i, fn in enumerate(files):
        im = Image.open(f"{D}/{fn}").convert("RGB").resize((W_IMG, H_IMG), Image.LANCZOS)
        c.paste(im, (gx + i * (W_IMG + GAP), top + 80))
        d.rectangle((gx + i * (W_IMG + GAP), top + 80, gx + i * (W_IMG + GAP) + W_IMG - 1, top + 80 + H_IMG - 1), outline=(220, 215, 205), width=2)
    ty = top + 80 + H_IMG + 24
    for t in tags:
        mark = "×  " if col == RED else "√  "
        d.text((gx + 6, ty), mark + t, font=f(28, True), fill=col if col == BLUE else (170, 50, 50))
        ty += 44
d.text((PAD, H - 50), "注：反问器把「像 Claude 那种」翻译成行话「扁平化设计」；提示词没写具体配色，三色是出图模型自己选的。原图和记录在仓库 examples/对比实测-海报/。", font=f(20), fill=GRAY)
c.save(f"{D}/对比图-扁平.png")
print(c.size)
