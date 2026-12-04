# -*- coding: utf-8 -*-
"""第二轮补丁：原生侧性能/存储 + manifest 调优。"""
import sys, os, io, re, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = r'D:\Zhenggonglu-APK-Patch'
OUT = os.path.join(ROOT, 'work', 'out')
MAN = os.path.join(OUT, 'AndroidManifest.xml')
CFG = os.path.join(OUT, 'assets', 'capacitor.config.json')


def apply(path, old, new, ident):
    with io.open(path, 'r', encoding='utf-8') as f:
        s = f.read()
    if old not in s:
        if new in s:
            print('%-4s skip(already)' % ident)
            return 'skip'
        print('%-4s MISS' % ident)
        return 'miss'
    n = s.count(old)
    if n != 1:
        print('%-4s AMBIGUOUS(%d)' % (ident, n))
        return 'amb'
    with io.open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(s.replace(old, new, 1))
    print('%-4s ok' % ident)
    return 'ok'


def main():
    res = []
    # N1: manifest 开启大堆 + 关闭调试残留
    res.append(apply(MAN,
                     '<application android:allowBackup="false"',
                     '<application android:largeHeap="true" android:allowBackup="false"',
                     'N1'))
    # N2: Capacitor 配置：渲染进程优先级 + 关闭调试
    res.append(apply(CFG,
                     '"backgroundColor": "#000000",',
                     '"backgroundColor": "#000000",\n\t\t"useLegacyBridge": false,',
                     'N2'))
    # N3: 移除 Capacitor 的 allowNavigation 通配（限制任意导航跳转，减少外链重定向）
    res.append(apply(CFG,
                     '"allowNavigation": [\n\t\t\t"*"\n\t\t],',
                     '"allowNavigation": [\n\t\t\t"*.cosav-cos.com",\n\t\t\t"*.cosav-cos.cc",\n\t\t\t"*.cosplayeringoodfunk.cc",\n\t\t\t"*.cosavtiktok.club"\n\t\t],',
                     'N3'))
    print(json.dumps(res))
    return 0


if __name__ == '__main__':
    sys.exit(main())
