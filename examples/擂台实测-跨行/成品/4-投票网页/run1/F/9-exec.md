# 结论与最需注意的 3 件事

**结论：** 我是纯聊天窗口，没有工具，不能替你建文件或运行代码，所以下面的代码和命令**全都没跑过**，没有任何「通过」。做法是 Node.js 自带模块，不装第三方包，用 SQLite 单文件存数据。投票页在你自己的电脑上运行，免费，不买服务器和域名。你按顺序粘贴命令，再把 `npm.cmd test` 的输出发给我，我帮你判断。

**最需注意的 3 件事：**

1. **微信能不能打开，我没法确认。**
   - 你的电脑必须开着、服务不能停。
   - 办法 A：同一 Wi‑Fi 下用 `http://电脑IPv4:3000`，待真机验证。
   - 办法 B：Cloudflare 免费临时隧道（`trycloudflare.com`），该域名会不会被微信拦截，未核实，待真机验证。
2. **素材没给，用的是占位。** 40 人、7 天后截止、5 个「地点N（占位）」，界面会标「占位」，预算和交通我没编。发码之前先改 `config.json`（见下）。
3. **匿名有边界。**
   - 票表只有「随机票号、地点」，不存码和时间戳。
   - 但 `data\codes.csv` 是「姓名→邀请码」对照表，用来分发，分发完请自行保管或删除。
   - 持有它和数据库的人只能知道谁投过，不能知道投给谁。
   - 人很少且实时显示票数时，有人盯着数字变化可能推测出某人的选择。想避免就把 `resultsMode` 改成 `afterClose`。

# 文件位置

根目录 `C:\Users\47441\AppData\Local\Temp\exp-empty\`（Temp 可能被系统清理，正式使用建议换个固定目录）：

```
package.json
config.json          ← npm.cmd run init 生成，可改的设置都在这里
roster.txt           ← 可选，每行一个姓名；没有就按人数生成「同学01…」
src\app.js           ← 服务、原子核销、计票
src\cli.js           ← init / codes / wipe
public\index.html    ← 手机页
tests\vote.test.js   ← 一条命令测试
data\                ← 运行后生成：votes.db、trial.db、codes.csv
```

# 第 1 步：安装（PowerShell）

```powershell
winget install OpenJS.NodeJS.LTS
```

装完**关闭并重开** PowerShell，然后：

```powershell
cd C:\Users\47441\AppData\Local\Temp\exp-empty
node -v
```

版本需要 22.13 或更高，这是我的记忆，未核实。下面一律用 `npm.cmd`，避免 PowerShell 脚本策略拦截。

# 第 2 步：建文件（分三段粘贴到 PowerShell）

**段 A：写入函数和 package.json**

```powershell
function W($p,$t){$f=Join-Path (Get-Location) $p;New-Item -ItemType Directory -Force (Split-Path $f) | Out-Null;[IO.File]::WriteAllText($f,$t,(New-Object Text.UTF8Encoding $false))}

W 'package.json' @'
{
  "name": "class-vote",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "init": "node src/cli.js init",
    "codes": "node src/cli.js codes",
    "start": "node src/app.js",
    "test": "node --test tests/vote.test.js",
    "wipe": "node src/cli.js wipe",
    "wipe:trial": "node src/cli.js wipe-trial"
  }
}
'@
```

**段 B：服务端和命令行**

```powershell
W 'src\app.js' @'
'use strict';
const http = require('node:http'), fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const { DatabaseSync } = require('node:sqlite');
const ROOT = path.join(__dirname, '..');
const DATA = path.join(ROOT, 'data');

const norm = c => String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
const hashCode = (salt, c) => crypto.createHash('sha256').update(salt + ':' + norm(c)).digest('hex');
const dbFile = cfg => path.join(DATA, cfg.trial ? 'trial.db' : 'votes.db');
// 到点自动关闭：每次请求都比较当前时间；截止时间无法解析时按“已关闭”处理
const isClosed = (cfg, now = Date.now()) => !(now < Date.parse(cfg.deadline));

