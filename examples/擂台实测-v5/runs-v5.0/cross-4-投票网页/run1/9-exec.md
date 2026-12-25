# 全班毕业旅行投票网页

**你的 5 个地点名没有填进来**（消息里还是"[补充：5 个地点名]"）。我先用 成都、厦门、西安、青岛、大理 占位，第 4 步教你一行改掉。

## 一、我的假设

| 问题 | 我的假设 |
|---|---|
| 怎么防重复投票 | 同学要填姓名。**同一姓名只能投一次，同一台手机也只能投一次**，由后端检查。不用登录。 |
| 防不住什么 | 有人换名字、清浏览器数据再投，就能多投。小班级一般够用。你在后台能看到每个名字投了谁，可以人工核对。 |
| 投完是否立刻显示结果 | 投完立刻显示各地点票数和比例。 |
| 投之前能看结果吗 | 不能，避免跟风。没投票的人只看到投票页。 |
| 谁能看结果 | 已投票的同学能看到汇总票数，但看不到谁投了谁。只有你用密码链接才能看到**每个人的姓名和选择**。 |
| 投完能改票吗 | 不能。投错了你到后台删（见常见问题）。 |
| 投票期限 | 不设，你想结束时删掉网页即可。 |
| 同学人数 | 几十到几百人，远低于免费额度。 |

## 二、用什么服务，为什么

**Cloudflare Workers + D1 数据库**，全程在网页上点鼠标，不用装软件、不用敲命令。

- 免费额度：每天 10 万次请求、10 万次写入，几十人的班级用不完。
- 不用买服务器和域名，会送你一个 `xxx.workers.dev` 的链接。
- D1 是真正的数据库，大家同时投票也不会丢票。
- 只需要一个账号，不用拼多个服务。

⚠️ **重要风险**：`workers.dev` 在中国大陆部分网络下可能很慢或打不开。做完后，**让一位同学用手机流量（不开 VPN）试一下**。如果打不开，告诉我，我再给你换方案，比如国内的云开发，但它们通常要实名认证。

## 三、从头到尾操作

### 第 1 步：注册
1. 电脑浏览器打开 https://dash.cloudflare.com/sign-up
2. 用邮箱注册，去邮箱点验证链接，登录。不需要绑银行卡。

### 第 2 步：建数据库（存票的地方）
1. 左侧菜单找到 **存储和数据库（Storage & Databases）→ D1 SQL 数据库**，点 **创建数据库（Create）**。
2. 名字填 `vote-db`，点创建。
3. 进入这个数据库，点 **控制台（Console）** 标签。
4. 粘贴下面这段，点 **执行（Execute）**：

```sql
CREATE TABLE IF NOT EXISTS votes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  name_key TEXT NOT NULL UNIQUE,
  device_id TEXT NOT NULL UNIQUE,
  choice INTEGER NOT NULL,
  created_at TEXT NOT NULL
);
```

### 第 3 步：建网页程序
1. 左侧菜单进入 **计算（Workers 和 Pages）**，点 **创建（Create）→ 创建 Worker**，选 **Hello World** 模板。
2. 名字填 `class-vote`（会成为链接的一部分，可自取），点 **部署（Deploy）**。
3. 部署后点 **编辑代码（Edit code）**。
4. 把左边文件里原有内容**全部删掉**，粘贴下面第四部分的完整代码。
5. 点右上角 **部署（Deploy）**。

### 第 4 步：改地点和密码
在代码最上面：

```js
const OPTIONS = ["成都", "厦门", "西安", "青岛", "大理"];
```
把引号里的 5 个地点换成你们的（必须正好 5 个，保留引号和逗号）。改完再点一次 Deploy。

### 第 5 步：连接数据库、设置你的查看密码
1. 回到 Worker 页面，进入 **设置（Settings）→ 绑定（Bindings）→ 添加（Add）→ D1 数据库**。
2. **变量名称必须填 `DB`（大写）**，数据库选 `vote-db`，保存。
3. 在 **设置 → 变量和机密（Variables and Secrets）→ 添加**：
   - 类型选 **机密（Secret）**
   - 名称填 `ADMIN_KEY`
   - 值填你自己设的密码（比如 `banzhang2026x`，用英文数字，别告诉同学）
4. 保存并部署。

### 第 6 步：拿链接
- Worker 概览页顶部有链接，形如 `https://class-vote.你的子域名.workers.dev`，这就是**发群里的链接**。
- **你自己的查看链接**：在后面加 `/admin?key=你的密码`，例如 `https://class-vote.xxx.workers.dev/admin?key=banzhang2026x`。只自己收藏，别发群。

> 各步骤的菜单名称可能与界面略有出入，按意思找即可。

## 四、完整代码（整段粘贴）

