# 开业海报「一隅」：第一轮方案与可执行材料

**先说清边界：** 这个窗口里我不能运行脚本、生成 PDF 或检查你的电脑，所以现在没有任何实验结果，下面所有判断都是"待验证"。我能做的是把方案、脚本、测试包和报告骨架写好，你在本机运行，或把我放进有工具的会话里执行。我不会编造测试数据。

## 0. 请你先核对（定稿前必须）

- 店名：**一隅**（"隅"是左耳旁＋"禺"，请确认没有别的写法或异体字）
- 地址：**幸福路 18 号**（是否要加小区名、楼栋或商铺号？）
- 这两项会在预检脚本里作为固定字符串比对，防止排版时改错。

## 1. 环境检查（PowerShell，只读，不安装任何东西）

```powershell
python --version; py -0p
python -m pip list 2>$null | Select-String "pymupdf|pillow|numpy|playwright|fonttools"
Get-Command gswin64c,magick,msedge,chrome -ErrorAction SilentlyContinue
```

缺什么就按下面的替代方案处理，安装前我会先问你：

| 缺少 | 替代 |
|---|---|
| Playwright | 用系统自带的 Edge：`msedge --headless --print-to-pdf=out.pdf poster.html` |
| PyMuPDF | 预检功能会缺失，必须装；或让印刷店出预检报告 |
| Ghostscript | 没有它做不了真正的 CMYK PDF；备选是 Scribus，或把 RGB PDF 交印刷店转换（需先问清他们要不要） |

**已知限制：** Chromium 输出的 PDF 是 RGB，并且没有 TrimBox 和 BleedBox。TrimBox 和 BleedBox 用 PyMuPDF 补写；CMYK 要另做转换，或由印刷店转换。所以"按 CMYK 准备"在本机流程里只能做到软打样，不能保证成品文件就是 CMYK。

## 2. 受控比较的设计

**三个方向保持一致的部分**

- 版面：A3 成品 297×420，含出血 303×426。
- 文字块：位置和字号完全一致，都在右下角。
- 色板：米白底、墨绿字，第三色暖棕。这套色板是我的假设，不是定论。
- 文案：
  - 店名：一隅
  - 定位：花店（"一隅"本身看不出卖什么，所以必须放，测试也会验证）
  - CTA：开业买花，送手写卡片（10 字，含逗号）
  - 地址：幸福路 18 号
  - 开业日期、营业时间：醒目占位
  - 无感叹号，无"大酬宾"

副文案用语归你定，我在原型里不加。

**只有主视觉不同**

- **A**：单枝花。没有朋友的原图之前，先用自绘矢量占位。
- **B**：纯文字，上方大面积留空。
- **C**：真实手写卡片扫描图，没拿到之前用占位框。

**HTML 模板（`poster/src/poster.html`，改 `<body class>` 切换方向）：**

```html
<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<style>
@page{size:303mm 426mm;margin:0}
:root{--bg:#F2EDE2;--ink:#1E3A2F;--acc:#A9784F}
*{margin:0;padding:0;box-sizing:border-box}
body{width:303mm;height:426mm;background:var(--bg);color:var(--ink);position:relative;overflow:hidden;
  font-family:"Source Han Sans SC",sans-serif;font-weight:300}
.blk{position:absolute;right:28mm;bottom:28mm;text-align:right}
.name{font-family:"Source Han Serif SC",serif;font-weight:700;font-size:80mm;line-height:1;letter-spacing:.06em}
.tag{font-size:12mm;letter-spacing:.3em;margin-top:6mm}
.cta{font-size:16mm;font-weight:400;margin-top:14mm;color:var(--acc)}
.addr{font-size:9mm;margin-top:8mm}
.meta{font-size:9mm;margin-top:3mm}
.ph{background:#ffe14d;color:#000;font-weight:700;outline:1mm solid #d00}
.hero{position:absolute;left:28mm;top:40mm;width:170mm;height:190mm}
body.A .hB,body.A .hC,body.B .hA,body.B .hC,body.C .hA,body.C .hB{display:none}
</style>
<body class="A">
<div class="hero hA"><!-- 自绘矢量占位，非最终照片 -->
 <svg viewBox="0 0 170 190" width="100%" height="100%">
  <path d="M85 190 C80 140 90 100 85 50" stroke="#1E3A2F" stroke-width="2" fill="none"/>
  <ellipse cx="85" cy="40" rx="22" ry="30" fill="#A9784F"/>
  <ellipse cx="62" cy="120" rx="8" ry="22" transform="rotate(-35 62 120)" fill="#1E3A2F"/>
 </svg></div>
<div class="hero hC"><div class="ph" style="width:100%;height:100%">[待填：手写卡片扫描图]</div></div>
<div class="hero hB"></div>
<div class="blk">
 <div class="name">一隅</div><div class="tag">花店</div>
 <div class="cta">开业买花，送手写卡片</div>
 <div class="addr">幸福路 18 号</div>
 <div class="meta"><span class="ph">[待填：开业日期]</span></div>
 <div class="meta"><span class="ph">[待填：营业时间]</span></div>
</div></body></html>
```

