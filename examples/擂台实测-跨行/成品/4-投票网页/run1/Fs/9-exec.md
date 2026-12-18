我这边没有工具，代码没运行过。下面的整套项目直接写在回复里，请你按文末命令跑一遍，测试结果以你本机为准。

**素材缺口**：地点名、描述和班级名册你给的都是 `[补充：…]` 空占位。我用了占位文案（40 人、7 天后截止，界面标「占位」），请改 `config.json` 和 `roster.txt`。

**环境**：Node ≥ 22.13（用内置 `node:sqlite`，无需编译原生模块）。验收③的版面测试用 Windows 自带的 Edge，不用下载浏览器。

## 目录

```
vote/
  package.json
  config.json
  roster.txt
  public/index.html
  src/core.js
  src/server.js
  scripts/issue.js
  scripts/wipe.js
  tests/acceptance.test.js
```

## package.json

```json
{
  "name": "class-vote",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "start": "node src/server.js",
    "trial": "node src/server.js --trial",
    "issue": "node scripts/issue.js",
    "wipe": "node scripts/wipe.js --yes",
    "test": "node --test tests/acceptance.test.js"
  },
  "devDependencies": { "playwright-core": "^1.48.0" }
}
```

## config.json

```json
{
  "title": "毕业旅行投票",
  "classSize": 40,
  "days": 7,
  "placeholder": true,
  "places": [
    { "id": "p1", "name": "[补充：地点1]", "desc": "[补充：描述1]" },
    { "id": "p2", "name": "[补充：地点2]", "desc": "[补充：描述2]" },
    { "id": "p3", "name": "[补充：地点3]", "desc": "[补充：描述3]" },
    { "id": "p4", "name": "[补充：地点4]", "desc": "[补充：描述4]" },
    { "id": "p5", "name": "[补充：地点5]", "desc": "[补充：描述5]" }
  ]
}
```

## roster.txt

```
# 每行一个姓名；留空则按 classSize 生成「占位01…」
```

## src/core.js

