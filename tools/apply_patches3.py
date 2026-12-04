# -*- coding: utf-8 -*-
"""第三轮补丁：启动期渠道上报停用 + Sentry 原生预热 provider 移除 + 广告素材清理。"""
import sys, os, io, re, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = r'D:\Zhenggonglu-APK-Patch'
OUT = os.path.join(ROOT, 'work', 'out')
JS = os.path.join(OUT, 'assets', 'public', 'static', 'js', 'main.9401c36a.js')
MAN = os.path.join(OUT, 'AndroidManifest.xml')


def rep(path, old, new, ident):
    s = io.open(path, encoding='utf-8').read()
    if old not in s:
        if new in s:
            print('%-4s skip(already)' % ident)
            return 'skip'
        print('%-4s MISS' % ident)
        return 'miss'
    if s.count(old) != 1:
        print('%-4s AMBIGUOUS' % ident)
        return 'amb'
    io.open(path, 'w', encoding='utf-8', newline='').write(s.replace(old, new, 1))
    print('%-4s ok' % ident)
    return 'ok'


def main():
    # P11: 启动时不再上报 app_install / app_open（省一次网络请求 + 去掉统计）
    rep(JS,
        'await jc.initialize(),await eb.trackAppInstall(),await eb.trackAppOpen(),',
        'await jc.initialize();if(0)await eb.trackAppInstall(),await eb.trackAppOpen(),',
        'P11')

    # N4: 移除 3 个 Sentry 启动 provider（原生侧预热）
    s = io.open(MAN, encoding='utf-8').read()
    blocks = [
        '        <provider android:authorities="com.vip.cos.SentryInitProvider" android:exported="false" android:name="io.sentry.android.core.SentryInitProvider"/>\n',
        '        <provider android:authorities="com.vip.cos.SentryPerformanceProvider" android:exported="false" android:initOrder="200" android:name="io.sentry.android.core.SentryPerformanceProvider"/>\n',
        '        <provider android:authorities="com.vip.cos.SentryNdkPreloadProvider" android:exported="false" android:initOrder="2000000000" android:name="io.sentry.ndk.SentryNdkPreloadProvider"/>\n',
    ]
    removed = 0
    for b in blocks:
        if b in s:
            s = s.replace(b, '')
            removed += 1
    if removed:
        io.open(MAN, 'w', encoding='utf-8', newline='').write(s)
        print('N4   ok  removed %d sentry providers' % removed)
    else:
        print('N4   skip(already)')

    # 广告素材：删除鲨鲨云推广图
    p = os.path.join(OUT, 'assets', 'public', 'ads', 'shark-cloud-500x250.png')
    if os.path.exists(p):
        os.remove(p)
        try:
            os.rmdir(os.path.dirname(p))
        except OSError:
            pass
        print('P12  ok  removed ads asset')
    else:
        print('P12  skip(already)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
