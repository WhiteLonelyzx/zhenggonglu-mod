# -*- coding: utf-8 -*-
"""Zhenggonglu (cosav) APK 补丁脚本：去广告 + 去自检 + 隐私/性能精简。

所有替换均要求唯一匹配（count==1），重复运行幂等（已应用则跳过）。
"""
import sys, os, json, shutil, io

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = r'D:\Zhenggonglu-APK-Patch'
OUT = os.path.join(ROOT, 'work', 'out')
JS = os.path.join(OUT, 'assets', 'public', 'static', 'js', 'main.9401c36a.js')
HTML = os.path.join(OUT, 'assets', 'public', 'index.html')

# (编号, 说明, 文件, old, new)
PATCHES = [
    # ---------- 广告 ----------
    ('P1', '关闭全部广告位组件 Sh（首页 banner/信息流/播放器/评论区/开屏 全靠它渲染）',
     JS,
     'const Sh=t=>{var n,r;let{adType:i',
     'const Sh=t=>{return null;var n,r;let{adType:i'),

    ('P2', '关闭播放器内 15 秒广告倒计时遮罩 JI（data-testid=video-player-ad）',
     JS,
     'JI=t=>{let{adSec:n=15}=t;',
     'JI=t=>{return null;let{adSec:n=15}=t;'),

    ('P3', '关闭播放结束后「续费/赞助」广告弹窗 nL（鲨鲨云推广图 + 5 秒倒计时）',
     JS,
     'nL=t=>{let{open:n,onClose:r,triggerReason:i,children:s}=t;',
     'nL=t=>{return null;let{open:n,onClose:r,triggerReason:i,children:s}=t;'),

    ('P4', '关闭 VIP 专属遮挡页 Iq（VIP 抢先看 / 立即解锁 CTA）',
     JS,
     'Iq=e=>{let{posterUrl:t=',
     'Iq=e=>{return null;let{posterUrl:t='),

    ('P5', '关闭「偵測到廣告攔截」提示弹窗 $Q（同时不再执行拦截检测逻辑）',
     JS,
     'const $Q=()=>{const{open:e,dismiss:t}=YQ();',
     'const $Q=()=>{return null;const{open:e,dismiss:t}=YQ();'),

    ('P6', '停用 iframe 事件劫持/诱饵检测（addEventListener 包装器，原用于探测 AdBlock）',
     JS,
     '!function(){if(ih||"undefined"===typeof window',
     '!function(){return;if(ih||"undefined"===typeof window'),

    # ---------- 隐私 / 启动性能 ----------
    ('P7', '关闭 Sentry 上报（DSN 置空，跳过 560KB 的 378+643 chunk 加载与 init）',
     JS,
     'function ac(){return"https://78daaee47652fb891f705e383c982f9e@o4512444986556416.ingest.us.sentry.io/4512444997632000".trim()}',
     'function ac(){return"";"https://78daaee47652fb891f705e383c982f9e@o4512444986556416.ingest.us.sentry.io/4512444997632000".trim()}'),

    ('P8', '停用 ZQ 的 2 秒轮询（原会在非 App 环境下把页面重定向到官网）',
     JS,
     'ZQ=t=>{const n=(0,e.useRef)(!1);',
     'ZQ=t=>{return;const n=(0,e.useRef)(!1);'),

    ('P9', '移除 Google Analytics（gtag.js 远程脚本 + 初始化）',
     HTML,
     '<script async src="https://www.googletagmanager.com/gtag/js?id=G-XP5Z9W6K2Y"></script><script>function gtag(){dataLayer.push(arguments)}window.dataLayer=window.dataLayer||[],gtag("js",new Date),gtag("config","G-XP5Z9W6K2Y")</script>',
     '<!-- analytics removed -->'),

    ('P10', '移除 index.html 中的 Sentry DSN 与「主包加载失败→全页重载」的自杀式恢复逻辑（会导致白屏循环）',
     HTML,
     'window.__SENTRY_DSN__="https://78daaee47652fb891f705e383c982f9e@o4512444986556416.ingest.us.sentry.io/4512444997632000",window.__SENTRY_ENV__="production",function(){var e="cosav-shell-recovery-script";',
     'window.__SENTRY_DSN__="",window.__SENTRY_ENV__="production",function(){return;var e="cosav-shell-recovery-script";'),
]


def apply(path, old, new):
    with io.open(path, 'r', encoding='utf-8') as f:
        s = f.read()
    if new in s and old not in s:
        return 'skip(already)'
    n = s.count(old)
    if n == 0:
        return 'MISS'
    if n > 1:
        return 'AMBIGUOUS(%d)' % n
    s = s.replace(old, new, 1)
    with io.open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(s)
    return 'ok'


def main():
    # 备份原始 bundle（只备份一次）
    for p in (JS, HTML):
        b = p + '.orig'
        if not os.path.exists(b):
            shutil.copy2(p, b)
            print('[backup]', b)
    report = []
    for pid, desc, path, old, new in PATCHES:
        st = apply(path, old, new)
        print('%-4s %-8s %s' % (pid, st, desc))
        report.append({'id': pid, 'status': st, 'desc': desc, 'file': os.path.relpath(path, ROOT)})
    with io.open(os.path.join(ROOT, 'analysis', 'patch-report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    bad = [r for r in report if r['status'] not in ('ok', 'skip(already)')]
    print('FAILED:', len(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
