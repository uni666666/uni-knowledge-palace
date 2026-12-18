我这里没法替你注册账号或上线网页，所以下面是完整代码加一份照着点的步骤，一共约 15 分钟，全程免费。代码我没法实际运行测试，所以最后有一步“上线后自测”，请务必做。

## 工作原理
- 票存在 Supabase 的免费数据库里，全班共用。
- 数据库里“姓名”是唯一的，同一个名字投第二次会被数据库拒绝，这就是“一人一票”。
- 同学在下拉框里选自己的名字，所以你需要把班级名单填进代码里。
- 投完才显示各地点票数。你自己想随时看，在链接末尾加 `#result` 即可。

## 第一步：建数据库（Supabase）
1. 打开 supabase.com，用邮箱或 GitHub 注册，点 New project，起名随意，设一个数据库密码，选离中国近的区域（如 Singapore 或 Tokyo），等待创建完成。
2. 左侧点 **SQL Editor**，粘贴下面内容，点 Run：

```sql
create table votes (
  name text primary key,
  choice int not null check (choice between 0 and 4),
  created_at timestamptz default now()
);

alter table votes enable row level security;

create policy "anyone can read" on votes
  for select to anon using (true);

create policy "anyone can insert" on votes
  for insert to anon with check (true);
```

这里只开放了“读”和“新增”，没有开放修改和删除，别人没法改票。如果你的候选地点不是 5 个，把 `between 0 and 4` 改成 `between 0 and (地点数-1)`。

3. 左侧 **Project Settings → API**，复制两样东西：
   - **Project URL**（形如 `https://abcd.supabase.co`）
   - **anon / publishable key**（一长串，公开使用是安全的）