function openDb(file) {
  const db = new DatabaseSync(file);
  // 匿名分离：codes 只存码的哈希和是否已用；votes 只存随机票号和地点，没有码、没有时间戳
  db.exec(`CREATE TABLE IF NOT EXISTS codes(hash TEXT PRIMARY KEY, used INTEGER NOT NULL DEFAULT 0 CHECK(used IN (0,1)));
           CREATE TABLE IF NOT EXISTS votes(vote_id TEXT PRIMARY KEY, place_id INTEGER NOT NULL) WITHOUT ROWID;`);
  return db;
}

function issueCodes(db, cfg, codes) {
  const st = db.prepare('INSERT INTO codes(hash,used) VALUES(?,0)');
  db.exec('BEGIN');
  try { for (const c of codes) st.run(hashCode(cfg.salt, c)); db.exec('COMMIT'); }
  catch (e) { db.exec('ROLLBACK'); throw e; }
}

// 原子核销：扣码和记票在同一个事务里，要么都成、要么都不成
function castVote(db, cfg, code, placeId, now = Date.now()) {
  if (!cfg.places.some(p => p.id === placeId)) return { ok: false, error: 'bad_place' };
  db.exec('BEGIN IMMEDIATE');
  try {
    if (isClosed(cfg, now)) { db.exec('ROLLBACK'); return { ok: false, error: 'closed' }; }
    const r = db.prepare('UPDATE codes SET used=1 WHERE hash=? AND used=0').run(hashCode(cfg.salt, code));
    if (r.changes !== 1) { db.exec('ROLLBACK'); return { ok: false, error: 'invalid_or_used' }; }
    db.prepare('INSERT INTO votes(vote_id,place_id) VALUES(?,?)').run(crypto.randomUUID(), placeId);
    db.exec('COMMIT');
    return { ok: true };
  } catch (e) {
    try { db.exec('ROLLBACK'); } catch (_) {}
    return { ok: false, error: 'server' };
  }
}

// 相对多数：得票最多者胜，平票全部并列返回，不抽签
function tally(db, cfg) {
  const rows = db.prepare('SELECT place_id p, COUNT(*) n FROM votes GROUP BY place_id').all();
  const m = Object.fromEntries(rows.map(r => [r.p, Number(r.n)]));
  const counts = cfg.places.map(p => ({ id: p.id, name: p.name, votes: m[p.id] || 0 }));
  const max = Math.max(0, ...counts.map(c => c.votes));
  return { counts, total: counts.reduce((a, c) => a + c.votes, 0), winners: max > 0 ? counts.filter(c => c.votes === max).map(c => c.id) : [] };
}

function reconcile(db) {
  const issued = Number(db.prepare('SELECT COUNT(*) n FROM codes').get().n);
  const used = Number(db.prepare('SELECT COUNT(*) n FROM codes WHERE used=1').get().n);
  const votes = Number(db.prepare('SELECT COUNT(*) n FROM votes').get().n);
  return { issued, used, votes, ok: issued >= used && used === votes };
}

const MSG = { closed: [409, '投票已截止'], invalid_or_used: [403, '邀请码无效或已使用'], bad_place: [400, '请选择有效的地点'], server: [500, '服务出错，请稍后再试'] };