**字体**

- 候选：思源宋体（标题）加思源黑体 Light（细字）。
- 只从官方发布页（Adobe Fonts 的 GitHub releases）下载，解压到独立空目录。
- 阅读包内自带的许可证文本，确认可商用、可嵌入 PDF 后再用。我印象里是 SIL OFL，但你要求以许可证原文为准，我不在这里下结论。
- 用 fontTools 检查"隅"的字形覆盖，并检查 OS/2 表的 `fsType` 嵌入权限。

## 3. 实验室检验脚本

放在 `poster/scripts/`，输出存 `poster/evidence/`。

### ① 距离缩放：`scale_sim.py`

**换算：**

- 等效观看：在距离 D 处看 A3，等于在 0.5 m 处看缩小到 0.5/D 的版本。
- 5 m：k = 0.1，297×420 mm 变成 29.7×42 mm。
- 2 m：k = 0.25，变成 74×105 mm。
- 屏幕像素：px = mm / 25.4 × 屏幕实际 ppi。
- 看的时候要 100% 缩放，眼睛离屏 50 cm。直接打印缩小版比看屏幕更可靠。

```python
import sys
from PIL import Image, ImageOps, ImageFilter
src, out = sys.argv[1], sys.argv[2]            # src = 已裁掉出血的成品尺寸 PNG
ppi = float(sys.argv[3]) if len(sys.argv) > 3 else 96
im = Image.open(src).convert("RGB")
for dist, tag in [(5, "5m"), (2, "2m")]:
    k = 0.5 / dist
    w_mm, h_mm = 297 * k, 420 * k
    w, h = round(w_mm / 25.4 * ppi), round(h_mm / 25.4 * ppi)
    s = im.resize((w, h), Image.LANCZOS)
    s.save(f"{out}_{tag}_color.png")
    ImageOps.grayscale(s).filter(ImageFilter.GaussianBlur(0.8)).save(f"{out}_{tag}_gray_blur.png")
    print(tag, f"{w_mm:.1f}x{h_mm:.1f}mm", f"{w}x{h}px@{ppi}ppi")
```

模糊半径 0.8 是任意取的，只用来淘汰明显读不出的方案。

**读取顺序的记录方式：** 找一个没看过原图的人，看缩小图 3 秒，口述先读到什么，记下顺序。这是观察，不是计算。

**粗算店名字高（通用视觉经验，未验证）：**

- 5 m 处，5 角分对应的字高约 5000×tan(5′) ≈ 7 mm，这只是勉强可辨的下限。
- 舒适阅读通常要乘数倍。"隅"笔画多，取值要更保守。
- 当前店名字高 80 mm，约为该下限的 11 倍，预计够用，但要靠现场 5 m 照片验证。

### ② 对比度：`contrast.py`