## 第二步：网页代码
保存为 `index.html`，把最上面标注的 4 项改成你们自己的：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>毕业旅行投票</title>
<style>
  * { box-sizing: border-box; }
  body { font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif; background:#f4f6fa; margin:0; padding:16px; }
  .box { max-width:480px; margin:0 auto; background:#fff; border-radius:12px; padding:20px; box-shadow:0 2px 10px rgba(0,0,0,.08); }
  h1 { font-size:21px; text-align:center; margin:4px 0 16px; }
  select { width:100%; padding:12px; border:1px solid #ddd; border-radius:8px; font-size:16px; background:#fff; }
  label.opt { display:block; padding:13px; margin:8px 0; border:1px solid #ddd; border-radius:8px; font-size:16px; }
  label.opt:has(input:checked) { border-color:#3b6cf6; background:#eef3ff; }
  button { width:100%; padding:13px; margin-top:12px; background:#3b6cf6; color:#fff; border:0; border-radius:8px; font-size:17px; }
  button:disabled { background:#aab8e6; }
  #msg { text-align:center; min-height:22px; margin-top:10px; color:#d33; }
  #msg.ok { color:#2a9d4b; }
  .bar-row { margin:12px 0; font-size:15px; }
  .bar { background:#e6ebf5; border-radius:6px; overflow:hidden; height:24px; margin-top:4px; }
  .bar div { background:#3b6cf6; height:100%; color:#fff; font-size:12px; line-height:24px; padding-left:6px; white-space:nowrap; min-width:2px; }
  .hint { color:#888; font-size:13px; text-align:center; }
  .hidden { display:none; }
</style>
</head>
<body>
<div class="box">
  <h1>🎒 毕业旅行去哪儿？</h1>

  <div id="voteArea">
    <select id="name"></select>
    <div id="options" style="margin-top:8px"></div>
    <button id="btn" onclick="submitVote()">提交投票</button>
    <p class="hint">每人只能投一次，请选自己的名字</p>
  </div>

  <div id="msg"></div>

  <div id="resultArea" class="hidden">
    <h2 style="font-size:18px">当前结果（共 <span id="total">0</span> 票）</h2>
    <div id="results"></div>
    <p class="hint">每 10 秒自动刷新</p>
  </div>
</div>

<script>
  // ↓↓↓ 只需要改这 4 项 ↓↓↓
  const SUPABASE_URL = "https://你的项目.supabase.co";
  const SUPABASE_KEY = "把你的 anon / publishable key 粘贴在这里";
  const places = ["三亚", "成都", "厦门", "西安", "青岛"];
  const students = ["张三", "李四", "王五"]; // 换成全班名单，用英文逗号分隔
  // ↑↑↑ 只需要改这 4 项 ↑↑↑

  const API = SUPABASE_URL + "/rest/v1/votes";
  const HEADERS = { apikey: SUPABASE_KEY };
  let votes = [];
  let showResult = location.hash === "#result" || localStorage.getItem("voted") === "1";

  const $ = id => document.getElementById(id);
  function say(text, ok) { $("msg").textContent = text; $("msg").className = ok ? "ok" : ""; }

  async function load() {
    try {
      const res = await fetch(API + "?select=name,choice", { headers: HEADERS });
      if (!res.ok) throw new Error(res.status);
      votes = await res.json();
      renderNames();
      renderResults();
      if (!$("msg").textContent.startsWith("投票成功")) say("");
    } catch (e) {
      say("网络不稳定，加载失败，请刷新重试");
    }
  }

  function renderOptions() {
    $("options").innerHTML = places.map((p, i) =>
      `<label class="opt"><input type="radio" name="place" value="${i}"> ${p}</label>`).join("");
  }

  function renderNames() {
    const done = new Set(votes.map(v => v.name));
    const cur = $("name").value;
    $("name").innerHTML = `<option value="">请选择你的名字</option>` +
      students.map(n => `<option value="${n}" ${done.has(n) ? "disabled" : ""}>${n}${done.has(n) ? "（已投）" : ""}</option>`).join("");
    $("name").value = cur;
  }

  function renderResults() {
    if (!showResult) return;
    $("resultArea").classList.remove("hidden");
    const counts = places.map(() => 0);
    votes.forEach(v => { if (counts[v.choice] !== undefined) counts[v.choice]++; });
    const total = votes.length;
    $("total").textContent = total;
    $("results").innerHTML = places.map((p, i) => {
      const pct = total ? Math.round(counts[i] / total * 100) : 0;
      return `<div class="bar-row">${p}：${counts[i]} 票
        <div class="bar"><div style="width:${pct}%">${pct}%</div></div></div>`;
    }).join("");
  }

  async function submitVote() {
    const name = $("name").value;
    const sel = document.querySelector('input[name="place"]:checked');
    if (!name) return say("请先选择你的名字");
    if (!sel) return say("请选择一个地点");
    $("btn").disabled = true;
    try {
      const res = await fetch(API, {
        method: "POST",
        headers: { ...HEADERS, "Content-Type": "application/json", Prefer: "return=minimal" },
        body: JSON.stringify({ name, choice: Number(sel.value) })
      });
      if (res.status === 409) {
        say("这个名字已经投过票了");
      } else if (!res.ok) {
        say("提交失败，请稍后重试");
      } else {
        localStorage.setItem("voted", "1");
        showResult = true;
        say("投票成功，谢谢！", true);
        $("voteArea").classList.add("hidden");
      }
    } catch (e) {
      say("网络不稳定，提交失败，请重试");
    }
    $("btn").disabled = false;
    load();
  }

  renderOptions();
  load();
  setInterval(load, 10000);
</script>
</body>
</html>
```

## 第三步：免费上线，拿到链接
选一个，都不需要买服务器或域名：
- **Netlify Drop**：打开 app.netlify.com/drop，把 `index.html` 所在的文件夹拖进去，马上生成 `xxx.netlify.app` 链接。注册个账号才能长期保留。
- **Cloudflare Pages** 或 **GitHub Pages**：也免费，但步骤多一点。

## 第四步：发群之前，一定要自测
1. 用自己的手机，**关掉 WiFi 和 VPN，用流量**，在微信里打开链接，投一票，看能不能成功、票数能不能显示。
2. 再用同一个名字投一次，应该显示“已投过”。
3. 测试数据怎么清：Supabase 左侧 **Table Editor → votes**，选中行删除即可。

## 需要提前知道的限制
- **国内访问可能不稳定**：Supabase 和 netlify.app 都在境外，部分地区或网络下可能很慢，甚至打不开。这就是第 1 步自测的原因。如果你的手机流量打不开，就别硬上，改用问卷星或腾讯问卷，那个在微信里最稳。
- **微信可能拦截**：个别境外域名会被微信提示“非官方网页”，同学需要点“继续访问”。
- **防冒名有限**：没有登录，理论上有人可以选别人的名字替他投。班级内部投票一般够用，你可以事后在 Table Editor 里核对。
- **隐私**：拿到密钥的人技术上能读到谁投了什么，普通同学不会去查，但如果很在意匿名，请告诉我，我可以改成只公开票数的版本。

如果你在某一步卡住了（比如 SQL 报错、页面打不开），把报错截图或文字发给我，我帮你排查。