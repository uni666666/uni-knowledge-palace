我在这个窗口里没有文件和命令工具，没法直接生成 PDF。下面给你一份可直接运行的脚本，一次输出符合要求的可印 PDF，另附设计参数和待确认事项。

## 先说明一件事
**开业日期仍是占位符「[补充：开业日期]」，你没给具体日期。** 按“不编造、无残留占位符”的验收要求，我在海报里**没有放日期**，只放店名、优惠、地址三项。给我日期后，我会在地址下方加一行小字（约 7 mm，不抢层级）。

## 设计参数
| 项目 | 设定 |
|---|---|
| 尺寸 | 成品 A3 竖版 297×420 mm，四边出血 3 mm，页面 303×426 mm |
| 色彩 | 底色米白 C3 M4 Y12 K0；文字墨绿 C85 M40 Y70 K60；全程 CMYK |
| 店名 | 「一隅」思源宋体 Bold，单字 100 mm，字距 22 mm，左对齐 |
| 优惠 | 「开业买花　送手写卡片」思源黑体 Light，18 mm，字距 3 mm |
| 地址 | 「幸福路18号」思源黑体 Light，10 mm，字距 2.5 mm |
| 层级 | 店名 100 : 优惠 18 : 地址 10 |
| 留白 | 上部约 140 mm 完全留空，加上文字块之间的空隙，整体约四成 |
| 文案 | 无感叹号，无“大酬宾”，无二维码和图片 |
| 字体 | 思源宋体、思源黑体均为 SIL OFL 协议，可免费商用 |
| 转曲 | 脚本用字形轮廓直接画成矢量图形，PDF 里不嵌入任何字体 |

## 生成脚本
先安装依赖：`pip install fonttools reportlab`。再从 Adobe Fonts 的 GitHub 仓库下载 `SourceHanSerifSC-Bold.otf` 和 `SourceHanSansSC-Light.otf`，放在脚本同目录。

```python
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

BLEED = 3
W, H = 297 + 2*BLEED, 420 + 2*BLEED
GREEN = (0.85, 0.40, 0.70, 0.60)
CREAM = (0.03, 0.04, 0.12, 0.0)

class RLPen(BasePen):
    def __init__(self, gs, path, s, ox, oy):
        super().__init__(gs)
        self.p, self.s, self.ox, self.oy = path, s, ox, oy
    def _t(self, pt):
        return pt[0]*self.s + self.ox, pt[1]*self.s + self.oy
    def _moveTo(self, pt): self.p.moveTo(*self._t(pt))
    def _lineTo(self, pt): self.p.lineTo(*self._t(pt))
    def _curveToOne(self, a, b, c):
        self.p.curveTo(*self._t(a), *self._t(b), *self._t(c))
    def _closePath(self): self.p.close()

def draw_text(c, font, text, x_mm, y_mm, size_mm, track_mm):
    cmap, gs = font.getBestCmap(), font.getGlyphSet()
    s = size_mm * mm / font['head'].unitsPerEm
    x = x_mm * mm
    for ch in text:
        name = cmap.get(ord(ch))
        if name is None:
            raise SystemExit(f"字体缺字：{ch}")
        path = c.beginPath()
        gs[name].draw(RLPen(gs, path, s, x, y_mm*mm))
        c.drawPath(path, fill=1, stroke=0)
        x += gs[name].width * s + track_mm * mm

serif = TTFont("SourceHanSerifSC-Bold.otf")
sans  = TTFont("SourceHanSansSC-Light.otf")

c = canvas.Canvas("一隅_开业海报_A3.pdf", pagesize=(W*mm, H*mm))
c.setTrimBox((BLEED*mm, BLEED*mm, (W-BLEED)*mm, (H-BLEED)*mm))
c.setBleedBox((0, 0, W*mm, H*mm))

c.setFillColorCMYK(*CREAM)
c.rect(0, 0, W*mm, H*mm, stroke=0, fill=1)

c.setFillColorCMYK(*GREEN)
L = BLEED + 40                      # 左边距：成品内 40 mm
draw_text(c, serif, "一隅",        L, BLEED + 190, 100, 22)
draw_text(c, sans,  "开业买花　送手写卡片", L, BLEED + 140, 18, 3)
c.setStrokeColorCMYK(*GREEN); c.setLineWidth(0.6)
c.line(L*mm, (BLEED+118)*mm, (L+30)*mm, (BLEED+118)*mm)
draw_text(c, sans,  "幸福路18号",  L, BLEED + 40, 10, 2.5)

c.showPage(); c.save()
```

## 交付前检查
1. **2 米外可读**：店名字高约 90 mm、优惠约 16 mm，远超 2 米阅读所需。建议 A3 打印出来，退后 2 米实际看一眼。
2. **留白**：文字块集中在页面下部，上方约 140 mm 完全空白。打印后看到偏满或偏空，可调 `BLEED + 190` 这类 y 值。
3. **无多余文字**：成品里只有三段文字和一条短线，没有占位符。
4. **印前**：
   - 用 Acrobat 的“预检”或 `pdffonts` 确认没有嵌入字体。
   - 脚本输出的是 DeviceCMYK，没有 PDF/X 标记和输出意图。如果印刷厂要求 PDF/X-1a，让他们转一次，或用 Acrobat 另存。
   - 墨绿的 CMYK 值是屏幕估算，建议先打一张小样确认颜色。

把开业日期告诉我，我就把日期行加进脚本。