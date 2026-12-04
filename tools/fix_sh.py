# -*- coding: utf-8 -*-
"""修正 P1：Sh 广告组件改为「立即回调 onUnavailable 并返回 null」，
避免包住它的弹窗（Wv）出现空白遮罩。"""
import sys, os, io
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
P = r'D:\Zhenggonglu-APK-Patch\work\out\assets\public\static\js\main.9401c36a.js'
s = io.open(P, encoding='utf-8').read()

old_head = 'const Sh=t=>{return null;var n,r;let{adType:i'
new_head = 'const Sh=t=>{var n,r;let{adType:i'
assert s.count(old_head) == 1, 'head anchor'
s = s.replace(old_head, new_head, 1)

old_body = 'const h=xh[i],p=ue(),f=document.documentElement.clientHeight,'
new_body = ('if(typeof u==="function"){try{window.setTimeout(u,0)}catch(eZ){}}return null;'
            'const h=xh[i],p=ue(),f=document.documentElement.clientHeight,')
assert s.count(old_body) == 1, 'body anchor %d' % s.count(old_body)
s = s.replace(old_body, new_body, 1)

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('ok')
