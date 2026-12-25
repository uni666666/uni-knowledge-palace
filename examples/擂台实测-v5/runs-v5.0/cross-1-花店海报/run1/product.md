下面是完整的竖版海报，一份可直接使用的 SVG 源码（比例 2:3，矢量，可放大到任意尺寸印刷）。保存为 `poster.svg`，用浏览器打开即可预览，也可导入 Figma、Illustrator 后输出 PDF 或印刷。

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 1200" width="800" height="1200">
  <!-- 奶油白底 -->
  <rect width="800" height="1200" fill="#F5F0E4"/>

  <!-- 顶部：盛大开业 -->
  <text x="404" y="130" text-anchor="middle"
        font-family="'Noto Sans SC','Source Han Sans SC','PingFang SC','Microsoft YaHei Light','Microsoft YaHei',sans-serif"
        font-weight="300" font-size="26" letter-spacing="16" fill="#2F4A3A">盛大开业</text>

  <!-- 一枝花 -->
  <g stroke="#2F4A3A" stroke-width="1.2" stroke-linejoin="round" stroke-linecap="round">
    <!-- 叶 -->
    <path d="M402,620 C340,560 330,470 360,420 C385,480 400,540 402,620 Z" fill="#7A9680" fill-opacity="0.85"/>
    <path d="M406,660 C452,610 472,560 466,520 C436,550 411,600 406,660 Z" fill="#9BB09F" fill-opacity="0.85"/>
    <!-- 茎 -->
    <path d="M404,760 C400,620 416,470 410,335" fill="none" stroke-width="2.2"/>
    <!-- 花瓣 -->
    <path d="M410,335 C360,325 345,255 365,218 C395,243 410,285 410,335 Z" fill="#E8D3CC"/>
    <path d="M410,335 C460,325 475,255 455,218 C425,243 410,285 410,335 Z" fill="#E8D3CC"/>
    <path d="M410,335 C368,305 370,235 410,192 C450,235 452,305 410,335 Z" fill="#F0E0DA"/>
  </g>

  <!-- 店名：一隅 -->
  <text x="420" y="880" text-anchor="middle"
        font-family="'Noto Serif SC','Source Han Serif SC','Songti SC','STSong','SimSun',serif"
        font-weight="600" font-size="150" letter-spacing="40" fill="#2F4A3A">一隅</text>

  <!-- 细线 -->
  <line x1="380" y1="935" x2="420" y2="935" stroke="#2F4A3A" stroke-width="1"/>

  <!-- 活动 -->
  <text x="404" y="995" text-anchor="middle"
        font-family="'Noto Sans SC','Source Han Sans SC','PingFang SC','Microsoft YaHei Light','Microsoft YaHei',sans-serif"
        font-weight="300" font-size="30" letter-spacing="8" fill="#2F4A3A">开业周买花，送手写卡片</text>

  <!-- 日期（待补充） -->
  <text x="402" y="1055" text-anchor="middle"
        font-family="'Noto Sans SC','Source Han Sans SC','PingFang SC','Microsoft YaHei Light','Microsoft YaHei',sans-serif"
        font-weight="300" font-size="24" letter-spacing="4" fill="#2F4A3A">[补充：开业日期]</text>

  <!-- 地址 -->
  <text x="402" y="1125" text-anchor="middle"
        font-family="'Noto Sans SC','Source Han Sans SC','PingFang SC','Microsoft YaHei Light','Microsoft YaHei',sans-serif"
        font-weight="300" font-size="24" letter-spacing="4" fill="#2F4A3A">幸福路 18 号</text>
</svg>
```

**设计说明**
- **构图**：单枝花居中偏上，上方只有“盛大开业”，下方是店名和信息，其余全部留白，视线自上而下依次是花、店名、活动、地址。
- **层级**：“一隅”最大，用宋体加粗；其余文字用细黑体，字号小，字距宽，显得克制。
- **配色**：奶油白 `#F5F0E4`、深绿 `#2F4A3A`，花用淡粉和灰绿，整体低饱和。
- **文字**：全部照你给的原文，没有增减。

**需要你处理的两点**
1. 开业日期你没给，我保留了占位 `[补充：开业日期]`。确定后直接替换这行文字即可，日期较短时可把字距调大一点。
2. 字体依赖本机，建议安装思源宋体和思源黑体（Noto Serif SC、Noto Sans SC），效果最好。送印前请把文字转曲线，避免换电脑后字体丢失。

**尺寸建议**：比例 2:3，可直接按 A2（420×594 mm 接近）或 60×90 cm 输出，印刷时四边留 3 mm 出血。