function createServer({ db, cfg }) {
  const html = fs.readFileSync(path.join(ROOT, 'public', 'index.html'));
  const send = (res, s, o) => { res.writeHead(s, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }); res.end(JSON.stringify(o)); };
  const body = req => new Promise((ok, no) => {
    let d = '';
    req.on('data', c => { d += c; if (d.length > 2048) { no(new Error('big')); req.destroy(); } });
    req.on('end', () => { try { ok(d ? JSON.parse(d) : {}); } catch (e) { no(e); } });
    req.on('error', no);
  });
  return http.createServer(async (req, res) => {
    try {
      const u = req.url.split('?')[0];
      if (req.method === 'GET' && (u === '/' || u === '/index.html')) {
        res.writeHead(200, { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' });
        return res.end(html);
      }
      if (req.method === 'GET' && u === '/api/config') {
        return send(res, 200, { places: cfg.places, deadline: cfg.deadline, closed: isClosed(cfg), placeholder: !!cfg.placeholder, trial: !!cfg.trial, resultsMode: cfg.resultsMode });
      }
      if (req.method === 'GET' && u === '/api/admin/reconcile') {
        if (req.headers['x-admin-token'] !== cfg.adminToken) return send(res, 401, {});
        return send(res, 200, reconcile(db));
      }
      if (req.method === 'POST' && u === '/api/vote') {
        const b = await body(req);
        const r = castVote(db, cfg, b.code, Number(b.placeId));
        if (r.ok) return send(res, 200, { ok: true });
        const [s, message] = MSG[r.error];
        return send(res, s, { ok: false, message });
      }
      if (req.method === 'POST' && u === '/api/results') {
        const b = await body(req);
        const closed = isClosed(cfg);
        const row = db.prepare('SELECT used FROM codes WHERE hash=?').get(hashCode(cfg.salt, b.code));
        const used = !!(row && Number(row.used) === 1);
        // 配置项 resultsMode：afterVote=投完即可看；afterClose=截止后才显示
        const allowed = closed || (cfg.resultsMode === 'afterVote' && used);
        if (!allowed) return send(res, 403, { message: cfg.resultsMode === 'afterClose' ? '结果将在截止后公布' : '投票后才能查看结果' });
        return send(res, 200, { closed, ...tally(db, cfg) });
      }
      send(res, 404, {});
    } catch (e) { send(res, 400, { message: '请求无效' }); }
  });
}

module.exports = { openDb, issueCodes, castVote, tally, reconcile, createServer, hashCode, dbFile, isClosed, DATA, ROOT };

if (require.main === module) {
  const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'config.json'), 'utf8'));
  fs.mkdirSync(DATA, { recursive: true });
  const db = openDb(dbFile(cfg));
  const port = cfg.port || 3000;
  createServer({ db, cfg }).listen(port, '0.0.0.0', () => {
    console.log(`已启动 http://localhost:${port}  模式：${cfg.trial ? '试运行' : '正式'}  截止：${cfg.deadline}`);
    console.log('修改 config.json 后需 Ctrl+C 停止再重新 npm.cmd start');
  });
}
'@

W 'src\cli.js' @'
'use strict';
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const { openDb, issueCodes, dbFile, DATA, ROOT } = require('./app');
const cfgPath = path.join(ROOT, 'config.json');
const loadCfg = () => JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
const hex = n => crypto.randomBytes(n).toString('hex');

function init() {
  if (fs.existsSync(cfgPath)) return console.log('config.json 已存在，未覆盖');
  const cfg = {
    voters: 40,                                   // 占位：人数
    deadline: new Date(Date.now() + 7 * 864e5).toISOString(), // 占位：7 天后（可写成 2026-12-30T20:00:00+08:00）
    placeholder: true,                            // 占位：真实素材填好后改 false
    resultsMode: 'afterVote',                     // afterVote=投完可看；afterClose=截止后才显示
    trial: false,                                 // true=试运行（测试码、独立库）
    port: 3000,
    salt: hex(16), adminToken: hex(16),
    places: [1, 2, 3, 4, 5].map(id => ({ id, name: '地点' + id, desc: '占位描述，请替换为真实介绍' }))
  };
  fs.writeFileSync(cfgPath, JSON.stringify(cfg, null, 2), 'utf8');
  console.log('已生成 config.json，请先编辑再发码');
}