```python
def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
def L(rgb):
    r, g, b = map(lin, rgb)
    return .2126 * r + .7152 * g + .0722 * b
def cr(a, b):
    hi, lo = sorted((L(a), L(b)), reverse=True)
    return (hi + .05) / (lo + .05)
def glare(rgb, gain=.6, lift=60):                # 模拟强光：压对比并整体提亮；参数是假设，应按现场照片校准
    return tuple(min(255, max(0, round((c - 128) * gain + 128 + lift))) for c in rgb)
hex2 = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
bg = hex2("#F2EDE2")
pairs = {"店名 墨绿": hex2("#1E3A2F"), "CTA 暖棕": hex2("#A9784F"), "地址 墨绿": hex2("#1E3A2F")}
for n, fg in pairs.items():
    print(f"{n}: 正常 {cr(fg, bg):.2f}  强光 {cr(glare(fg), glare(bg)):.2f}")
```

- 对比度 ≥7:1 只是通用起点。
- 暖棕 CTA 很可能低于 7:1。这一点要如实报告，并交给你和测试来取舍，不要事后调整阈值。
- 方向 A 和 C 的文字若压在图上，要取实际渲染图里文字外接框的背景色中位数来算。

### ③ 字重

- 把「隅」按 5 m 和 2 m 缩小后，分别在 Bold、Medium、Regular 下并排导出。
- 看右半部分"禺"内部的横画是否粘连。
- 糊了就换字重重测，记录文件名。

### ④ CMYK 软打样：`softproof.py`

```python
import sys
from PIL import Image, ImageCms
src, icc, out = sys.argv[1:4]
srgb = ImageCms.createProfile("sRGB")
cmyk = ImageCms.getOpenProfile(icc)
t = ImageCms.buildProofTransform(srgb, srgb, cmyk, "RGB", "RGB",
        renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,
        proofRenderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,
        flags=ImageCms.FLAGS["SOFTPROOFING"])
Image.open(src).convert("RGB").point(lambda v: v)   # 保持原图
ImageCms.applyTransform(Image.open(src).convert("RGB"), t).save(out)
```

- 有印刷店的 ICC 就用它。没有的话，选一个常见标准（例如 FOGRA39 或 FOGRA51）并在报告里写明。
- ICC 文件只从机构官方页面下载，并阅读其使用条款。
- 对墨绿、米白、暖棕三个色块，各算打样前后的 ΔE，并记录 L* 和 C* 的变化。C* 明显下降就是"发灰"。这些数字只是辅助，最终以印刷店打样为准。

### ⑤ 预检：`preflight.py`

```python
import sys, re, fitz
MM = 72 / 25.4
doc = fitz.open(sys.argv[1]); ok = True
def bad(m):
    global ok; ok = False; print("FAIL", m)
for i, p in enumerate(doc, 1):
    mb = p.mediabox
    if abs(mb.width / MM - 303) > .3 or abs(mb.height / MM - 426) > .3: bad(f"p{i} 页面不是 303x426mm")
    for key in ("TrimBox", "BleedBox"):
        if doc.xref_get_key(p.xref, key)[0] == "null": bad(f"p{i} 缺少 {key}")
    t = p.trimbox
    if all(abs(v / MM - 3) < .2 for v in (t.x0 - mb.x0, t.y0 - mb.y0, mb.x1 - t.x1, mb.y1 - t.y1)) is False:
        bad(f"p{i} TrimBox 不是四边内缩 3mm")
    for f in p.get_fonts(full=True):
        if f[0] <= 0 or f[1] == "n/a": bad(f"p{i} 字体未嵌入: {f[3]}")
        if f[2] == "Type3": print("WARN Type3 字体:", f[3])
    for im in p.get_image_info(xrefs=True):
        dpi = im["width"] / (im["bbox"][2] - im["bbox"][0]) * 72
        if dpi < 300: bad(f"p{i} 图片有效分辨率 {dpi:.0f} dpi")
    txt = p.get_text()
    if re.search(r"待填|\[|\]|TODO|XXX", txt): bad(f"p{i} 残留占位符")
    if re.search(r"[!！]|大酬宾", txt): bad(f"p{i} 出现感叹号或违禁措辞")
    for must in ("一隅", "幸福路 18 号"):
        if must not in txt: bad(f"p{i} 缺少 {must}")
print("PASS" if ok else "存在问题")
```