```js
// ====== 只需要改这里 ======
const TITLE = "毕业旅行目的地投票";
const OPTIONS = ["成都", "厦门", "西安", "青岛", "大理"];
// ==========================

const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { "content-type": "application/json;charset=UTF-8", "cache-control": "no-store" },
  });

const esc = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    try {
      if (url.pathname === "/api/vote" && request.method === "POST") return await vote(request, env);
      if (url.pathname === "/api/results") return json(await getResults(env, url.searchParams.get("device")));
      if (url.pathname === "/admin") return await admin(url, env);
      return new Response(page(), { headers: { "content-type": "text/html;charset=UTF-8" } });
    } catch (e) {
      return json({ error: "服务器出错了，请稍后再试" }, 500);
    }
  },
};

async function getResults(env, device) {
  if (!device) return { voted: false };
  const me = await env.DB.prepare("SELECT choice FROM votes WHERE device_id = ?").bind(device).first();
  if (!me) return { voted: false };
  const rows = await env.DB.prepare("SELECT choice, COUNT(*) AS c FROM votes GROUP BY choice").all();
  const counts = OPTIONS.map(() => 0);
  for (const r of rows.results) if (r.choice >= 0 && r.choice < counts.length) counts[r.choice] = r.c;
  return { voted: true, mine: me.choice, counts };
}

async function vote(request, env) {
  let body;
  try { body = await request.json(); } catch { return json({ error: "请求格式不对" }, 400); }
  const name = String(body.name || "").trim();
  const choice = body.choice;
  const device = String(body.device || "");
  if (name.length < 1 || name.length > 20) return json({ error: "请填写姓名（1~20 个字）" }, 400);
  if (!Number.isInteger(choice) || choice < 0 || choice >= OPTIONS.length) return json({ error: "请选择一个地点" }, 400);
  if (device.length < 8 || device.length > 80) return json({ error: "设备信息异常，请刷新重试" }, 400);

  const nameKey = name.replace(/\s+/g, "").toLowerCase();
  try {
    await env.DB.prepare(
      "INSERT INTO votes (name, name_key, device_id, choice, created_at) VALUES (?, ?, ?, ?, ?)"
    ).bind(name, nameKey, device, choice, new Date().toISOString()).run();
  } catch (e) {
    return json({ error: "这个姓名或这台手机已经投过票了" }, 409);
  }
  return json(await getResults(env, device));
}

async function admin(url, env) {
  const key = url.searchParams.get("key") || "";
  if (!env.ADMIN_KEY || key !== env.ADMIN_KEY) {
    return new Response("无权访问", { status: 403, headers: { "content-type": "text/plain;charset=UTF-8" } });
  }
  const sum = await env.DB.prepare("SELECT choice, COUNT(*) AS c FROM votes GROUP BY choice").all();
  const counts = OPTIONS.map(() => 0);
  for (const r of sum.results) if (r.choice >= 0 && r.choice < counts.length) counts[r.choice] = r.c;
  const total = counts.reduce((a, b) => a + b, 0);
  const list = await env.DB.prepare("SELECT name, choice, created_at FROM votes ORDER BY id").all();

  const sumRows = OPTIONS.map((o, i) => `<tr><td>${esc(o)}</td><td><b>${counts[i]}</b></td></tr>`).join("");
  const listRows = list.results
    .map((r, i) => `<tr><td>${i + 1}</td><td>${esc(r.name)}</td><td>${esc(OPTIONS[r.choice] || "?")}</td><td>${esc(r.created_at.slice(0, 16).replace("T", " "))}</td></tr>`)
    .join("");

  const html = `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>后台</title>
