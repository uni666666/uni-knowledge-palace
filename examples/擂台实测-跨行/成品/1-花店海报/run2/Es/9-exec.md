我这边是纯文字窗口，不能生成或保存文件，所以直接给你一份可印刷的 SVG 源码，复制保存后即可导出 PDF 和预览图。

## 设计方案

- **尺寸**：成品 297×420mm，四边各加 3mm 出血，文件为 303×426mm。底色铺满出血区。
- **配色**：奶白底 `#F5F0E6`，正文暖黑 `#2B2926`，点缀色陶土红 `#A65A45`（只用于一条短线和活动句）。
- **字体层级**：店名约 105mm 高，活动句 13mm，地址和营业时间 8mm，日期标签 6mm。
- **留白**：四周安全边距不小于 30mm。文字块总占面积约 25%，留白约 75%。
- **日期位**：活动句下方留一条空白横线，上方小字标注「开业日期」，之后手写或补字都行。
- **字体**：思源宋体（Noto Serif SC）。它的笔画细而有力，比黑体更显质感。

## poster.svg

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="303mm" height="426mm" viewBox="0 0 303 426">
  <!-- 底色，铺满含出血 -->
  <rect x="0" y="0" width="303" height="426" fill="#F5F0E6"/>

  <g font-family="'Noto Serif SC','Source Han Serif SC','Songti SC','SimSun',serif" text-anchor="middle">
    <!-- 店名 -->
    <text x="89.5"  y="175" font-size="105" font-weight="600" fill="#2B2926">一</text>
    <text x="213.5" y="175" font-size="105" font-weight="600" fill="#2B2926">隅</text>

    <!-- 点缀短线 -->
    <line x1="141.5" y1="205" x2="161.5" y2="205" stroke="#A65A45" stroke-width="0.8"/>

    <!-- 活动 -->
    <text x="151.5" y="250" font-size="13" font-weight="600" fill="#A65A45" letter-spacing="1.5">开业周买花送手写卡片</text>

    <!-- 开业日期：留空位 -->
    <text x="151.5" y="283" font-size="6" fill="#2B2926" letter-spacing="1">开业日期</text>
    <line x1="111.5" y1="294" x2="191.5" y2="294" stroke="#2B2926" stroke-width="0.3"/>

    <!-- 地址与时间 -->
    <text x="151.5" y="368" font-size="8" fill="#2B2926" letter-spacing="1">幸福路 18 号</text>
    <text x="151.5" y="381" font-size="8" fill="#2B2926" letter-spacing="1">营业时间 10:00-21:00</text>
  </g>
</svg>
```

## 导出步骤

用 Inkscape 命令行（需先安装），在放有 `poster.svg` 的目录执行：

```powershell
# 印刷 PDF（文字转曲，避免打印店缺字体）
inkscape poster.svg --export-type=pdf --export-text-to-path -o poster_print.pdf

# 预览图
inkscape poster.svg --export-type=png --export-width=1200 -o poster_preview.png
```

没有 Inkscape 也可以用 Illustrator 或 Affinity 打开 SVG，选中文字后「创建轮廓」，再导出 PDF。

## 验收对照

1. **3 米外看清**：店名每字约 105mm，远超 3 米可读所需的约 40mm。
2. **文字一致**：只有店名、地址、营业时间、活动、「开业日期」标签，没有新增文案，日期位留空。
3. **无二维码，留白过半**：没有二维码，留白约 75%。

## 需要你确认

- 「开业日期」这四个字是我加的位置标签。如果想完全不出现标签，删掉对应那行 `<text>` 即可，横线保留。
- 我没有加裁切标记。多数打印店按 303×426mm 的文件自行裁切；如果对方要求裁切线，告诉我，我再补。
- 我没法在这里渲染预览，首次导出后请先看一眼字体是否正确载入。若系统没有思源宋体，会回退到宋体，气质会差一些。

日期定了发我，我可以直接给你填好后的版本。