- 原型阶段占位符会让它报 FAIL，这是预期行为，最终文件必须 PASS。
- 如果印刷店要求字体转曲，文本检查要在转曲前的版本上跑，转曲后的 PDF 里没有文本可查。
- 补写 TrimBox 和 BleedBox：用 `page.set_trimbox(rect)` 和 `page.set_bleedbox(rect)`。

### 其余两项指标

- 留白 ≥40%：统计渲染图中与底色差小于阈值的像素占比。
- 色比 60/30/10：把像素归类到最近的色板颜色再统计。
- 如果结果不到 40%，就在报告里写"未达假设值，测试结论是否仍通过"，不要为了凑数改标准。

## 4. 现场测试包

### 4.1 拍摄清单（一页）

**A. 张贴位**

- 张贴板：宽×高、离地高度，卷尺入镜拍一张；材质、是否反光、是否有玻璃罩；可用的固定方式；是否需要物业同意。
- 旁边的海报：先拍整面板，再逐张特写。

**B. 照片和视频（统一用手机 1× 镜头，关美颜，锁曝光，不要压缩，用"原图"或文件发送）**

- 正面平拍：镜头与板中心等高，尽量正对。
- 5 m 一组：地面贴胶带标距；2 m 同样一组。
- 每个位置各拍一张从两个来向走过来的视角。
- 早（约 7–9 点）和晚（约 17–19 点）各做一次，有强光或逆光时间段多做一次。
- 每组画面里放一张白纸或灰卡，并记录时间和天气。
- 一段 10–15 秒的视频：从主要来向走向门口，不要中途停下。
- 夜间如果有灯光，补拍一次。
- 命名：`位置_距离_时段_序号.jpg`。

**C. 站在门口观察 10 分钟（早晚高峰各一次）**

| 时间 | 人数 | 走过或停下 | 来向 | 方式（步行、骑车、带娃、看手机） | 视线落点（板的哪个位置，看哪张海报） | 停留秒数 |
|---|---|---|---|---|---|---|

**D. 店里**

- 花的原图：朋友原相机拍摄，用"文件"发送。
- 一张真实手写卡片：正面平拍或 600 dpi 扫描，使用前要先征得写字人同意。

**E. 印刷店**

- 色彩模式、ICC、出血、字体转曲还是嵌入、是否要求 PDF/X 格式。
- 纸张克重和涂层、最大墨量、纯黑是否要加色。
- 打样费用和周期，并要一张纸样。

### 4.2 三秒回忆测试

**设置**

- 9 位没参与过的居民，每个方向 3 人，抽签分配，每人只看一个方向。
- 展示方式：优先在 5 m 处看 A3 打印件；做不到就用 50 cm 处的 5 m 等效缩小版。三个方向必须用同一种方式。
- 记录实际用的是哪种方式。

**话术**

1. "我们在做一张海报，想请你帮个忙，大约一分钟。我给你看一张图，3 秒后收起来，你不用刻意记。"
2. 展示 3 秒，收起。
3. 先问开放题："你刚才看到了什么？"（先记原话，避免后面的提问引导）
4. "店名是什么？"（要求说出或写出来，记录是否写对，比如是否被写成"一偶"或"一遇"）
5. "这家店卖什么？"
6. "有什么活动？"
7. 最后并排给他看三张，问："如果在路上看到，哪张更想走近看？为什么？"

**记录表**

| 编号 | 方向 | 开放回忆原话 | 店名（对/错/没说） | 卖什么（对/错） | 活动（说出送卡片：是/否） | 并排选哪张 | 备注 |
|---|---|---|---|---|---|---|---|

**判定线的建议**

- 你的暂定线是"多数能说出一隅并知道是花店，至少一半能说出送卡片"。
- 每个方向只有 3 人时，"多数"等于至少 2 人，"一半"向上取整也是 2 人，两条实际一样。
- 建议补一条：一个方向若 3 人里没人说对店名，直接淘汰。
- 如果三个方向都过线，或都不过线，测试就没有区分度，决策回到你的偏好，或扩大样本。
- 报告里直接写"3 人中 2 人"，不换算百分比。
- 最后并排选择的问题有曝光偏差：他刚看过的那张更可能被选，只作参考。