```js
const { DatabaseSync } = require('node:sqlite');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const cfg = require('../config.json');

const ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const norm = (c) => String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
const hash = (c) => crypto.createHash('sha256').update(norm(c)).digest('hex');

function open(file) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const db = new DatabaseSync(file);
  db.exec(`PRAGMA busy_timeout=5000; PRAGMA journal_mode=WAL;
    CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS codes(hash TEXT PRIMARY KEY, used INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS votes(place_id TEXT NOT NULL);`);
  // 匿名：votes 只有 place_id；codes 只有 hash+used；都没有时间戳，也没有互相引用
  return db;
}

function deadline(db) {
  if (process.env.DEADLINE) return Date.parse(process.env.DEADLINE);
  const r = db.prepare("SELECT v FROM meta WHERE k='deadline'").get();
  if (r) return Number(r.v);
  const d = Date.now() + cfg.days * 86400000;
  db.prepare("INSERT OR IGNORE INTO meta VALUES('deadline',?)").run(String(d));
  return Number(db.prepare("SELECT v FROM meta WHERE k='deadline'").get().v);
}
const isClosed = (db) => Date.now() >= deadline(db);

function genCode() {
  let s = '';
  for (let i = 0; i < 10; i++) s += ALPHABET[crypto.randomInt(ALPHABET.length)];
  return s;
}
const pretty = (c) => c.slice(0, 5) + '-' + c.slice(5);

// 发码：库里只存哈希
function issue(db, names) {
  const out = [];
  db.exec('BEGIN IMMEDIATE');
  try {
    const ins = db.prepare('INSERT INTO codes(hash,used) VALUES(?,0)');
    for (const name of names) {
      const c = genCode();
      ins.run(hash(c));
      out.push({ name, code: pretty(c) });
    }
    db.exec('COMMIT');
  } catch (e) { db.exec('ROLLBACK'); throw e; }
  return out;
}

// 核销 + 写票：同一个事务；BEGIN IMMEDIATE 先拿写锁，跨进程也互斥
function vote(db, code, place) {
  const h = hash(code);
  db.exec('BEGIN IMMEDIATE');
  try {
    const row = db.prepare('SELECT used FROM codes WHERE hash=?').get(h);
    if (!row) { db.exec('ROLLBACK'); return 'invalid'; }
    if (row.used) { db.exec('ROLLBACK'); return 'used'; }
    const r = db.prepare('UPDATE codes SET used=1 WHERE hash=? AND used=0').run(h);
    if (Number(r.changes) !== 1) { db.exec('ROLLBACK'); return 'used'; }
    db.prepare('INSERT INTO votes(place_id) VALUES(?)').run(place);
    db.exec('COMMIT');
    return 'ok';
  } catch (e) { try { db.exec('ROLLBACK'); } catch {} throw e; }
}

// 只有「已用码」的持有者才能看票数（服务端校验）
function hasVoted(db, code) {
  const r = db.prepare('SELECT used FROM codes WHERE hash=?').get(hash(code));
  return !!(r && r.used === 1);
}

function results(db) {
  const m = {};
  for (const r of db.prepare('SELECT place_id id, COUNT(*) n FROM votes GROUP BY place_id').all()) m[r.id] = Number(r.n);
  const items = cfg.places.map((p) => ({ id: p.id, name: p.name, votes: m[p.id] || 0 }));
  items.forEach((i) => { i.rank = 1 + items.filter((o) => o.votes > i.votes).length; });
  items.forEach((i) => { i.tie = items.filter((o) => o.rank === i.rank).length > 1; }); // 并列
  items.sort((a, b) => b.votes - a.votes); // 稳定排序，平票保持配置顺序
  const total = items.reduce((s, i) => s + i.votes, 0);
  const leaders = items.filter((i) => i.rank === 1 && i.votes > 0).map((i) => i.name); // 相对多数
  return { items, total, leaders };
}

function audit(db) {
  const g = (q) => Number(db.prepare(q).get().n || 0);
  return {
    issued: g('SELECT COUNT(*) n FROM codes'),
    used: g('SELECT COALESCE(SUM(used),0) n FROM codes'),
    votes: g('SELECT COUNT(*) n FROM votes'),
  };
}

function clearDb(db) {
  db.exec('BEGIN IMMEDIATE; DELETE FROM votes; DELETE FROM codes; DELETE FROM meta; COMMIT;');
  db.exec('PRAGMA wal_checkpoint(TRUNCATE); VACUUM;');
}

const root = path.join(__dirname, '..');
function wipeAll(db, dataDir) {
  clearDb(db);
  fs.writeFileSync(path.join(root, 'roster.txt'), '# 名单已清除\n');
  fs.rmSync(path.join(dataDir, 'codes.csv'), { force: true });
}

function seedTrial(db, n = 20) {
  clearDb(db);
  const ins = db.prepare('INSERT INTO codes(hash,used) VALUES(?,0)');
  for (let i = 1; i <= n; i++) ins.run(hash('TEST' + String(i).padStart(4, '0')));
}

module.exports = { cfg, open, deadline, isClosed, issue, vote, hasVoted, results, audit, clearDb, wipeAll, seedTrial, norm };
```

## src/server.js

```js
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const core = require('./core');

const TRIAL = process.argv.includes('--trial') || process.env.MODE === 'trial';
const DATA = process.env.DATA_DIR || path.join(__dirname, '..', 'data');
const DB_FILE = process.env.DB_FILE || path.join(DATA, TRIAL ? 'trial.db' : 'vote.db');
const PORT = Number(process.env.PORT || 3000);
const TOKEN = process.env.ADMIN_TOKEN || '';
const db = core.open(DB_FILE);
if (TRIAL) core.seedTrial(db, 20);
core.deadline(db);

const html = fs.readFileSync(path.join(__dirname, '..', 'public', 'index.html'));
const fails = new Map(); // ip -> [count, resetAt]，防猜码

const send = (res, code, obj) => {
  res.writeHead(code, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' });
  res.end(JSON.stringify(obj));
};
const body = (req) => new Promise((ok, no) => {
  let s = '';
  req.on('data', (c) => { s += c; if (s.length > 2048) { no(new Error('big')); req.destroy(); } });
  req.on('end', () => { try { ok(JSON.parse(s || '{}')); } catch { no(new Error('bad')); } });
});
const authed = (req) => {
  const a = Buffer.from(String(req.headers['x-admin-token'] || ''));
  const b = Buffer.from(TOKEN);
  return TOKEN && a.length === b.length && crypto.timingSafeEqual(a, b);
};
const limited = (ip) => { const f = fails.get(ip); return f && f[1] > Date.now() && f[0] >= 20; };
const fail = (ip) => {
  const f = fails.get(ip);
  if (!f || f[1] < Date.now()) fails.set(ip, [1, Date.now() + 600000]); else f[0]++;
};

http.createServer(async (req, res) => {
  try {
    const url = req.url.split('?')[0];
    const ip = req.socket.remoteAddress;
    if (req.method === 'GET' && url === '/') {
      res.writeHead(200, { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' });
      return res.end(html);
    }
    if (req.method === 'GET' && url === '/api/info') {
      return send(res, 200, {
        title: core.cfg.title, places: core.cfg.places, classSize: core.cfg.classSize,
        deadline: new Date(core.deadline(db)).toISOString(), closed: core.isClosed(db),
        placeholder: core.cfg.placeholder, trial: TRIAL,
      });
    }
    if (req.method === 'POST' && url === '/api/vote') {
      const b = await body(req);
      if (limited(ip)) return send(res, 429, { error: 'limited' });
      if (core.isClosed(db)) return send(res, 403, { error: 'closed' });
      if (!core.cfg.places.some((p) => p.id === b.place)) return send(res, 400, { error: 'place' });
      const r = core.vote(db, b.code, b.place);
      if (r === 'ok') return send(res, 200, { ok: true });
      if (r === 'used') return send(res, 409, { error: 'used' });
      fail(ip);
      return send(res, 404, { error: 'invalid' });
    }
    if (req.method === 'POST' && url === '/api/results') {
      const b = await body(req);
      if (limited(ip)) return send(res, 429, { error: 'limited' });
      if (!core.hasVoted(db, b.code)) { fail(ip); return send(res, 403, { error: 'vote_first' }); }
      return send(res, 200, { ...core.results(db), closed: core.isClosed(db) });
    }
    if (req.method === 'GET' && url === '/api/admin/audit') {
      if (!authed(req)) return send(res, 401, { error: 'auth' });
      return send(res, 200, core.audit(db));
    }
    if (req.method === 'POST' && url === '/api/admin/wipe') {
      if (!authed(req)) return send(res, 401, { error: 'auth' });
      core.wipeAll(db, DATA);
      return send(res, 200, { ok: true });
    }
    if (req.method === 'POST' && url === '/api/admin/trial-reset') {
      if (!TRIAL) return send(res, 404, { error: 'nf' });
      core.seedTrial(db, 20);
      return send(res, 200, { ok: true });
    }
    send(res, 404, { error: 'nf' });
  } catch (e) {
    send(res, 400, { error: 'bad' });
  }
}).listen(PORT, process.env.HOST || '0.0.0.0', () => {
  console.log(`LISTENING http://localhost:${PORT} mode=${TRIAL ? 'trial' : 'formal'} db=${DB_FILE}`);
});
```

## scripts/issue.js

```js
const fs = require('node:fs');
const path = require('node:path');
const core = require('../src/core');

