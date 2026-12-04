# -*- coding: utf-8 -*-
"""复核 3.1.4 成品 APK。"""
import sys, zipfile, io, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from opencc import OpenCC
cc = OpenCC('t2s')
APK = r'D:\Zhenggonglu-APK-Patch\release\Zhenggonglu_cosav_3.1.4_no-ads_sc.apk'
z = zipfile.ZipFile(APK)
names = z.namelist()
jsname = [n for n in names if n.startswith('assets/public/static/js/main.') and n.endswith('.js')][0]
js = z.read(jsname).decode('utf-8')
html = z.read('assets/public/index.html').decode('utf-8')

marks = {
    'P1  广告数据源置空': 'nd=async e=>({data:[]})',
    'P2  播放器广告倒计时': 'LO=t=>{return null;let{adSec:n=15}=t;',
    'P3  结束页推广弹窗': 'RO=t=>{return null;let{open:n,onClose:r,triggerReason:i,children:s}=t;',
    'P4  VIP 遮挡页': 'fK=e=>{return null;let{posterUrl:t=',
    'P5  广告拦截提示': 'const AJ=()=>{return null;',
    'P6  iframe 事件劫持': '!function(){return;if(vh||"undefined"===typeof window',
    'P7  Sentry 置空': 'function dc(){return"";',
    'P8  官网重定向轮询': 'LJ=t=>{return;const n=(0,e.useRef)(!1);',
    'P11 渠道上报': 'if(0)await j_.trackAppInstall()',
    'P13 顶部文字广告条': 'Xy=e=>{return null;let{ads:t,',
    'P14 大图广告轮播': 'const pf=e=>{return null;let{items:t=[],',
    'P15 OTA 检查器': 'async function iE(){return;if(i.Capacitor.isNativePlatform()',
    'P16 版本闸门': 'const sE=e=>{return!1;var t;const n=null!==(t=e.react_version)',
}
bad = 0
for k, v in marks.items():
    ok = v in js
    print(('  OK   ' if ok else ' FAIL  ') + k)
    bad += 0 if ok else 1

ok = 'googletagmanager' not in html and 'window.__SENTRY_DSN__="",' in html
print(('  OK   ' if ok else ' FAIL  ') + 'P9/P10 index.html')
bad += 0 if ok else 1

print('  JS 版本常量 3.1.4:', 'rE:"3.1.4"' in js or 'rE:"3.1.4"' in js)
print('  广告素材目录:', any(n.startswith('assets/public/ads/') for n in names))

# 繁体残留
UESC = re.compile(r'(?:\\u[0-9a-fA-F]{4})+')
CJK = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff]+')
left = 0
for m in UESC.finditer(js):
    raw = m.group(0)
    try:
        s = raw.encode('ascii').decode('unicode_escape')
    except Exception:
        continue
    if CJK.search(s) and cc.convert(s) != s:
        left += 1
print('  剩余繁体字符串:', left)
print('FAILED =', bad + (1 if left else 0))
sys.exit(1 if bad or left else 0)