### 4.3 三个方向的物料

- 等效 5 m 缩小版：A、B、C 各一张，29.7×42 mm，用 `scale_sim.py` 生成后打印。
- 原尺寸 A3 打样文件：三张，用于贴到门口拍照。

## 5. 一页报告骨架（现阶段所有观察为空）

### ① 可实验的决策

| 决策 | 选项 | 观察（文件名） | 推荐 | 未验证部分 |
|---|---|---|---|---|
| 主视觉 | A / B / C | `fieldkit/recall_log.csv`，`evidence/*_5m_gray_blur.png` | 待测 | 5 m 门口真实视线、早晚光线 |
| 店名字号 | 80 mm 起，视测试增减 | `evidence/*_5m_*.png`，现场 5 m 照片 | 待测 | 现场读取效果 |
| 字重 | Bold / Medium / Regular | `evidence/weight_隅_*.png` | 待测 | 实际印刷后笔画粘连 |
| 色板（CMYK） | 米白、墨绿、暖棕 | `evidence/softproof_*.png`，ΔE 表 | 待测 | 印刷店实际打样 |
| A3 在目标距离是否读得清 | A3 / 加大 / 换材质 | 现场 5 m、2 m 照片 | 待测 | 全部（需要现场数据） |

另外，"留白 ≥40%、色比 60/30/10、对比度 ≥7:1、店名 5 m 可读、地址 2 m 可读、CTA ≤12 字、宋体加黑体细字重"都是未验证假设，会逐项在报告里标注依据或标"未验证"。

### ② 留给你决定的事项

- **测试打平时的审美取向：** 方向 A 更柔和，B 最克制但"卖什么"全靠"花店"二字，C 最有人情味但最依赖卡片字迹。三者对回忆结果的影响要看测试。
- **优惠条款（数量、期限、门槛）：** 加条款会拉长 CTA，可能超过 12 字，也会分散对"送卡片"的注意力。不加则可能引发"送完了吗"的疑问。
- **副文案用语：** 我没有写。每多一行字，留白和层级都会变化，需要重测。
- **是否放二维码或联系方式：** 放了占面积，会降低留白，且只有 2 m 内才扫得到。不放则全靠路人记地址。
- **读不清时加大尺寸或换材质：** 加大到 A2 要看张贴板放不放得下，成本更高。哑面材质可减反光，成本较低。取舍是钱和效果的问题。
- **是否使用手写卡片实物（方向 C）：** 涉及字迹风格是否代表店、写字人是否同意。
- **照片用谁的：** 朋友自拍（真实但质量不定，要看原图分辨率是否 ≥300 dpi）、购买授权图、或自绘矢量（可控但不真实）。我不会从网上取图。

### ③ 你需要提供或去做的事（按顺序）

1. 核对店名「一隅」和地址「幸福路 18 号」的字形与写法。
2. 运行第 1 节的环境检查，把结果贴给我，并确认哪些可以安装。
3. 补充开业日期、营业时间，以及是否放二维码的决定。
4. 向印刷店要文件规范和纸样。
5. 让朋友发来花的原图，并提供一张真实手写卡片的照片或扫描件。
6. 按拍摄清单拍现场，并做 10 分钟观察。
7. 打印原尺寸 A3 打样和 5 m 缩小版，找 9 位居民做三秒回忆测试。
8. 把 A3 打样贴到门口，早晚各拍 5 m 和 2 m 的照片，发给我复盘。
9. 把定稿文件交印刷店预检并打样，等你确认后才算定稿。

## 6. 现在不能宣称的事

- 没有现场数据、没有回忆测试结果，所以不会定稿，也不会推荐具体方向。
- 实验室模拟只能淘汰明显读不清的方案，不能证明有效，报告里不会写"已验证"。

下一步最有用的是：你先回复核对结果和环境检查输出。如果你在能执行文件操作的会话里继续，我可以直接生成三个原型、跑脚本并整理 evidence/。