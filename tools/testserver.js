const http = require('http'), fs = require('fs'), path = require('path');
const root = 'D:/Zhenggonglu-APK-Patch/work/out/assets/public';
const mime = {'.js':'text/javascript','.css':'text/css','.html':'text/html','.json':'application/json','.png':'image/png','.svg':'image/svg+xml','.woff':'font/woff','.ttf':'font/ttf'};
const UA_SPOOF = '<script>(function(){var ua="Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36";try{Object.defineProperty(navigator,"userAgent",{get:function(){return ua},configurable:true});Object.defineProperty(navigator,"userAgentData",{get:function(){return {platform:"Android",mobile:true,brands:[{brand:"Chromium",version:"120"}]}},configurable:true});Object.defineProperty(navigator,"platform",{get:function(){return "Linux armv8l"},configurable:true});}catch(e){}})();</script>';
http.createServer((q, s) => {
  let p = decodeURIComponent(q.url.split('?')[0]);
  if (p === '/') p = '/index.html';
  const f = path.join(root, p);
  fs.readFile(f, (e, d) => {
    if (e) { s.writeHead(404); s.end('nf'); return; }
    if (p.endsWith('.html')) d = Buffer.from(String(d).replace('<head>', '<head>' + UA_SPOOF), 'utf8');
    s.writeHead(200, {'Content-Type': mime[path.extname(f)] || 'application/octet-stream'});
    s.end(d);
  });
}).listen(47822, '127.0.0.1', () => console.log('up'));