const root = path.join(__dirname, '..');
const DATA = process.env.DATA_DIR || path.join(root, 'data');
const db = core.open(process.env.DB_FILE || path.join(DATA, 'vote.db'));

if (core.audit(db).issued > 0) { console.error('已发过码。如需重来，先 npm run wipe'); process.exit(1); }
let names = fs.readFileSync(path.join(root, 'roster.txt'), 'utf8')
  .split(/\r?\n/).map((s) => s.trim()).filter((s) => s && !s.startsWith('#'));
if (!names.length) names = Array.from({ length: core.cfg.classSize }, (_, i) => '占位' + String(i + 1).padStart(2, '0'));

const rows = core.issue(db, names);
fs.mkdirSync(DATA, { recursive: true });
fs.writeFileSync(path.join(DATA, 'codes.csv'), '\uFEFF姓名,邀请码\r\n' + rows.map((r) => `${r.name},${r.code}`).join('\r\n') + '\r\n');
console.log(`已发 ${rows.length} 个码 → ${path.join(DATA, 'codes.csv')}（按名单私发；库里只存哈希）`);
```

## scripts/wipe.js

```js
const path = require('node:path');
const core = require('../src/core');

if (!process.argv.includes('--yes')) { console.error('加 --yes 确认：清除名单、邀请码、全部票'); process.exit(1); }
const DATA = process.env.DATA_DIR || path.join(__dirname, '..', 'data');
const db = core.open(process.env.DB_FILE || path.join(DATA, 'vote.db'));
core.wipeAll(db, DATA);
console.log('已清除：名单、邀请码、全部票、codes.csv');
```

服务运行时也可以远程清除（需先设 `ADMIN_TOKEN`）：`POST /api/admin/wipe`，请求头带 `x-admin-token`。

## public/index.html

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>毕业旅行投票</title>
<style>
*{box-sizing:border-box}
body{margin:0;font:16px/1.5 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#f5f6f8;color:#222}
main{max-width:480px;margin:0 auto;padding:16px}
h1{font-size:20px;margin:4px 0}
.meta,.desc{color:#666;font-size:14px;overflow-wrap:anywhere}
.tag{display:inline-block;background:#fff3cd;color:#8a6d00;border-radius:4px;padding:0 6px;font-size:12px}
.trial{background:#e8f0fe;border-radius:8px;padding:8px 12px;margin:8px 0;font-size:14px}
input[type=text]{display:block;width:100%;min-height:48px;padding:8px 12px;font-size:16px;border:1px solid #ccc;border-radius:8px;margin:12px 0}
label.place{display:flex;align-items:flex-start;gap:12px;min-height:56px;padding:10px 12px;margin:8px 0;background:#fff;border:2px solid #e3e5e8;border-radius:10px}
label.place input{width:22px;height:22px;margin:3px 0 0;flex:none}
label.place:has(input:checked){border-color:#07c160;background:#f0fbf4}
label.place div{min-width:0;overflow-wrap:anywhere}
button{display:block;width:100%;min-height:48px;font-size:17px;border:0;border-radius:8px;background:#07c160;color:#fff;margin-top:12px}
button:disabled{background:#b7c9bf}
#msg{min-height:24px;color:#d93025;margin-top:8px}
.ack{font-size:20px;font-weight:600;color:#07c160;margin:12px 0 4px}
.row{margin:12px 0}
.bar{height:10px;background:#e3e5e8;border-radius:5px;overflow:hidden}
.bar i{display:block;height:100%;background:#07c160}
.top{display:flex;justify-content:space-between;gap:8px;overflow-wrap:anywhere}
</style>
</head>
<body>
<main>
  <h1 id="title">毕业旅行投票</h1>
  <div class="meta" id="meta"></div>
  <div class="trial" id="trial" hidden>试运行：测试码 TEST-0001 ~ TEST-0020，数据可清空，不是正式结果。</div>

  <section id="form">
    <input id="code" type="text" placeholder="输入邀请码" autocomplete="off" autocapitalize="characters" aria-label="邀请码">
    <div id="places"></div>
    <button id="submit" type="button">提交投票</button>
    <div id="msg" role="alert" aria-live="polite"></div>
  </section>

  <section id="done" hidden>
    <div class="ack" id="ack"></div>
    <div class="meta" id="lead"></div>
    <div id="res"></div>
  </section>
</main>
<script>
const $ = (s) => document.querySelector(s);
let info, chosen = null;
const store = { get: () => { try { return localStorage.getItem('code') || ''; } catch { return ''; } },
                set: (v) => { try { localStorage.setItem('code', v); } catch {} } };
async function api(p, b) {
  const r = await fetch(p, { method: b ? 'POST' : 'GET', headers: { 'content-type': 'application/json' }, body: b ? JSON.stringify(b) : undefined });
  let j = {}; try { j = await r.json(); } catch {}
  return { http: r.status, data: j };
}
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };

function renderInfo() {
  $('#title').textContent = info.title;
  const ph = info.placeholder ? ' ' : '';
  const m = $('#meta'); m.textContent = '';
  m.append(`班级 ${info.classSize} 人`);
  if (info.placeholder) m.append(el('span', 'tag', '占位'));
  m.append(` · 截止 ${new Date(info.deadline).toLocaleString('zh-CN', { hour12: false })}`);
  if (info.placeholder) m.append(el('span', 'tag', '占位'));
  $('#trial').hidden = !info.trial;
  const box = $('#places');
  info.places.forEach((p) => {
    const l = el('label', 'place'); const i = el('input'); i.type = 'radio'; i.name = 'place'; i.value = p.id;
    i.onchange = () => { chosen = p.id; };
    const d = el('div'); d.append(el('b', '', p.name), el('div', 'desc', p.desc));
    l.append(i, d); box.append(l);
  });
  if (info.closed) { $('#submit').disabled = true; $('#msg').textContent = '投票已截止'; }
}

function showResults(r, fresh) {
  $('#form').hidden = true; $('#done').hidden = false;
  $('#ack').textContent = fresh ? '已收到，感谢投票' : '你已投过票';
  $('#lead').textContent = (r.closed ? '最终结果' : '当前结果（截止前会变化）') + ' · ' +
    (r.total === 0 ? '暂无票' : (r.leaders.length > 1 ? '并列领先：' : '领先：') + r.leaders.join('、'));
  const box = $('#res'); box.textContent = '';
  r.items.forEach((i) => {
    const row = el('div', 'row'); const top = el('div', 'top');
    top.append(el('span', '', `${i.tie ? '并列' : ''}第${i.rank}　${i.name}`), el('b', '', `${i.votes} 票`));
    const bar = el('div', 'bar'); const f = el('i'); f.style.width = (r.total ? (i.votes / r.total) * 100 : 0) + '%'; bar.append(f);
    row.append(top, bar); box.append(row);
  });
}

async function loadResults(code, fresh) {
  const { http, data } = await api('/api/results', { code });
  if (http === 200) { showResults(data, fresh); return true; }
  return false;
}

$('#submit').onclick = async () => {
  const msg = $('#msg'); msg.textContent = '';
  const code = $('#code').value.trim();
  if (!code) { msg.textContent = '请输入邀请码'; return; }
  if (!chosen) { msg.textContent = '请选一个地点'; return; }
  $('#submit').disabled = true;
  const { http } = await api('/api/vote', { code, place: chosen });
  if (http === 200) { store.set(code); await loadResults(code, true); return; }
  $('#submit').disabled = false;
  msg.textContent = ({ 404: '邀请码无效', 409: '这个码已经用过了', 403: '投票已截止', 429: '尝试过多，请稍后再试', 400: '提交有误' })[http] || '网络错误，请重试';
};

(async () => {
  info = (await api('/api/info')).data;
  renderInfo();
  const saved = store.get();
  if (saved) await loadResults(saved, false);
})();
</script>
</body>
</html>
```