<style>body{font-family:sans-serif;max-width:640px;margin:20px auto;padding:0 12px}
table{border-collapse:collapse;width:100%;margin-bottom:24px}td,th{border:1px solid #ccc;padding:6px 8px;text-align:left}
th{background:#f3f3f3}</style></head><body>
<h2>${esc(TITLE)} · 后台</h2><p>总票数：<b>${total}</b>（刷新页面可更新）</p>
<table><tr><th>地点</th><th>票数</th></tr>${sumRows}</table>
<h3>投票明细</h3>
<table><tr><th>#</th><th>姓名</th><th>选择</th><th>时间(UTC)</th></tr>${listRows}</table>
</body></html>`;
  return new Response(html, { headers: { "content-type": "text/html;charset=UTF-8", "cache-control": "no-store" } });
}

function page() {
  return `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(TITLE)}</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#f4f6fb;color:#222}
.wrap{max-width:480px;margin:0 auto;padding:20px 16px 40px}
h1{font-size:22px;text-align:center;margin:12px 0 4px}
.sub{text-align:center;color:#666;font-size:14px;margin-bottom:18px}
input[type=text]{width:100%;padding:12px;font-size:16px;border:1px solid #ccd;border-radius:10px;margin-bottom:14px}
.opt{display:block;background:#fff;border:2px solid #e1e5ee;border-radius:12px;padding:14px;margin-bottom:10px;font-size:17px}
.opt.sel{border-color:#3b82f6;background:#eef5ff}
.opt input{margin-right:10px;transform:scale(1.2)}
button{width:100%;padding:14px;font-size:18px;border:0;border-radius:12px;background:#3b82f6;color:#fff;margin-top:6px}
button:disabled{background:#9bb9ea}
.msg{color:#d33;text-align:center;min-height:22px;margin-top:10px;font-size:14px}
.bar{background:#e6eaf3;border-radius:8px;height:26px;overflow:hidden;margin:4px 0 14px}
.fill{background:#3b82f6;height:100%;min-width:2px;transition:width .5s}
.row{display:flex;justify-content:space-between;font-size:16px}
.mine{color:#3b82f6;font-size:13px}
.thanks{text-align:center;font-size:16px;margin-bottom:16px}
</style></head><body><div class="wrap">
<h1>${esc(TITLE)}</h1>
<div class="sub">每人一票，投完可查看当前结果</div>
<div id="app">加载中…</div>
</div>
<script>
var OPTIONS = ${JSON.stringify(OPTIONS)};
var dev = localStorage.getItem("vote_device");
if (!dev) {
  dev = (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : (String(Math.random()).slice(2) + String(Date.now()));
  localStorage.setItem("vote_device", dev);
}
var app = document.getElementById("app");
var chosen = -1;

function showForm() {
  var h = '<input type="text" id="name" maxlength="20" placeholder="请输入你的姓名">';
  for (var i = 0; i < OPTIONS.length; i++) {
    h += '<label class="opt" id="o' + i + '"><input type="radio" name="c" value="' + i + '">' + OPTIONS[i] + '</label>';
  }
  h += '<button id="btn">提交投票</button><div class="msg" id="msg"></div>';
  app.innerHTML = h;
  var radios = document.querySelectorAll('input[name=c]');
  for (var j = 0; j < radios.length; j++) {
    radios[j].addEventListener("change", function () {
      chosen = parseInt(this.value, 10);
      for (var k = 0; k < OPTIONS.length; k++) {
        document.getElementById("o" + k).className = "opt" + (k === chosen ? " sel" : "");
      }
    });
  }
  document.getElementById("btn").addEventListener("click", submit);
}

function showResults(d) {
  var total = 0, i;
  for (i = 0; i < d.counts.length; i++) total += d.counts[i];
  var h = '<div class="thanks">✅ 你已投票，当前共 <b>' + total + '</b> 人参与</div>';
  for (i = 0; i < OPTIONS.length; i++) {
    var pct = total ? Math.round(d.counts[i] * 100 / total) : 0;
    h += '<div class="row"><span>' + OPTIONS[i] + (i === d.mine ? ' <span class="mine">（你投的）</span>' : '') +
         '</span><span>' + d.counts[i] + ' 票 · ' + pct + '%</span></div>' +
         '<div class="bar"><div class="fill" style="width:' + pct + '%"></div></div>';
  }
  h += '<div class="sub">刷新页面可查看最新结果</div>';
  app.innerHTML = h;
}

function submit() {
  var name = document.getElementById("name").value.trim();
  var msg = document.getElementById("msg");
  var btn = document.getElementById("btn");
  if (!name) { msg.textContent = "请先填写姓名"; return; }
  if (chosen < 0) { msg.textContent = "请选择一个地点"; return; }
  msg.textContent = "";
  btn.disabled = true; btn.textContent = "提交中…";
  fetch("/api/vote", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ name: name, choice: chosen, device: dev })
  }).then(function (r) { return r.json(); }).then(function (d) {
    if (d.error) { msg.textContent = d.error; btn.disabled = false; btn.textContent = "提交投票"; return; }
    showResults(d);
  }).catch(function () {
    msg.textContent = "网络不好，请重试"; btn.disabled = false; btn.textContent = "提交投票";
  });
}

fetch("/api/results?device=" + encodeURIComponent(dev))
  .then(function (r) { return r.json(); })
  .then(function (d) { if (d.voted) showResults(d); else showForm(); })
  .catch(function () { app.innerHTML = '<div class="msg">加载失败，请刷新重试</div>'; });
</script></body></html>`;
}
```

## 五、上线后怎么用

1. **先自己测**：手机打开链接，投一票，看结果是否显示。
2. 再用你的后台链接 `/admin?key=密码`，确认能看到刚才那一票。
3. **删掉测试票**：D1 控制台执行 `DELETE FROM votes;`，这会清空所有票，正式发布前再做一次。
4. 把链接发群里，让同学用手机点开投票。
5. 随时打开后台链接看票数和每个人的选择，刷新即更新。

## 六、常见问题

- **有人投错想改**：D1 控制台执行 `DELETE FROM votes WHERE name = '张三';`，他就能重投。
- **同学打不开**：多半是网络问题（见第二部分的风险），换流量或 Wi-Fi 试试，或告诉我，我给你换方案。
- **提示"已经投过票了"**：同名或同一台手机已投过。如果是两个同学重名，让其中一个加上后缀，比如"李明2"。
- **想结束投票**：在 Worker 页面删除这个 Worker，或在后台截图保存结果后删库。

如果你把 5 个地点名发给我，我可以直接替你改好代码再发一遍。