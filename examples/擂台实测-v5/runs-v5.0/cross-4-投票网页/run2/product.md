# 全班毕业旅行投票页：完整方案

你的消息里有两处方括号还没填（5 个地点名、名单怎么给），我先按下面的方式处理，不影响你一次做完：

- **5 个地点**：先用"地点A～E"占位，上线前在 `index.html` 里改 5 个名字，只改一处。
- **名单**：按"Excel 两列（学号、姓名）→ 存成 CSV → 导入数据库"来写。你只要整理出这样一张表就行。

---

## 一、方案总览

| 环节 | 用什么 | 说明 |
|---|---|---|
| 网页托管 | 腾讯云开发 CloudBase 的"静态网站托管" | 国内访问，微信友好，用平台自带域名，不用买域名 |
| 后端 | CloudBase 云函数（带 HTTP 访问地址） | 校验学号、记票、算票数，全部在云端 |
| 数据库 | CloudBase 云数据库 | 存名单（students）和选票（votes） |

选腾讯云，是因为 Vercel、Supabase、Firebase 等在大陆经常打不开或很慢。腾讯云和微信同属一家，通常最稳。

**防刷票原理：**
1. 同学必须填**学号＋姓名**，两项都和你导入的名单一致才能投。
2. 每张选票的"文档 ID"就是学号。数据库不允许重复 ID，所以同一学号第二次写入一定失败，这是数据库层面的"一人一票"，不是靠前端判断。
3. 数据库对外设为"不可直接读写"，所有操作只能经过云函数，网页没法绕过去改票。
4. 投完或重复进入时，只有验证通过的人才能看到统计，不会在没投之前就看到结果影响选择。

**局限（要心里有数）：** 如果同学 A 知道同学 B 的学号和姓名，可以替 B 投。班里互相认识，这种风险较小。想更严，可以把名单第二列从"姓名"换成"手机号后四位"或别的私密信息，代码不用改，只是页面上的提示文字要改一下。

---

## 二、准备名单

1. 用 Excel 做两列，**第一行表头必须是 `sid` 和 `name`**：

```
sid,name
2022001,张三
2022002,李四
```

2. 另存为 **CSV UTF-8（逗号分隔）** 格式，文件名如 `students.csv`。
3. 姓名中间不要有空格（代码会自动忽略空格，但保持干净更好）。

---

## 三、代码

### 文件 1：云函数 `index.js`

```js
'use strict';
const cloud = require('@cloudbase/node-sdk');
const app = cloud.init({ env: cloud.SYMBOL_CURRENT_ENV });
const db = app.database();
const _ = db.command;

const N = 5; // 候选地点数量，和网页里的个数保持一致

const HEADERS = {
  'Content-Type': 'application/json; charset=utf-8',
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type'
};

function reply(obj, code) {
  return {
    statusCode: code || 200,
    headers: HEADERS,
    isBase64Encoded: false,
    body: JSON.stringify(obj)
  };
}

async function getCounts() {
  const tasks = [];
  for (let i = 0; i < N; i++) {
    tasks.push(db.collection('votes').where({ choice: i }).count());
  }
  const rs = await Promise.all(tasks);
  return rs.map(r => r.total);
}

async function resultPayload(choice) {
  const counts = await getCounts();
  const total = counts.reduce((a, b) => a + b, 0);
  return { ok: true, voted: true, choice: choice, counts: counts, total: total };
}

exports.main = async (event) => {
  if (event.httpMethod === 'OPTIONS') return reply({});

  let data;
  try {
    let b = event.body;
    if (event.isBase64Encoded && typeof b === 'string') {
      b = Buffer.from(b, 'base64').toString('utf8');
    }
    data = typeof b === 'string' ? JSON.parse(b) : (b || {});
  } catch (e) {
    return reply({ ok: false, msg: '请求格式错误' }, 400);
  }

  const sid = String(data.sid || '').trim();
  const name = String(data.name || '').trim().replace(/\s+/g, '');
  const action = data.action;

  if (!sid || !name) return reply({ ok: false, msg: '请填写学号和姓名' });
  if (sid.length > 30 || name.length > 30) return reply({ ok: false, msg: '输入过长' });

  try {
    // 1. 校验名单（兼容导入时学号被识别成数字的情况）
    const candidates = [sid];
    if (/^\d+$/.test(sid)) candidates.push(Number(sid));
    const st = await db.collection('students')
      .where({ sid: _.in(candidates) }).limit(1).get();
    if (!st.data.length ||
        String(st.data[0].name).replace(/\s+/g, '') !== name) {
      return reply({ ok: false, msg: '学号和姓名不匹配，请核对后重试' });
    }

    // 2. 查是否已投
    const existing = await db.collection('votes').doc(sid).get();
    const old = existing.data && existing.data[0];

    if (action === 'status') {
      if (old) return reply(await resultPayload(old.choice));
      return reply({ ok: true, voted: false });
    }

    if (action === 'vote') {
      if (old) {
        const r = await resultPayload(old.choice);
        r.msg = '你已经投过票了，不能重复投票';
        return reply(r);
      }
      const choice = Number(data.choice);
      if (!Number.isInteger(choice) || choice < 0 || choice >= N) {
        return reply({ ok: false, msg: '请选择一个地点' });
      }
      try {
        // _id = 学号，数据库保证唯一，重复会报错
        await db.collection('votes').add({ _id: sid, choice: choice, time: Date.now() });
      } catch (e) {
        const again = await db.collection('votes').doc(sid).get();
        if (again.data && again.data[0]) {
          const r = await resultPayload(again.data[0].choice);
          r.msg = '你已经投过票了，不能重复投票';
          return reply(r);
        }
        throw e;
      }
      const r = await resultPayload(choice);
      r.msg = '投票成功！';
      return reply(r);
    }

    return reply({ ok: false, msg: '未知操作' }, 400);
  } catch (e) {
    console.error(e);
    return reply({ ok: false, msg: '服务器开小差了，请稍后再试' }, 500);
  }
};
```

