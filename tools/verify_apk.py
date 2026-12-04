# -*- coding: utf-8 -*-
"""从最终签名 APK 中抽取 assets，确认补丁真的打进去了。"""
import sys, zipfile, hashlib, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
APK = r'D:\Zhenggonglu-APK-Patch\release\Zhenggonglu_cosav_3.0.45_no-ads_sc.apk'
ORIG = r'D:\Zhenggonglu-APK-Patch\original\base.apk'
z = zipfile.ZipFile(APK)
o = zipfile.ZipFile(ORIG)
js = z.read('assets/public/static/js/main.9401c36a.js').decode('utf-8')
html = z.read('assets/public/index.html').decode('utf-8')
ojs = o.read('assets/public/static/js/main.9401c36a.js').decode('utf-8')

marks = {
    'Sh 广告组件短路': 'if(typeof u==="function"){try{window.setTimeout(u,0)}catch(eZ){}}return null;const h=xh[i]',
    '播放器广告遮罩': 'JI=t=>{return null;let{adSec:n=15}=t;',
    '结束页推广弹窗': 'nL=t=>{return null;let{open:n,onClose:r,triggerReason:i,children:s}=t;',
    'VIP 遮挡页': 'Iq=e=>{return null;let{posterUrl:t=',
    '拦截提示弹窗': 'const $Q=()=>{return null;',
    'iframe 事件劫持': '!function(){return;if(ih||"undefined"===typeof window',
    'Sentry DSN 置空': 'function ac(){return"";',
    '官网重定向轮询': 'ZQ=t=>{return;const n=(0,e.useRef)(!1);',
    '渠道上报': 'if(0)await eb.trackAppInstall()',
    '顶部文字广告条': '_y=e=>{return null;let{ads:t,',
    '大图广告轮播': 'const Jp=e=>{return null;let{items:t=[],',
}
bad = 0
for k, v in marks.items():
    ok = v in js
    print(('  OK  ' if ok else ' FAIL ') + k)
    bad += 0 if ok else 1
ok = 'googletagmanager' not in html and 'window.__SENTRY_DSN__="",' in html
print(('  OK  ' if ok else ' FAIL ') + 'index.html GA/Sentry 清理')
bad += 0 if ok else 1
print('JS 大小: 原 %d -> 新 %d' % (len(ojs), len(js)))
print('广告素材目录存在:', any(n.startswith('assets/public/ads/') for n in z.namelist()))
print('FAILED =', bad)
sys.exit(1 if bad else 0)
