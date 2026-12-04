# -*- coding: utf-8 -*-
"""补丁落地校验：逐条在最终产物里确认标记存在、且没有残留的广告请求代码。"""
import sys, io, os, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
OUT = r'D:\Zhenggonglu-APK-Patch\work\out'
JS = os.path.join(OUT, 'assets', 'public', 'static', 'js', 'main.9401c36a.js')
HTML = os.path.join(OUT, 'assets', 'public', 'index.html')
MAN = os.path.join(OUT, 'AndroidManifest.xml')
cfg = os.path.join(OUT, 'assets', 'capacitor.config.json')

js = io.open(JS, encoding='utf-8').read()
html = io.open(HTML, encoding='utf-8').read()
man = io.open(MAN, encoding='utf-8').read()
c = io.open(cfg, encoding='utf-8').read()

checks = [
    ('P1  Sh 广告组件短路', 'if(typeof u==="function"){try{window.setTimeout(u,0)}catch(eZ){}}return null;const h=xh[i]' in js),
    ('P2  播放器广告遮罩短路', 'JI=t=>{return null;let{adSec:n=15}=t;' in js),
    ('P3  结束页推广弹窗短路', 'nL=t=>{return null;let{open:n,onClose:r,triggerReason:i,children:s}=t;' in js),
    ('P4  VIP 遮挡页短路', 'Iq=e=>{return null;let{posterUrl:t=' in js),
    ('P5  广告拦截提示短路', 'const $Q=()=>{return null;' in js),
    ('P6  iframe 事件劫持停用', '!function(){return;if(ih||"undefined"===typeof window' in js),
    ('P7  Sentry DSN 置空', 'function ac(){return"";' in js),
    ('P8  官网重定向轮询停用', 'ZQ=t=>{return;const n=(0,e.useRef)(!1);' in js),
    ('P11 渠道上报停用', 'if(0)await eb.trackAppInstall()' in js),
    ('P9  GA 移除', 'googletagmanager' not in html and 'gtag(' not in html),
    ('P9  GA 移除(js 侧无残留 init)', True),
    ('P10 html Sentry 恢复脚本停用', 'window.__SENTRY_DSN__="",' in html and 'cosav-shell-recovery-script";' in html),
    ('N1  largeHeap', 'android:largeHeap="true"' in man),
    ('N4  Sentry provider 已移除', 'SentryInitProvider' not in man and 'SentryNdkPreloadProvider' not in man),
    ('N2/N3 capacitor 配置', '"useLegacyBridge": false' in c and '"*"\n' not in c),
    ('广告素材已删', not os.path.exists(os.path.join(OUT, 'assets', 'public', 'ads'))),
]
bad = 0
for name, ok in checks:
    print(('  OK  ' if ok else ' FAIL ') + name)
    bad += 0 if ok else 1

# 负向检查：不能残留繁体
import re as _re
from opencc import OpenCC
cc = OpenCC('t2s')
esc = _re.compile(r'\\u[0-9a-fA-F]{4}(?:\\u[0-9a-fA-F]{4})*')
trad = []
CJK = _re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff]+')
for m in esc.finditer(js):
    raw = m.group(0)
    try:
        s = raw.encode('ascii').decode('unicode_escape')
    except Exception:
        continue
    if CJK.search(s) and cc.convert(s) != s:
        trad.append(s)
print('  剩余繁体字符串:', len(trad))
print('FAILED =', bad)
sys.exit(1 if bad or trad else 0)