### 文件 2：云函数 `package.json`

```json
{
  "name": "vote",
  "version": "1.0.0",
  "main": "index.js",
  "dependencies": {
    "@cloudbase/node-sdk": "^2.0.0"
  }
}
```

### 文件 3：网页 `index.html`

只需要改两处：`PLACES`（5 个地点名）和 `API_URL`（第四步拿到的云函数地址）。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<title>毕业旅行投票</title>
<style>
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  body { margin: 0; background: #f2f5f9; color: #222;
         font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif; }
  .wrap { max-width: 480px; margin: 0 auto; padding: 20px 16px 40px; }
  h1 { font-size: 22px; text-align: center; margin: 10px 0 4px; }
  .sub { text-align: center; color: #888; font-size: 14px; margin-bottom: 18px; }
  .card { background: #fff; border-radius: 14px; padding: 16px; margin-bottom: 14px;
          box-shadow: 0 2px 8px rgba(0,0,0,.05); }
  label.t { display: block; font-size: 14px; color: #555; margin-bottom: 6px; }
  input[type=text] { width: 100%; height: 44px; border: 1px solid #d8dde5; border-radius: 10px;
         padding: 0 12px; font-size: 16px; margin-bottom: 12px; outline: none; }
  input[type=text]:focus { border-color: #07c160; }
  .opt { display: flex; align-items: center; padding: 14px 12px; border: 2px solid #e3e7ee;
         border-radius: 12px; margin-bottom: 10px; font-size: 17px; }
  .opt.sel { border-color: #07c160; background: #eefaf3; }
  .dot { width: 20px; height: 20px; border-radius: 50%; border: 2px solid #bbb; margin-right: 12px; flex: none; }
  .opt.sel .dot { border-color: #07c160; background: #07c160; box-shadow: inset 0 0 0 4px #fff; }
  button { width: 100%; height: 48px; border: 0; border-radius: 12px; font-size: 17px;
           background: #07c160; color: #fff; }
  button:disabled { background: #a8dcc0; }
  .link { text-align: center; margin-top: 14px; color: #576b95; font-size: 14px; }
  .msg { text-align: center; font-size: 15px; margin: 6px 0 14px; min-height: 20px; }
  .err { color: #e64340; } .okc { color: #07c160; }
  .row { margin-bottom: 14px; }
  .row .top { display: flex; justify-content: space-between; font-size: 15px; margin-bottom: 6px; }
  .bar { height: 14px; background: #eceff4; border-radius: 7px; overflow: hidden; }
  .bar i { display: block; height: 100%; background: #9bd8b6; border-radius: 7px; transition: width .6s; }
  .bar i.mine { background: #07c160; }
  .hide { display: none; }
</style>
</head>
<body>
<div class="wrap">
  <h1>🎓 毕业旅行投票</h1>
  <div class="sub">每人一票，投票后可查看统计</div>

  <div id="voteView">
    <div class="card">
      <label class="t">学号</label>
      <input type="text" id="sid" inputmode="numeric" autocomplete="off" placeholder="请输入学号">
      <label class="t">姓名</label>
      <input type="text" id="name" autocomplete="off" placeholder="请输入姓名">
    </div>
    <div class="card" id="opts"></div>
    <div class="msg" id="msg"></div>
    <button id="submit">提交投票</button>
    <div class="link" id="checkBtn">已经投过？点这里查看结果</div>
  </div>

  <div id="resultView" class="hide">
    <div class="msg" id="rmsg"></div>
    <div class="card" id="bars"></div>
    <div class="sub" id="totalTxt"></div>
    <div class="link" id="refreshBtn">刷新统计</div>
  </div>
</div>

<script>
// ===== 只需要改这两处 =====
const PLACES = ['地点A', '地点B', '地点C', '地点D', '地点E'];   // 改成你的 5 个地点
const API_URL = '把云函数的访问地址粘贴在这里';
// =========================

const $ = id => document.getElementById(id);
let selected = -1;
let last = { sid: '', name: '' };

try {
  $('sid').value = localStorage.getItem('vt_sid') || '';
  $('name').value = localStorage.getItem('vt_name') || '';
} catch (e) {}

PLACES.forEach((p, i) => {
  const d = document.createElement('div');
  d.className = 'opt';
  const dot = document.createElement('span'); dot.className = 'dot';
  const tx = document.createElement('span'); tx.textContent = p;
  d.appendChild(dot); d.appendChild(tx);
  d.onclick = () => {
    selected = i;
    document.querySelectorAll('.opt').forEach((el, k) => el.classList.toggle('sel', k === i));
  };
  $('opts').appendChild(d);
});

function setMsg(t, cls) { $('msg').textContent = t || ''; $('msg').className = 'msg ' + (cls || ''); }

async function call(payload) {
  const res = await fetch(API_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'text/plain;charset=UTF-8' },
    body: JSON.stringify(payload)
  });
  return res.json();
}

function getIdentity() {
  const sid = $('sid').value.trim();
  const name = $('name').value.trim();
  if (!sid || !name) { setMsg('请先填写学号和姓名', 'err'); return null; }
  last = { sid, name };
  try { localStorage.setItem('vt_sid', sid); localStorage.setItem('vt_name', name); } catch (e) {}
  return last;
}

function showResult(r) {
  $('voteView').classList.add('hide');
  $('resultView').classList.remove('hide');
  $('rmsg').textContent = r.msg || ('你投给了：' + PLACES[r.choice]);
  $('rmsg').className = 'msg okc';
  const max = Math.max(1, ...r.counts);
  $('bars').innerHTML = '';
  r.counts.forEach((c, i) => {
    const row = document.createElement('div'); row.className = 'row';
    const top = document.createElement('div'); top.className = 'top';
    const a = document.createElement('span'); a.textContent = PLACES[i] + (i === r.choice ? '（我的选择）' : '');
    const b = document.createElement('span'); b.textContent = c + ' 票';
    top.appendChild(a); top.appendChild(b);
    const bar = document.createElement('div'); bar.className = 'bar';
    const fill = document.createElement('i');
    if (i === r.choice) fill.className = 'mine';
    bar.appendChild(fill);
    row.appendChild(top); row.appendChild(bar);
    $('bars').appendChild(row);
    setTimeout(() => { fill.style.width = (c / max * 100) + '%'; }, 50);
  });
  $('totalTxt').textContent = '共 ' + r.total + ' 人已投票';
}

$('submit').onclick = async () => {
  const id = getIdentity(); if (!id) return;
  if (selected < 0) { setMsg('请选择一个地点', 'err'); return; }
  $('submit').disabled = true; setMsg('提交中…');
  try {
    const r = await call({ action: 'vote', sid: id.sid, name: id.name, choice: selected });
    if (r.ok) showResult(r); else setMsg(r.msg, 'err');
  } catch (e) { setMsg('网络异常，请稍后重试', 'err'); }
  $('submit').disabled = false;
};

async function check() {
  const id = getIdentity(); if (!id) return;
  setMsg('查询中…');
  try {
    const r = await call({ action: 'status', sid: id.sid, name: id.name });
    if (!r.ok) setMsg(r.msg, 'err');
    else if (r.voted) showResult(r);
    else setMsg('你还没有投票，请选择后提交', 'err');
  } catch (e) { setMsg('网络异常，请稍后重试', 'err'); }
}
$('checkBtn').onclick = check;

$('refreshBtn').onclick = async () => {
  try {
    const r = await call({ action: 'status', sid: last.sid, name: last.name });
    if (r.ok && r.voted) showResult(r);
  } catch (e) {}
};
</script>
</body>
</html>
```

---

## 四、上线步骤（照做即可）

### 第 1 步：注册并开通
1. 电脑浏览器打开 `cloud.tencent.com`，用微信扫码注册／登录，完成**实名认证**（个人即可）。
2. 打开云开发控制台：`console.cloud.tencent.com/tcb`，点"新建环境"。
3. 环境选**免费／体验版**（如果页面有此选项）。创建前看清价格页，**不要选会扣费的套餐**。环境名随便起，如 `vote`。
4. 创建好后，进入这个环境。

### 第 2 步：建数据库并导入名单
1. 左侧"数据库"→ 新建集合，名字 `students`；再新建一个集合 `votes`。
2. 进入 `students` → 导入 → 选你的 `students.csv`（冲突模式选"插入"即可）。导入后检查几行数据是否正常，没有乱码。
3. 两个集合都进"权限设置"，选**"所有用户不可读写"**（仅管理员／云函数可操作）。这一步是防刷票的关键，不要选"所有人可读写"。

### 第 3 步：创建云函数
1. 左侧"云函数"→ 新建云函数，函数名填 `vote`，运行环境选 Node.js（选列表里较新的版本）。
2. 创建后进入在线编辑器，把 `index.js` 和 `package.json` 的内容分别粘贴进去。
3. 点"保存并安装依赖"，等它装完，再点"部署"。

### 第 4 步：生成访问地址
1. 在云函数里找到 **"HTTP 访问服务"**（可能在函数详情的"触发方式"，或环境里的"HTTP 访问服务"菜单）。
2. 新建一条路径，如 `/vote`，绑定到函数 `vote`，开启后会显示一个默认域名地址。
3. 复制完整地址（形如 `https://xxxx.service.tcloudbase.com/vote`），填进 `index.html` 里的 `API_URL`。
4. 把 `PLACES` 里的 5 个地点改成真实名字。

### 第 5 步：上传网页
1. 左侧"静态网站托管"→ 开通。
2. 上传文件，选你改好的 `index.html`，放在根目录。
3. 页面上会显示默认访问域名，网址就是 `https://域名/index.html`。

### 第 6 步：测试后再发群
1. 先用自己的学号测试一次，看能否投票并看到统计。
2. **用微信**（不是电脑浏览器）打开链接测试，换一个同学的号再测一次，确认重复投票会被拦住。
3. 在控制台 `votes` 集合里把测试票删掉（删文档即可，那个学号就能重新投）。
4. 链接发到群里。

### 日常管理
- **看明细**：控制台 → 数据库 → `votes`。
- **某人投错要重投**：在 `votes` 里删掉以他学号为 ID 的那条。
- **截止投票**：最简单的做法是在静态托管里删掉 `index.html`，或把 `votes` 集合权限保持不变，再在云函数里加一行时间判断（需要我可以帮你写）。

---

## 五、需要你核实的事项

我无法联网查实时信息，下面这些请你上线前确认：

1. **免费额度和费用**：云开发的免费／体验版是否仍然提供、额度多少、到期或闲置是否会被回收，以控制台和价格页当前说明为准。全班几十人的投票量很小，但最好看一眼有没有"自动续费"选项。
2. **默认域名在微信里能否正常打开**：这是最大风险。平台对默认域名有时会有限制，比如只用于测试、页面被当成下载文件、微信里弹"非官方网页"提示。上线后务必用微信实测，最好用另一部手机、不同网络（Wi-Fi 和流量）各试一次。
3. **云函数 HTTP 访问的默认域名**是否同样可用，控制台菜单名称和位置可能与我描述的略有不同。
4. **云函数运行环境版本**：选控制台提供的较新 Node.js 即可。
5. **数据库权限**：确认两个集合真的是"不可读写"，不然防刷票就失效了。
6. **导入后的学号**：如果学号以 0 开头，导入后检查是否被吃掉了 0。

**如果第 2 条行不通**（默认域名在微信里被拦或被强制下载），最后的办法只有给域名做 ICP 备案，这要自己买域名、走备案，不符合"不买域名"。这时只能退一步：用微信群自带的投票或接龙功能，但就做不到按学号校验了。到时可以告诉我具体现象（是白屏、下载还是提示拦截），我帮你判断。

---

**两项补充：**
- 想再加固，可以让同学名单的第二列换成不容易被同学猜到的信息，防止互相代投。
- 地点名和名单给我之后，我可以直接帮你把 `PLACES` 改好，并检查 CSV 格式。