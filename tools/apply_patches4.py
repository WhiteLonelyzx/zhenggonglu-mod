# -*- coding: utf-8 -*-
"""第四轮补丁：首页顶部文字广告条 + 首页大图广告轮播。"""
import sys, io
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
JS = r'D:\Zhenggonglu-APK-Patch\work\out\assets\public\static\js\main.9401c36a.js'

def rep(old, new, ident):
    s = io.open(JS, encoding='utf-8').read()
    if old not in s:
        if new in s:
            print('%-4s skip(already)' % ident); return
        print('%-4s MISS' % ident); return
    if s.count(old) != 1:
        print('%-4s AMBIGUOUS(%d)' % (ident, s.count(old))); return
    io.open(JS, 'w', encoding='utf-8', newline='').write(s.replace(old, new, 1))
    print('%-4s ok' % ident)

# P13: 顶部滚动文字广告条 _y
rep('_y=e=>{let{ads:t,width:n=document.documentElement.clientWidth}=e;if(0===t.length)return null;',
    '_y=e=>{return null;let{ads:t,width:n=document.documentElement.clientWidth}=e;if(0===t.length)return null;',
    'P13')

# P14: 首页/游戏页 大图广告轮播 Jp
rep('const Jp=e=>{let{items:t=[],width:n=document.documentElement.clientWidth}=e,',
    'const Jp=e=>{return null;let{items:t=[],width:n=document.documentElement.clientWidth}=e,',
    'P14')
