# -*- coding: utf-8 -*-
"""把 3.1.4 的热更新 Web 资源装进反编译树，并对新 bundle 打全部补丁。

3.1.4 的压缩变量名与 3.0.45 完全不同（Sh->Oh / JI->LO / nL->RO / Iq->fK / _y->Xy
/ Jp->pf / $Q->AJ / ZQ->LJ / Sx->iE / wx->sE / ac->dc），所以每条锚点都用
「跨版本稳定的字符串」定位（testid、接口路径、常量值），不依赖压缩名。
"""
import sys, io, os, shutil, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = r'D:\Zhenggonglu-APK-Patch'
SRC = os.path.join(ROOT, 'work', 'ota314', 'build')      # 3.1.4 官方 Web 资源
OUT = os.path.join(ROOT, 'work', 'out314')                # 新的反编译树
JS_NAME = 'main.af39c40f.js'
JS = os.path.join(OUT, 'assets', 'public', 'static', 'js', JS_NAME)
HTML = os.path.join(OUT, 'assets', 'public', 'index.html')
YML = os.path.join(OUT, 'apktool.yml')

# ---------- 1. 复制反编译树并替换 Web 资源 ----------
if not os.path.isdir(OUT):
    print('[1] clone work/out -> work/out314')
    shutil.copytree(os.path.join(ROOT, 'work', 'out'), OUT)

pub = os.path.join(OUT, 'assets', 'public')
KEEP = {'capacitor.config.json', 'capacitor.plugins.json'}
print('[2] replace assets/public with 3.1.4 build')
for name in os.listdir(pub):
    p = os.path.join(pub, name)
    if name in KEEP:
        continue
    shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
for name in os.listdir(SRC):
    s = os.path.join(SRC, name)
    d = os.path.join(pub, name)
    shutil.copytree(s, d) if os.path.isdir(s) else shutil.copy2(s, d)

# ---------- 2. 补丁 ----------
PATCHES = [
    ('P1  广告数据源', JS,
     'nd=async e=>{const t=new FormData;t.append("group",e),t.append("no_website","1");return await Fc.sendPost("/site/adtemplate",t)}',
     'nd=async e=>({data:[]})'),

    ('P2  播放器广告倒计时', JS,
     'LO=t=>{let{adSec:n=15}=t;',
     'LO=t=>{return null;let{adSec:n=15}=t;'),

    ('P3  结束页推广弹窗', JS,
     'RO=t=>{let{open:n,onClose:r,triggerReason:i,children:s}=t;',
     'RO=t=>{return null;let{open:n,onClose:r,triggerReason:i,children:s}=t;'),

    ('P4  VIP 遮挡页', JS,
     'fK=e=>{let{posterUrl:t=',
     'fK=e=>{return null;let{posterUrl:t='),

    ('P5  广告拦截提示', JS,
     'const AJ=()=>{const{open:e,dismiss:t}=CJ();',
     'const AJ=()=>{return null;const{open:e,dismiss:t}=CJ();'),

    ('P6  iframe 事件劫持', JS,
     '!function(){if(vh||"undefined"===typeof window',
     '!function(){return;if(vh||"undefined"===typeof window'),

    ('P7  Sentry', JS,
     'function dc(){return"https://78daaee47652fb891f705e383c982f9e@o4512444986556416.ingest.us.sentry.io/4512444997632000".trim()}',
     'function dc(){return"";"https://78daaee47652fb891f705e383c982f9e@o4512444986556416.ingest.us.sentry.io/4512444997632000".trim()}'),

    ('P8  官网重定向轮询', JS,
     'LJ=t=>{const n=(0,e.useRef)(!1);(0,e.useEffect)(()=>{if(t)return;',
     'LJ=t=>{return;const n=(0,e.useRef)(!1);(0,e.useEffect)(()=>{if(t)return;'),

    ('P9  Google Analytics', HTML,
     '<script async src="https://www.googletagmanager.com/gtag/js?id=G-XP5Z9W6K2Y"></script><script>function gtag(){dataLayer.push(arguments)}window.dataLayer=window.dataLayer||[],gtag("js",new Date),gtag("config","G-XP5Z9W6K2Y")</script>',
     '<!-- analytics removed -->'),

    ('P10 html Sentry 恢复脚本', HTML,
     'window.__SENTRY_DSN__="https://78daaee47652fb891f705e383c982f9e@o4512444986556416.ingest.us.sentry.io/4512444997632000",window.__SENTRY_ENV__="production",function(){var e="cosav-shell-recovery-script";',
     'window.__SENTRY_DSN__="",window.__SENTRY_ENV__="production",function(){return;var e="cosav-shell-recovery-script";'),

    ('P11 渠道上报', JS,
     'await Hc.initialize(),await j_.trackAppInstall(),await j_.trackAppOpen(),',
     'await Hc.initialize();if(0)await j_.trackAppInstall(),await j_.trackAppOpen(),'),

    ('P13 顶部文字广告条', JS,
     'Xy=e=>{let{ads:t,width:n=document.documentElement.clientWidth}=e;if(0===t.length)return null;',
     'Xy=e=>{return null;let{ads:t,width:n=document.documentElement.clientWidth}=e;if(0===t.length)return null;'),

    ('P14 大图广告轮播', JS,
     'const pf=e=>{let{items:t=[],width:n=document.documentElement.clientWidth}=e,',
     'const pf=e=>{return null;let{items:t=[],width:n=document.documentElement.clientWidth}=e,'),

    ('P15 OTA 检查器', JS,
     'async function iE(){if(i.Capacitor.isNativePlatform()&&(await async function(){',
     'async function iE(){return;if(i.Capacitor.isNativePlatform()&&(await async function(){'),

    ('P16 版本闸门', JS,
     'const sE=e=>{var t;const n=null!==(t=e.react_version)&&void 0!==t?t:e.version,r=Ml.rE;',
     'const sE=e=>{return!1;var t;const n=null!==(t=e.react_version)&&void 0!==t?t:e.version,r=Ml.rE;'),
]


def apply(path, old, new, ident):
    with io.open(path, 'r', encoding='utf-8') as f:
        s = f.read()
    if old not in s:
        if new in s:
            print('  %-28s skip(already)' % ident); return 'skip'
        print('  %-28s MISS' % ident); return 'miss'
    n = s.count(old)
    if n != 1:
        print('  %-28s AMBIGUOUS(%d)' % (ident, n)); return 'amb'
    with io.open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(s.replace(old, new, 1))
    print('  %-28s ok' % ident)
    return 'ok'


print('[3] patches')
bad = 0
for ident, path, old, new in PATCHES:
    if apply(path, old, new, ident) not in ('ok', 'skip'):
        bad += 1

# ---------- 3. 删广告素材 ----------
ads = os.path.join(pub, 'ads')
if os.path.isdir(ads):
    shutil.rmtree(ads)
    print('  P12 广告素材目录                  ok')

# ---------- 4. 版本号 ----------
yml = io.open(YML, encoding='utf-8').read()
yml = yml.replace('versionCode: 43', 'versionCode: 44').replace('versionName: 3.0.45', 'versionName: 3.1.4')
io.open(YML, 'w', encoding='utf-8', newline='').write(yml)
print('[4] apktool.yml -> 3.1.4 (versionCode 44)')

print('FAILED =', bad)
sys.exit(1 if bad else 0)
