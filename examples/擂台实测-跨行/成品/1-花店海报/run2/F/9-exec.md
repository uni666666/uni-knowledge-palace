我这个窗口没有工具，没法生成或检查 PDF 文件，所以下面给你一份能直接运行的脚本和设计规格。脚本我没跑过，样式需要你看一眼成稿再微调。

## 设计规格

- **成品尺寸**：A3 竖版 297×420 mm，四边出血 3 mm，页面实际 303×426 mm，并写入 TrimBox 和 BleedBox。
- **安全边距**：成品边内 20 mm，所有文字和线稿都在这个范围内。
- **颜色**：全部 CMYK，不含 RGB。
  - 底色：浅灰绿 C10 M3 Y14 K4
  - 字色：深灰绿黑 C65 M40 Y60 K80
  - 花枝线稿：鼠尾草绿 C45 M22 Y45 K20
  - 没有大红大金。
- **字体**：霞鹜文楷 LXGW WenKai，Bold 和 Medium 两个字重。采用 SIL OFL 协议，可免费商用，带手写感，和"手写卡片"呼应。
- **层级**（字高）：

| 内容 | 字高 |
|---|---|
| 「一隅」竖排 | 88 mm |
| 优惠"开业周买花 / 送手写卡片" | 32 mm |
| 地址、营业时间、日期占位 | 14 mm |
| "花店"小字 | 16 mm |

- **版面**：
  - 店名靠右竖排，"花店"在其下。
  - 花枝线稿在左上，约占版面 10%，没有实拍图。
  - 优惠在左中，日期占位在其下，地址和时间在左下。
  - 空白估计超过 60%。
- **日期**：虚线框加文字"开业日期 [补充：开业日期]"，没有编造日期。
- **二维码**：未放置。

## 生成脚本

准备工作：
1. 安装 reportlab：`pip install reportlab`。
2. 从 GitHub 的 lxgw/LxgwWenKai 发布页下载 `LXGWWenKai-Bold.ttf` 和 `LXGWWenKai-Medium.ttf`，放在脚本同目录。

```python
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import CMYKColor
from reportlab.lib.units import mm

W, H, B = 297, 420, 3          # 成品尺寸与出血(mm)
DATE = None                     # 定了日期就改成如 "10月1日"；None 时显示醒目占位框

pdfmetrics.registerFont(TTFont("WK-Bold", "LXGWWenKai-Bold.ttf"))
pdfmetrics.registerFont(TTFont("WK-Med",  "LXGWWenKai-Medium.ttf"))

BG   = CMYKColor(0.10, 0.03, 0.14, 0.04)
INK  = CMYKColor(0.65, 0.40, 0.60, 0.80)
SAGE = CMYKColor(0.45, 0.22, 0.45, 0.20)

c = canvas.Canvas("yiyu_poster_A3.pdf",
                  pagesize=((W + 2*B) * mm, (H + 2*B) * mm))
c.setTrimBox((B*mm, B*mm, (W+B)*mm, (H+B)*mm))
c.setBleedBox((0, 0, (W+2*B)*mm, (H+2*B)*mm))
c.translate(B*mm, B*mm)
c.scale(mm, mm)                 # 此后坐标与字号单位均为 mm，原点为成品左下角

# 底色（铺满出血）
c.setFillColor(BG)
c.rect(-B, -B, W + 2*B, H + 2*B, stroke=0, fill=1)

# ---- 花枝线稿 ----
def bez(t, p):
    (x0,y0),(x1,y1),(x2,y2),(x3,y3) = p
    u = 1 - t
    return (u**3*x0 + 3*u*u*t*x1 + 3*u*t*t*x2 + t**3*x3,
            u**3*y0 + 3*u*u*t*y1 + 3*u*t*t*y2 + t**3*y3)

def leaf(x, y, ang, L, w):
    c.saveState()
    c.translate(x, y); c.rotate(ang)
    p = c.beginPath()
    p.moveTo(0, 0)
    p.curveTo(L*0.3, w, L*0.7, w, L, 0)
    p.curveTo(L*0.7, -w, L*0.3, -w, 0, 0)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()

P = [(60, 195), (45, 260), (105, 310), (85, 375)]
c.setStrokeColor(SAGE); c.setLineWidth(0.6); c.setLineCap(1)
p = c.beginPath(); p.moveTo(*P[0]); p.curveTo(*P[1], *P[2], *P[3])
c.drawPath(p, stroke=1, fill=0)
for t, ang, L in [(0.15,120,26),(0.30,55,28),(0.45,125,24),(0.60,50,22),(0.75,125,18)]:
    x, y = bez(t, P); leaf(x, y, ang, L, 5)
tx, ty = P[3]
for k in range(5):              # 顶端小花：五瓣线稿
    leaf(tx, ty, 90 + k*72, 12, 4)
c.circle(tx, ty, 1.5, stroke=1, fill=0)

# ---- 文字 ----
c.setFillColor(INK)
c.setFont("WK-Bold", 88)                       # 店名，竖排
c.drawCentredString(212, 322, "一")
c.drawCentredString(212, 227, "隅")
c.setFont("WK-Med", 16)                        # 花店小字
c.drawCentredString(212, 195, "花")
c.drawCentredString(212, 175, "店")

c.setFont("WK-Bold", 32)                       # 优惠
c.drawString(28, 135, "开业周买花")
c.drawString(28, 98,  "送手写卡片")

if DATE is None:                               # 日期占位：虚线框
    c.setStrokeColor(INK); c.setLineWidth(0.8); c.setDash(3, 2)
    c.rect(28, 62, 200, 24, stroke=1, fill=0)
    c.setDash()
    c.setFont("WK-Bold", 14)
    c.drawString(34, 70, "开业日期　[补充：开业日期]")
else:
    c.setFont("WK-Med", 14)
    c.drawString(28, 70, f"开业日期　{DATE}")

c.setFont("WK-Med", 14)                        # 地址与时间
c.drawString(28, 42, "幸福路 18 号")
c.drawString(28, 24, "营业时间　10:00–21:00")

c.showPage(); c.save()
```

## 转曲和验收

1. **转曲**：脚本默认会把字体子集嵌入，满足"嵌入"。印厂要求转曲时，可再运行：
   `gs -o yiyu_outlined.pdf -sDEVICE=pdfwrite -dNoOutputFonts yiyu_poster_A3.pdf`
   转完需确认颜色仍是 CMYK。
2. **出血**：用 Acrobat 或 `pdfinfo -box` 检查，MediaBox 应为 303×426 mm，TrimBox 内缩 3 mm。
3. **色彩**：Acrobat 的"输出预览"里不应出现 RGB 对象。
4. **日期占位**：确认开业日期后，把 `DATE` 改成实际日期再重新生成，虚线框就会消失。上印前务必核对这一处。
5. **3 米可读**：店名 88 mm 高、优惠 32 mm 高，远超 3 米外的可读门槛。建议把成品 PDF 缩到 A4 贴墙、退后约 1 米，看店名和优惠是否一眼能读出。
6. **花枝**：我只能凭坐标推算形状，成品里叶片疏密和角度可能要改。调整 `P` 的控制点和叶片列表即可，注意线稿占比保持在 20% 以内。

室外张贴建议选防水或防晒的哑面材质，这类材质对淡色底的还原更稳。