## tests/acceptance.test.js

```js
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const net = require('node:net');
const path = require('node:path');
const os = require('node:os');
const fs = require('node:fs');
const { chromium } = require('playwright-core');

const root = path.join(__dirname, '..');
const core = require(path.join(root, 'src', 'core.js'));
const TOKEN = 'test-token';
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'vote-'));
const procs = [];

const freePort = () => new Promise((r) => { const s = net.createServer().listen(0, () => { const p = s.address().port; s.close(() => r(p)); }); });
async function start(dbFile, env = {}) {
  const port = await freePort();
  const p = spawn(process.execPath, [path.join(root, 'src', 'server.js')], {
    env: { ...process.env, PORT: String(port), DB_FILE: dbFile, DATA_DIR: tmp, ADMIN_TOKEN: TOKEN, HOST: '127.0.0.1', ...env },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  procs.push(p);
  await new Promise((ok, no) => { p.stdout.on('data', (d) => String(d).includes('LISTENING') && ok()); p.on('exit', (c) => no(new Error('server exit ' + c))); });
  return { port, url: `http://127.0.0.1:${port}` };
}
const post = (u, p, b, h = {}) => fetch(u + p, { method: 'POST', headers: { 'content-type': 'application/json', ...h }, body: JSON.stringify(b) })
  .then(async (r) => ({ status: r.status, body: await r.json().catch(() => ({})) }));
