# -*- coding: utf-8 -*-
"""第五轮补丁：彻底关掉强制更新。

两条路径都要堵：
  P15  OTA 检查器 Sx()        —— 启动后拉 /ota/get_version，高于本地就弹「必须更新」
  P16  init 阶段 isUpdateRequired(wx) —— 站点设置里的 react_version 更高就整页挡住
"""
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


# P15: OTA 检查器整体停用（含热更新与回滚备份逻辑）
rep('async function Sx(){if(i.Capacitor.isNativePlatform()&&(await async function(){',
    'async function Sx(){return;if(i.Capacitor.isNativePlatform()&&(await async function(){',
    'P15')

# P16: init 阶段版本闸门永远判「不需要更新」
rep('const wx=e=>{var t;const n=null!==(t=e.react_version)&&void 0!==t?t:e.version,r=Pl.rE;',
    'const wx=e=>{return!1;var t;const n=null!==(t=e.react_version)&&void 0!==t?t:e.version,r=Pl.rE;',
    'P16')
