# -*- coding: utf-8 -*-
"""从最终签名 APK 里复核全部补丁（含 P15/P16 强制更新关闭）。"""
import sys, zipfile
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
APK = sys.argv[1] if len(sys.argv) > 1 else r'D:\Zhenggonglu-APK-Patch\release\Zhenggonglu_cosav_3.0.45_no-ads_sc_v2.apk'
z = zipfile.ZipFile(APK)
js = z.read('assets/public/static/js/main.9401c36a.js').decode('utf-8')
html = z.read('assets/public/index.html').decode('utf-8')
man = z.read('AndroidManifest.xml').decode('utf-8', 'replace')

marks = {
    'P1  Sh 广告组件短路': 'if(typeof u==="function"){try{window.setTimeout(u,0)}catch(eZ){}}return null;const h=xh[i]',
    'P2  播放器广告遮罩': 'JI=t=>{return null;let{adSec:n=15}=t;',
    'P3  结束页推广弹窗': 'nL=t=>{return null;let{open:n,onClose:r,triggerReason:i,children:s}=t;',
    'P4  VIP 遮挡页': 'Iq=e=>{return null;let{posterUrl:t=',
    'P5  拦截提示弹窗': 'const $Q=()=>{return null;',
    'P6  iframe 事件劫持': '!function(){return;if(ih||"undefined"===typeof window',
    'P7  Sentry DSN 置空': 'function ac(){return"";',
    'P8  官网重定向轮询': 'ZQ=t=>{return;const n=(0,e.useRef)(!1);',
    'P11 渠道上报': 'if(0)await eb.trackAppInstall()',
    'P13 顶部文字广告条': '_y=e=>{return null;let{ads:t,',
    'P14 大图广告轮播': 'const Jp=e=>{return null;let{items:t=[],',
    'P15 OTA 检查器停用': 'async function Sx(){return;if(i.Capacitor.isNativePlatform()',
    'P16 版本闸门恒 false': 'const wx=e=>{return!1;var t;const n=null!==(t=e.react_version)',
}
bad = 0
for k, v in marks.items():
    ok = v in js
    print(('  OK   ' if ok else ' FAIL  ') + k)
    bad += 0 if ok else 1

ok = 'googletagmanager' not in html and 'window.__SENTRY_DSN__="",' in html
print(('  OK   ' if ok else ' FAIL  ') + 'P9/P10 index.html 清理')
bad += 0 if ok else 1

print('Sentry provider 已移除:', 'SentryInitProvider' not in man)
print('largeHeap:', 'largeHeap="true"' in man)
print('广告素材目录:', any(n.startswith('assets/public/ads/') for n in z.namelist()))
print('FAILED =', bad)
sys.exit(1 if bad else 0)