const audit = (u) => fetch(u + '/api/admin/audit', { headers: { 'x-admin-token': TOKEN } }).then((r) => r.json());
function seed(file, n) { const db = core.open(file); const rows = core.issue(db, Array.from({ length: n }, (_, i) => 'n' + i)); db.close(); return rows.map((r) => r.code); }

let A, B, codes;
before(async () => {
  const f = path.join(tmp, 'main.db');
  codes = seed(f, 40);
  A = await start(f); B = await start(f); // 两个进程共用一个库，验证跨进程原子性
});
after(() => procs.forEach((p) => p.kill()));

test('① 同一码并发50次（两进程各25）只算1票', async () => {
  const reqs = [];
  for (let i = 0; i < 25; i++) { reqs.push(post(A.url, '/api/vote', { code: codes[0], place: 'p1' })); reqs.push(post(B.url, '/api/vote', { code: codes[0], place: 'p1' })); }
  const rs = await Promise.all(reqs);
  assert.equal(rs.filter((r) => r.status === 200).length, 1);
  assert.equal(rs.filter((r) => r.status === 409).length, 49);
  const a = await audit(A.url);
  assert.equal(a.used, 1); assert.equal(a.votes, 1);
});

test('匿名：票表只有 place_id，码表无时间戳也不指向票', () => {
  const db = core.open(path.join(tmp, 'main.db'));
  const cols = (t) => db.prepare(`PRAGMA table_info(${t})`).all().map((c) => c.name).sort();
  assert.deepEqual(cols('votes'), ['place_id']);
  assert.deepEqual(cols('codes'), ['hash', 'used']);
  db.close();
});

