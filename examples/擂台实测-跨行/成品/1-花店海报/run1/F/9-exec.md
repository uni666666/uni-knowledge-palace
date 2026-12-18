先说明：我这里没有工具，没法生成或检查 PDF，下面是可直接用的 HTML 和出 PDF 的步骤。出片后请你按末尾清单核对。

**关于日期**：你给的"[补充：日期]"没有被替换成实际日期，所以海报上不写日期，也没留任何占位。拿到日期后，我可以帮你加一行小字。

## 1. 字体（均可商用，需自行下载放进 `fonts/`）

| 用途 | 字体 | 许可 | 来源 |
|---|---|---|---|
| 店名 | 思源宋体 SemiBold（`SourceHanSerifSC-SemiBold.otf`） | SIL OFL 1.1 | github.com/adobe-fonts/source-han-serif |
| 活动、地址 | 思源黑体 Light（`SourceHanSansSC-Light.otf`） | SIL OFL 1.1 | github.com/adobe-fonts/source-han-sans |

OFL 允许商用和嵌入 PDF。Chrome 导出 PDF 时会自动子集化并嵌入字体。

## 2. poster.html

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>一隅 开业海报</title>
<style>
@font-face{font-family:"HanSerif";src:url("fonts/SourceHanSerifSC-SemiBold.otf");}
@font-face{font-family:"HanSans";src:url("fonts/SourceHanSansSC-Light.otf");}

/* A3 297×420 + 四边各 3 mm 出血 = 303×426 */
@page{size:303mm 426mm;margin:0}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:303mm;height:426mm}
.page{position:relative;width:303mm;height:426mm;overflow:hidden;
  background:#F3EFE5;               /* 米白，铺满含出血区 */
  -webkit-print-color-adjust:exact;print-color-adjust:exact}

.name{position:absolute;left:40mm;top:100mm;
  font-family:"HanSerif",serif;font-weight:600;
  font-size:100mm;line-height:1;letter-spacing:.08em;color:#33403A}

.event{position:absolute;left:40mm;top:232mm;
  font-family:"HanSans",sans-serif;font-weight:300;
  font-size:20mm;line-height:1.2;letter-spacing:.1em;color:#3D4742;white-space:nowrap}

.addr{position:absolute;left:40mm;top:372mm;
  font-family:"HanSans",sans-serif;font-weight:300;
  font-size:12mm;line-height:1.2;letter-spacing:.08em;color:#55605A;white-space:nowrap}

.sprig{position:absolute;left:205mm;top:262mm;width:62mm;height:111mm}
.sprig *{fill:none;stroke:#8FA597;stroke-width:.5;stroke-linecap:round;stroke-linejoin:round}
.sprig .bud{stroke:#C7A5A3}
</style>
</head>
<body>
<div class="page">
  <div class="name">一隅</div>
  <div class="event">开业买花送手写卡片</div>

  <svg class="sprig" viewBox="0 0 70 125" aria-hidden="true">
    <path d="M36 125 C34 95 28 60 32 16"/>
    <path d="M34.5 100 C24 98 16 90 12 80 C24 80 32 88 34.5 100Z"/>
    <path d="M33.5 80 C44 78 52 70 56 60 C44 60 36 68 33.5 80Z"/>
    <path d="M31.5 58 C22 54 16 46 14 36 C24 38 30 46 31.5 58Z"/>
    <path d="M31 38 C40 36 46 30 48 22 C39 22 33 28 31 38Z"/>
    <circle class="bud" cx="32" cy="11" r="5"/>
  </svg>

  <div class="addr">幸福路 18 号</div>
</div>
</body>
</html>
```

## 3. 导出与转 CMYK（PowerShell）

```powershell
# ① 导出 RGB 版（路径按实际修改）
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --headless --disable-gpu `
  --no-pdf-header-footer --print-to-pdf="poster-rgb.pdf" "file:///C:/你的目录/poster.html"

# ② 转 CMYK（需安装 Ghostscript）
gs -dBATCH -dNOPAUSE -dSAFER -sDEVICE=pdfwrite `
  -sColorConversionStrategy=CMYK -dProcessColorModel=/DeviceCMYK `
  -dEmbedAllFonts=true -dSubsetFonts=true `
  -sOutputFile=poster-cmyk.pdf poster-rgb.pdf
```

- 页面尺寸 303×426 mm 已含出血。Chrome 不会写 TrimBox/BleedBox，如印厂要求，请在 Acrobat 里设置：裁切框为四边各内缩 3 mm。
- 淡色转 CMYK 后可能偏色，建议给印厂按其 ICC 转换，或先看一张数码样。
- 深色字请保持单一的深灰绿，不要变成四色叠加的"富黑"，细黑体套印容易虚。

## 4. 设计说明与自检

- **三条文字**：「一隅」、「开业买花送手写卡片」、「幸福路 18 号」，全文只有这三条，没有感叹号、「大酬宾」、二维码和日期。
- **层级**：店名 100 mm，活动 20 mm，地址 12 mm。
- **留白**：文字和线条花枝合计占版面远不到一半，其余是留白。
- **色彩**：米白底配雾灰绿线条，花苞用一点淡雾粉，无大红大金。
- **图**：自绘 SVG 线条花枝，无网图。

验收时请这样检查：

1. **1/10 灰度**：把 PDF 导出为小图，缩到约 30×42 mm 并转灰度。店名深色对米白底反差大，应能一眼认出。若偏淡，把 `.name` 的颜色再加深。
2. **2 m 可读**：打印一张 A3 贴墙，站在 2 m 外看。活动字高约 20 mm，地址约 12 mm。若地址仍吃力，可放大到 14 mm，它依然是最小一级。
3. **无占位和编造**：用 PDF 阅读器搜索 `[`、`日期`、`电话`，应无结果。同时用 `pdffonts poster-cmyk.pdf` 确认两种字体都显示 `emb yes`。