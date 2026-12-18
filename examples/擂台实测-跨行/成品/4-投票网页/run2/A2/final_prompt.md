【我】
我是班长，想做个小网页让全班同学投票，选毕业旅行去哪，大概有五个地方。我不会写代码，听说 AI 能直接帮忙写，你帮我弄一个吧。

【你】
先说一个重要的限制，免得白忙：**只有一个 HTML 文件的网页，没法把全班同学的票汇总起来**。每个人的投票只会存在自己的手机或电脑里，你看不到别人的结果。要真正汇总，需要后端服务器或在线数据库。

## 方案一：直接用现成工具（最省事，推荐）
用**腾讯问卷、问卷星或微信群投票**，3 分钟就能建好：
1. 新建一个单选题，把 5 个地点填成选项。
2. 可以加一个“姓名”必填项，防止重复投票。
3. 把链接或二维码发到班级群，结果自动统计成图表。

## 方案二：自己的网页（下面的代码）
下面这个页面有 5 个选项、提交按钮和结果条形图，界面完整。但票只存在当前浏览器里，适合先看看效果，或在一台电脑上用投影现场投票。要让全班数据真正汇总，需要再接一个在线数据库，那一步我可以再帮你做。

把下面的内容保存为 `vote.html`，双击用浏览器打开即可（地点名字改成你们的候选地）：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>毕业旅行投票</title>
<style>
  body { font-family: "Microsoft YaHei", sans-serif; background:#f4f6fa; margin:0; padding:20px; }
  .box { max-width:480px; margin:0 auto; background:#fff; border-radius:12px; padding:24px; box-shadow:0 2px 10px rgba(0,0,0,.08); }
  h1 { font-size:22px; text-align:center; }
  label.opt { display:block; padding:12px; margin:8px 0; border:1px solid #ddd; border-radius:8px; cursor:pointer; }
  label.opt:hover { background:#eef3ff; }
  input[type=text] { width:100%; padding:10px; box-sizing:border-box; margin-top:8px; border:1px solid #ddd; border-radius:8px; }
  button { width:100%; padding:12px; margin-top:14px; background:#3b6cf6; color:#fff; border:0; border-radius:8px; font-size:16px; cursor:pointer; }
  .bar-row { margin:10px 0; }
  .bar { background:#e6ebf5; border-radius:6px; overflow:hidden; height:22px; }
  .bar div { background:#3b6cf6; height:100%; color:#fff; font-size:12px; line-height:22px; padding-left:6px; white-space:nowrap; }
  #msg { color:#d33; text-align:center; min-height:20px; }
</style>
</head>
<body>
<div class="box">
  <h1>🎒 毕业旅行去哪儿？</h1>
  <div id="options"></div>
  <input type="text" id="name" placeholder="请输入你的姓名（每人只能投一次）">
  <button onclick="submitVote()">提交投票</button>
  <div id="msg"></div>
  <h2 style="font-size:18px">当前结果</h2>
  <div id="results"></div>
</div>

<script>
  // ↓↓↓ 在这里修改 5 个候选地点 ↓↓↓
  const places = ["三亚", "成都", "厦门", "西安", "青岛"];

  const data = JSON.parse(localStorage.getItem("vote_data") || '{"votes":{}}');

  function save() { localStorage.setItem("vote_data", JSON.stringify(data)); }

  function renderOptions() {
    document.getElementById("options").innerHTML = places.map((p, i) =>
      `<label class="opt"><input type="radio" name="place" value="${i}"> ${p}</label>`
    ).join("");
  }

  function renderResults() {
    const counts = places.map(() => 0);
    Object.values(data.votes).forEach(i => counts[i]++);
    const total = counts.reduce((a, b) => a + b, 0) || 1;
    document.getElementById("results").innerHTML = places.map((p, i) => {
      const pct = Math.round(counts[i] / total * 100);
      return `<div class="bar-row">${p}：${counts[i]} 票
        <div class="bar"><div style="width:${pct}%">${pct}%</div></div></div>`;
    }).join("");
  }

  function submitVote() {
    const name = document.getElementById("name").value.trim();
    const sel = document.querySelector('input[name="place"]:checked');
    const msg = document.getElementById("msg");
    if (!name) { msg.textContent = "请先输入姓名"; return; }
    if (!sel) { msg.textContent = "请选择一个地点"; return; }
    if (data.votes[name] !== undefined) { msg.textContent = "这个名字已经投过票了"; return; }
    data.votes[name] = Number(sel.value);
    save();
    msg.style.color = "#2a9d4b";
    msg.textContent = "投票成功，谢谢！";
    renderResults();
  }

  renderOptions();
  renderResults();
</script>
</body>
</html>
```

## 想做成真正能全班用的版本？
告诉我你更倾向哪种，我再帮你改：
- **免费在线数据库**（如 Supabase、LeanCloud），票会汇总到云端，再把网页发布到免费托管平台，生成一个全班都能打开的链接；
- 或者就用方案一，不用写代码。

如果只是想快点收到结果，我个人建议直接用方案一。

【我】
我想做成全班都能用的版本，用免费在线数据库那种。同学们都是在微信群里点开链接，用手机投，一人只能投一票，不能刷票，投完能看到各地点的票数统计。我不想花钱，也不想买服务器或域名。你看你怎么搭。

（请根据以上对话，直接给我最终成品。）