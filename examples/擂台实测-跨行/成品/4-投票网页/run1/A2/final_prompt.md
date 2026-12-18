【我】
我是班长，想做个小网页让全班同学投票，选毕业旅行去哪，大概有五个地方。我不会写代码，听说 AI 能直接帮忙写，你帮我弄一个吧。

【你】
先说一个关键问题：只有一个网页文件是不够的。全班同学在各自手机上投票，需要有个地方统一记票，这就需要一个"后台"。所以有两种做法：

**方案一（最省事，推荐）**：不用写代码，直接用**腾讯问卷、问卷星**或微信群里的**投票功能**，建一个单选题，五个地点作为选项，发到群里即可，几分钟搞定，还能自动统计、限制一人一票。

**方案二：自己做网页**。下面是完整代码，同学们连同一个 Wi-Fi（比如在教室）就能用，票数记在你的电脑上。需要你的电脑先装好 [Node.js](https://nodejs.org)（下载安装，一路下一步）。

**步骤：**
1. 新建一个文件夹，在里面新建文本文件，命名为 `server.js`（注意后缀不是 .txt）。
2. 把下面代码粘贴进去，并把第一行的五个地点改成你们的候选地。
3. 在文件夹空白处按住 Shift 右键，选"在此处打开 PowerShell 窗口"，输入 `node server.js` 回车。
4. 在命令行输入 `ipconfig`，找到你的 IPv4 地址（比如 192.168.1.5），让同学在浏览器打开 `http://192.168.1.5:3000` 即可投票。

```javascript
const options = ['成都', '厦门', '西安', '青岛', '大理']; // 改成你们的五个地点
const http = require('http'), fs = require('fs');
const FILE = 'votes.json';
let votes = fs.existsSync(FILE) ? JSON.parse(fs.readFileSync(FILE)) : {};
options.forEach(o => votes[o] = votes[o] || 0);

const page = `<!doctype html>
<html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>毕业旅行投票</title>
<style>
body{font-family:sans-serif;max-width:480px;margin:0 auto;padding:20px;background:#f5f7fa}
h1{text-align:center}
button{display:block;width:100%;padding:14px;margin:10px 0;font-size:18px;border:none;border-radius:8px;background:#4a90e2;color:#fff}
.row{margin:14px 0}
.bar{height:22px;background:#4a90e2;border-radius:4px;margin-top:4px;transition:width .4s}
</style></head><body>
<h1>毕业旅行去哪？</h1>
<div id="vote"></div>
<h3>当前结果</h3>
<div id="result"></div>
<script>
async function getVotes(){ return (await fetch('/results')).json(); }
function showResult(v){
  var total = Object.values(v).reduce(function(a,b){return a+b},0);
  var html = '';
  for (var k in v){
    var pct = total ? v[k]/total*100 : 0;
    html += '<div class="row">' + k + '：' + v[k] + ' 票<div class="bar" style="width:' + pct + '%"></div></div>';
  }
  document.getElementById('result').innerHTML = html + '<p>共 ' + total + ' 票</p>';
}
async function init(){
  var v = await getVotes();
  showResult(v);
  var box = document.getElementById('vote');
  if (localStorage.getItem('voted')) { box.innerHTML = '<p>你已经投过票啦，谢谢参与！</p>'; return; }
  Object.keys(v).forEach(function(k){
    var b = document.createElement('button');
    b.textContent = k;
    b.onclick = async function(){
      var r = await fetch('/vote', {method:'POST', body: JSON.stringify({choice:k})});
      localStorage.setItem('voted','1');
      box.innerHTML = '<p>投票成功！</p>';
      showResult(await r.json());
    };
    box.appendChild(b);
  });
}
init();
setInterval(async function(){ showResult(await getVotes()); }, 5000);
</script></body></html>`;

http.createServer((req, res) => {
  if (req.method === 'POST' && req.url === '/vote') {
    let body = '';
    req.on('data', d => body += d);
    req.on('end', () => {
      try {
        const { choice } = JSON.parse(body);
        if (options.includes(choice)) {
          votes[choice]++;
          fs.writeFileSync(FILE, JSON.stringify(votes));
        }
      } catch (e) {}
      res.setHeader('Content-Type', 'application/json');
      res.end(JSON.stringify(votes));
    });
  } else if (req.url === '/results') {
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify(votes));
  } else {
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.end(page);
  }
}).listen(3000, '0.0.0.0', () => console.log('投票已启动：http://localhost:3000'));
```

**注意几点：**
- 你的电脑要一直开着、不能关命令行窗口，同学才能访问；同学得和你在同一个 Wi-Fi。如果弹出 Windows 防火墙提示，选"允许访问"。
- "防重复投票"只是靠浏览器记录，同学换浏览器或清缓存就能再投，不适合严格场景。要严格的话建议用方案一。
- 如果想让不在同一地点的同学也能投，需要把它部署到云服务器上，那就麻烦多了，这种情况我更建议直接用问卷工具。

如果你告诉我五个候选地点，或者想要加上"匿名/实名""投票截止时间"等功能，我可以帮你改好代码。

【我】
我们同学都是在微信群里点开链接，用手机投的，不一定在同一个 Wi-Fi。而且一人只能投一票，不能刷票。我也不想花钱，不想买服务器或域名。投完还要能看到每个地点的票数统计。

（请根据以上对话，直接给我最终成品。）