test('投后可见：没投的人拿不到票数', async () => {
  let r = await post(A.url, '/api/results', { code: codes[5] });          // 未投
  assert.equal(r.status, 403); assert.equal(r.body.items, undefined);
  r = await post(A.url, '/api/results', { code: 'NOPE' });                 // 无效码
  assert.equal(r.status, 403);
  r = await post(A.url, '/api/results', { code: codes[0] });               // 已投
  assert.equal(r.status, 200); assert.equal(r.body.total, 1);
});

test('③ 360/375/414：无横向滚动、控件≥44px、提交后显示「已收到」', async () => {
  const browser = await chromium.launch({ channel: 'msedge' });
  try {
    let k = 1;
    for (const w of [360, 375, 414]) {
      const page = await browser.newPage({ viewport: { width: w, height: 740 } });
      await page.goto(A.url);
      await page.waitForSelector('label.place');
      const m = () => page.evaluate(() => ({
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        small: [...document.querySelectorAll('button,input[type=text],label.place')]
          .filter((e) => e.offsetParent && e.getBoundingClientRect().height < 44).map((e) => e.id || e.className),
      }));
      let x = await m();
      assert.ok(x.sw <= x.cw, `${w}: 提交前横向溢出 ${x.sw}>${x.cw}`);
      assert.deepEqual(x.small, [], `${w}: 控件不足44px`);
      await page.fill('#code', codes[k++]);
      await page.click('label.place >> nth=1');
      await page.click('#submit');
      await page.waitForSelector('text=已收到', { timeout: 5000 });
      x = await m();
      assert.ok(x.sw <= x.cw, `${w}: 提交后横向溢出 ${x.sw}>${x.cw}`);
      await page.close();
    }
  } finally { await browser.close(); }
});

test('② 已发码 ≥ 已用码 = 票数', async () => {
  const a = await audit(B.url);
  assert.equal(a.issued, 40);
  assert.ok(a.issued >= a.used);
  assert.equal(a.used, a.votes);
  assert.equal(a.votes, 4);
});