function codes() {
  const cfg = loadCfg();
  fs.mkdirSync(DATA, { recursive: true });
  const db = openDb(dbFile(cfg));
  if (Number(db.prepare('SELECT COUNT(*) n FROM codes').get().n) > 0) {
    console.log('已经发过码。如需重来，先停止服务，再运行 npm.cmd run wipe（或 wipe:trial）'); process.exit(1);
  }
  let rows;
  if (cfg.trial) {
    rows = Array.from({ length: 10 }, (_, i) => ['测试' + (i + 1), 'TEST-' + String(i + 1).padStart(4, '0')]);
  } else {
    const rp = path.join(ROOT, 'roster.txt');
    const names = fs.existsSync(rp)
      ? fs.readFileSync(rp, 'utf8').split(/\r?\n/).map(s => s.trim().replace(/[,"]/g, '')).filter(Boolean)
      : Array.from({ length: cfg.voters }, (_, i) => '同学' + String(i + 1).padStart(2, '0'));
    const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', seen = new Set();
    rows = names.map(n => {
      let c; do { c = Array.from({ length: 8 }, () => A[crypto.randomInt(A.length)]).join(''); } while (seen.has(c));
      seen.add(c); return [n, c.slice(0, 4) + '-' + c.slice(4)];
    });
  }
  issueCodes(db, cfg, rows.map(r => r[1]));
  const out = path.join(DATA, cfg.trial ? 'codes-trial.csv' : 'codes.csv');
  fs.writeFileSync(out, '\uFEFF姓名,邀请码\n' + rows.map(r => r.join(',')).join('\n') + '\n', 'utf8');
  console.log(`已发 ${rows.length} 个码 → ${out}（此文件含姓名与码的对应，请私下保管）`);
}

function rm(targets) {
  try { for (const t of targets) fs.rmSync(t, { recursive: true, force: true }); console.log('已清除'); }
  catch (e) { console.log('清除失败：请先关闭正在运行的服务（Ctrl+C）再试。', e.code); process.exit(1); }
}

const cmd = process.argv[2];
if (cmd === 'init') init();
else if (cmd === 'codes') codes();
else if (cmd === 'wipe') rm([DATA]);                                   // 一键清除全部数据
else if (cmd === 'wipe-trial') rm(['trial.db', 'codes-trial.csv'].map(f => path.join(DATA, f)));
else console.log('用法：init | codes | wipe | wipe-trial');
'@
```

**段 C：手机页和测试**

```powershell
W 'public\index.html' @'
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>班级投票</title>
<style>
*{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0;padding:16px;font:16px/1.5 system-ui,-apple-system,"Microsoft YaHei",sans-serif;color:#222;background:#f6f7f9;overflow-x:hidden}
main{max-width:480px;margin:0 auto;overflow-wrap:anywhere}
h1{font-size:20px;margin:0 0 4px}
.tag{display:inline-block;background:#fff3cd;color:#7a5b00;border-radius:4px;padding:0 6px;margin:0 6px 0 0;font-size:13px}
.muted{color:#666;font-size:14px}
input,button{font:inherit;width:100%;border-radius:8px}
input{min-height:48px;padding:0 12px;border:1px solid #bbb;margin:8px 0;text-transform:uppercase}
button{min-height:48px;border:1px solid #ccc;background:#fff;padding:8px 12px;text-align:left;margin:6px 0}
button.sel{border-color:#07c160;background:#e8f8ef}
#go{background:#07c160;color:#fff;border:0;text-align:center;font-weight:600;min-height:48px}
#go:disabled{opacity:.6}
#msg{color:#c0392b;min-height:24px}
.row{margin:10px 0}
.bar{height:10px;background:#e3e3e3;border-radius:5px;overflow:hidden}
.bar i{display:block;height:100%;background:#07c160}
</style>
</head>
<body>
<main>
  <h1>班级投票</h1>
  <div id="tags"></div>
  <p class="muted" id="dl"></p>
  <section id="form">
    <input id="code" placeholder="输入邀请码" autocomplete="off" autocapitalize="characters">
    <div id="places"></div>
    <p id="msg"></p>
    <button id="go" type="button">提交投票</button>
  </section>
  <section id="done" hidden><h2>已收到</h2><p class="muted">每个邀请码只能投一票。</p></section>
  <section id="res"></section>
</main>
<script>
const $ = s => document.querySelector(s);
async function api(u, b) {
  const r = await fetch(u, b ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(b) } : {});
  let j = {}; try { j = await r.json(); } catch (e) {}
  return { s: r.status, j };
}
function el(t, c, x) { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
function msg(t) { $('#msg').textContent = t; }
let cfg, sel = null;

function renderPlaces() {
  const box = $('#places'); box.textContent = '';
  cfg.places.forEach(p => {
    const b = el('button', 'opt'); b.type = 'button';
    if (cfg.placeholder) b.appendChild(el('span', 'tag', '占位'));
    b.appendChild(el('strong', null, p.name));
    b.appendChild(el('div', 'muted', p.desc));
    b.onclick = () => { sel = p.id; [...box.children].forEach(c => c.classList.remove('sel')); b.classList.add('sel'); };
    box.appendChild(b);
  });
}

async function showResults(code) {
  const r = await api('/api/results', { code }), box = $('#res'); box.textContent = '';
  if (r.s !== 200) { box.appendChild(el('p', 'muted', r.j.message || '')); return false; }
  const d = r.j, max = Math.max(1, ...d.counts.map(c => c.votes));
  box.appendChild(el('h3', null, d.closed ? '最终结果' : '当前票数（未截止）'));
  d.counts.forEach(c => {
    const row = el('div', 'row');
    const tie = d.winners.includes(c.id) ? (d.winners.length > 1 ? '（并列领先）' : '（领先）') : '';
    row.appendChild(el('div', null, c.name + '：' + c.votes + ' 票' + tie));
    const bar = el('div', 'bar'), i = el('i'); i.style.width = (c.votes / max * 100) + '%';
    bar.appendChild(i); row.appendChild(bar); box.appendChild(row);
  });
  return true;
}

async function init() {
  cfg = (await api('/api/config')).j;
  if (cfg.placeholder) $('#tags').appendChild(el('span', 'tag', '占位'));
  if (cfg.trial) $('#tags').appendChild(el('span', 'tag', '试运行'));
  $('#dl').textContent = '截止：' + new Date(cfg.deadline).toLocaleString('zh-CN') + (cfg.placeholder ? '（占位）' : '');
  renderPlaces();
  const saved = localStorage.getItem('code') || '';
  if (cfg.closed) { $('#form').hidden = true; msg(''); $('#res').appendChild(el('p', 'muted', '投票已截止')); await showResults(saved); return; }
  if (saved && await showResults(saved)) { $('#form').hidden = true; $('#done').hidden = false; }
}

$('#go').onclick = async () => {
  const code = $('#code').value.trim();
  if (!code) return msg('请输入邀请码');
  if (!sel) return msg('请选择一个地点');
  $('#go').disabled = true; msg('');
  const r = await api('/api/vote', { code, placeId: sel });
  $('#go').disabled = false;
  if (r.s === 200) { localStorage.setItem('code', code); $('#form').hidden = true; $('#done').hidden = false; await showResults(code); }
  else msg(r.j.message || '提交失败，请重试');
};
init();
</script>
</body>
</html>
'@

W 'tests\vote.test.js' @'
'use strict';
const test = require('node:test'), assert = require('node:assert/strict');
const fs = require('node:fs'), os = require('node:os'), path = require('node:path');
const { openDb, issueCodes, createServer, ROOT } = require('../src/app');

function setup(n = 10) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'vote-'));
  const cfg = { salt: 's', adminToken: 'tok', deadline: new Date(Date.now() + 864e5).toISOString(), resultsMode: 'afterVote', placeholder: true, trial: false,
    places: [1, 2, 3, 4, 5].map(id => ({ id, name: 'P' + id, desc: '' })) };
  const db = openDb(path.join(dir, 't.db'));
  const codes = Array.from({ length: n }, (_, i) => 'CODE-' + String(i).padStart(4, '0'));
  issueCodes(db, cfg, codes);
  const srv = createServer({ db, cfg });
  return new Promise(ok => srv.listen(0, '127.0.0.1', () => {
    const base = 'http://127.0.0.1:' + srv.address().port;
    ok({ db, cfg, codes, base, close() { srv.close(); srv.closeAllConnections && srv.closeAllConnections(); db.close(); fs.rmSync(dir, { recursive: true, force: true }); } });
  }));
}
const post = (base, p, b) => fetch(base + p, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(b) });
const count = (db, sql) => Number(db.prepare(sql).get().n);

test('同码并发 50 次只成功 1 次', async () => {
  const t = await setup();
  try {
    const rs = await Promise.all(Array.from({ length: 50 }, () => post(t.base, '/api/vote', { code: t.codes[0], placeId: 1 })));
    assert.equal(rs.filter(r => r.status === 200).length, 1);
    assert.equal(count(t.db, 'SELECT COUNT(*) n FROM votes'), 1);
    assert.equal(count(t.db, 'SELECT COUNT(*) n FROM codes WHERE used=1'), 1);
  } finally { t.close(); }
});

test('截止后拒收，且不扣码', async () => {
  const t = await setup();
  try {
    t.cfg.deadline = new Date(Date.now() - 1000).toISOString();
    const r = await post(t.base, '/api/vote', { code: t.codes[1], placeId: 2 });
    assert.equal(r.status, 409);
    assert.equal(count(t.db, 'SELECT COUNT(*) n FROM votes'), 0);
    assert.equal(count(t.db, 'SELECT COUNT(*) n FROM codes WHERE used=1'), 0);
  } finally { t.close(); }
});

test('对账：已发 >= 已用 = 票数', async () => {
  const t = await setup(10);
  try {
    for (let i = 0; i < 4; i++) assert.equal((await post(t.base, '/api/vote', { code: t.codes[i], placeId: 1 + (i % 5) })).status, 200);
    await post(t.base, '/api/vote', { code: 'WRONG-CODE', placeId: 1 });
    const j = await (await fetch(t.base + '/api/admin/reconcile', { headers: { 'x-admin-token': 'tok' } })).json();
    assert.deepEqual(j, { issued: 10, used: 4, votes: 4, ok: true });
  } finally { t.close(); }
});

test('匿名：票表无码、无时间戳', async () => {
  const t = await setup();
  try {
    const cols = tb => t.db.prepare(`PRAGMA table_info(${tb})`).all().map(c => c.name);
    assert.deepEqual(cols('votes'), ['vote_id', 'place_id']);
    assert.deepEqual(cols('codes'), ['hash', 'used']);
  } finally { t.close(); }
});

test('平票并列；查看结果的权限', async () => {
  const t = await setup();
  try {
    assert.equal((await post(t.base, '/api/results', { code: t.codes[9] })).status, 403); // 未投不能看
    for (const [i, p] of [[0, 1], [1, 1], [2, 2], [3, 2]]) await post(t.base, '/api/vote', { code: t.codes[i], placeId: p });
    const d = await (await post(t.base, '/api/results', { code: t.codes[0] })).json();
    assert.deepEqual(d.winners, [1, 2]);
    t.cfg.resultsMode = 'afterClose';
    assert.equal((await post(t.base, '/api/results', { code: t.codes[0] })).status, 403); // 截止前不显示
    t.cfg.deadline = new Date(Date.now() - 1000).toISOString();
    assert.equal((await post(t.base, '/api/results', { code: t.codes[0] })).status, 200); // 截止后显示
  } finally { t.close(); }
});

test('静态检查（仅查源码，不等于真机排版通过）', () => {
  const h = fs.readFileSync(path.join(ROOT, 'public', 'index.html'), 'utf8');
  assert.match(h, /name="viewport"/);
  assert.ok(h.includes('已收到'));
  const m = [...h.matchAll(/min-height:\s*(\d+)px/g)].map(x => +x[1]);
  assert.ok(m.length > 0 && m.every(v => v >= 44));
});
'@
```

# 第 3 步：生成配置、发码、测试、启动

```powershell
npm.cmd run init          # 生成 config.json
notepad config.json       # 改：voters、deadline、places 的 name/desc；真实素材填好后 placeholder 改 false
npm.cmd test              # 验收 1、2 都在这一条命令里
npm.cmd run codes         # 生成 data\codes.csv（姓名 + 邀请码，用来分发）
npm.cmd start             # 启动，看到“已启动”后用手机访问
```

**让手机访问（二选一）：**

```powershell
ipconfig                                       # 找 IPv4，例如 192.168.1.5；手机同 Wi‑Fi 打开 http://192.168.1.5:3000
winget install Cloudflare.cloudflared           # 包名未核实；再另开一个 PowerShell：
cloudflared tunnel --url http://localhost:3000  # 会打印一个 https://xxxx.trycloudflare.com，发到微信里
```

Windows 防火墙弹窗时选「允许」（专用网络），待真机验证。

**试运行模式：**

1. 在 `config.json` 里把 `"trial"` 改成 `true`。
2. 运行 `npm.cmd run codes`，得到测试码 `TEST-0001` 到 `TEST-0010`，写入 `data\codes-trial.csv`，页面带「试运行」标。
3. 清空试运行数据用 `npm.cmd run wipe:trial`。
4. 试运行库 `trial.db` 与正式库 `votes.db` 分开，互不影响。

**一键清除全部数据：** 先在服务窗口按 Ctrl+C 停掉，再运行 `npm.cmd run wipe`。这会删掉 `data\` 下全部内容；`config.json` 和 `roster.txt` 保留。

**对账（正式运行中随时查）：**

```powershell
$t=(Get-Content config.json -Raw | ConvertFrom-Json).adminToken
Invoke-RestMethod http://localhost:3000/api/admin/reconcile -Headers @{'x-admin-token'=$t}
```

# 验收状态（全部未运行）

| 项 | 状态 |
|---|---|
| 1. 同码并发 50 次只成功 1 次、截止后拒收 | 测试已写，**未运行**。运行 `npm.cmd test` 后看输出 |
| 2. 对账：已发 ≥ 已用 = 票数 | 测试和对账接口已写，**未运行** |
| 3. 360/375/414 无横向滚动、按钮 ≥44px、显示「已收到」 | 代码里按钮设了 `min-height:48px`，测试只做**源码静态检查**，**未在浏览器验证**，真机待验证 |

验收 3 的手动检查：用 Edge 打开页面，按 F12，点手机模拟图标，把宽度分别设为 360、375、414，在控制台粘贴：

```js
({横向滚动: document.documentElement.scrollWidth > innerWidth,
  按钮都不小于44: [...document.querySelectorAll('button')].every(e => e.getBoundingClientRect().height >= 44)})
```

期望结果是 `横向滚动: false`、`按钮都不小于44: true`。提交后看是否出现「已收到」。试运行时用 `TEST-0001` 来测。

# 还需要你补充的素材

- **人数：** 现为占位 40，改 `config.json` 的 `voters`，或在 `roster.txt` 里每行写一个姓名。
- **5 个地点的名称和描述：** 现为占位，改 `places`。
- **截止时间：** 现为占位（生成后 7 天）。改 `deadline`，格式如 `2026-12-30T20:00:00+08:00`。

改完后，如果之前已经发过码，需要先 `wipe` 再重新 `codes`。