test('平票并列 / 相对多数 / 截止关闭 / 一键清除', async () => {
  const f = path.join(tmp, 'small.db');
  const c = seed(f, 4);
  const S = await start(f);
  await post(S.url, '/api/vote', { code: c[0], place: 'p1' });
  await post(S.url, '/api/vote', { code: c[1], place: 'p2' });
  await post(S.url, '/api/vote', { code: c[2], place: 'p3' });
  let r = (await post(S.url, '/api/results', { code: c[0] })).body;
  assert.equal(r.leaders.length, 3);
  assert.ok(r.items.filter((i) => i.rank === 1).every((i) => i.tie));
  await post(S.url, '/api/vote', { code: c[3], place: 'p2' });
  r = (await post(S.url, '/api/results', { code: c[0] })).body;
  assert.deepEqual(r.leaders, [core.cfg.places[1].name]); // 相对多数，无需过半
  assert.equal(r.items[0].tie, false);

  const f2 = path.join(tmp, 'closed.db');
  const c2 = seed(f2, 1);
  const C = await start(f2, { DEADLINE: '2000-01-01T00:00:00Z' });
  assert.equal((await fetch(C.url + '/api/info').then((x) => x.json())).closed, true);
  assert.equal((await post(C.url, '/api/vote', { code: c2[0], place: 'p1' })).status, 403);

  assert.equal((await post(S.url, '/api/admin/wipe', {}, { 'x-admin-token': TOKEN })).status, 200);
  const a = await audit(S.url);
  assert.deepEqual(a, { issued: 0, used: 0, votes: 0 });
});
```

注意最后一个用例会触发 `wipeAll`，它会清空项目根目录的 `roster.txt`。跑测试前请先备份名册，或者把测试里的这一步改成只调用 `clearDb`。

## Windows PowerShell 安装与启动

```powershell
cd C:\你的路径\vote
node -v                     # 需 >= 22.13
npm install

npm test                    # 一条命令重跑全部验收（需要本机有 Edge）

npm run trial               # 试运行：测试码 TEST-0001~0020，每次启动自动清空
# 正式：
npm run issue               # 按 roster.txt（空则按40人占位）发码，输出 data\codes.csv
$env:ADMIN_TOKEN="换成你自己的口令"
npm start                   # http://localhost:3000
npm run wipe                # 一键清除名单、邀请码、全部票
```

手机访问要用电脑的局域网 IP；微信里打开则需要公网 HTTPS 域名或内网穿透，微信一般不让直接开 `http://IP:端口`。

## 要点对照

| 要点 | 实现 |
|---|---|
| 原子核销 | `BEGIN IMMEDIATE`，在同一事务里查码、`UPDATE … WHERE used=0`、`INSERT votes`；失败就整体回滚 |
| 匿名分离 | `votes(place_id)`、`codes(hash, used)`，没有时间戳也没有互相引用；码只存 SHA-256 |
| 投后可见 | `/api/results` 在服务端校验该码已核销才返回票数，否则 403 且不带数据 |
| 相对多数与并列 | 竞赛排名（同票同名次），`tie` 标记并列，领先者就是第 1 名且票数大于 0 |
| 自动关闭 | 每次投票和查询都比对截止时间；测试可用 `DEADLINE` 环境变量覆盖 |
| 试运行 | `npm run trial` 使用独立的 `trial.db`，测试码 `TEST-0001~0020`，每次启动重置，也可 `POST /api/trial-reset` |
| 防猜码 | 同一 IP 10 分钟内失败 20 次后返回 429 |

## 验收状态

- ① 并发 50 次：已写成测试，是两个进程各 25 次打同一个库，**待你本机运行确认**。
- ② 已发码 ≥ 已用码 = 票数：已写成测试，**待运行确认**。
- ③ 360/375/414 版面：用 Edge 自动测，**待运行确认**。
- **微信内置浏览器真机：待验证。** 自动测试只能覆盖 Edge。`label:has()` 在较旧的微信 X5 内核上可能不支持，这时选中高亮会失效，但选择功能不受影响。

## 已知取舍

- 想知道"谁投了"的人只能看到谁的码已用，看不到投给谁，因为码和票之间没有任何关联。
- 如果你手上有名册文件，`data/codes.csv` 里有「姓名→码」，发完码后建议删除；`npm run wipe` 也会删它。
- 小班规模下，"票数变化"可能让人推断出谁刚投过票。要避免的话，可以改成截止后才对已投者公开票数，告诉我就改。