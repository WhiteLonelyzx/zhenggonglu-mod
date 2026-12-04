# -*- coding: utf-8 -*-
r"""繁体 -> 简体（台湾/香港用字 -> 大陆用字）批量转换。

范围：
  1. res/values*/ *.xml 中的中文
  2. assets/public/**/*.js|html|json|css 中的中文（含 \uXXXX 转义形式的 CJK）
  3. smali*/**/*.smali 里的 \uXXXX 字符串常量

策略：只转换命中繁体字的文本，未命中原样保留；用 OpenCC t2s，另加台湾用词表。
"""
import sys, os, re, io, json

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from opencc import OpenCC

ROOT = r'D:\Zhenggonglu-APK-Patch'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work', 'out')
cc = OpenCC('t2s')

WORDS = [
    ('軟體', '软件'), ('硬體', '硬件'), ('網路', '网络'), ('資訊', '信息'),
    ('伺服器', '服务器'), ('資料庫', '数据库'), ('預設', '默认'), ('解析度', '分辨率'),
    ('螢幕', '屏幕'), ('滑鼠', '鼠标'), ('隨身碟', 'U盘'), ('行動裝置', '移动设备'),
    ('頻道', '频道'), ('帳號', '账号'), ('帳戶', '账户'), ('登入', '登录'),
    ('註冊', '注册'), ('會員', '会员'), ('贊助', '赞助'), ('邀請碼', '邀请码'),
    ('搜尋', '搜索'), ('載入', '加载'), ('下載', '下载'), ('上傳', '上传'),
    ('儲存', '保存'), ('重新整理', '刷新'), ('驗證碼', '验证码'), ('緩衝', '缓冲'),
    ('影片', '影片'), ('影集', '剧集'), ('廣告', '广告'), ('攔截', '拦截'),
]

CJK = re.compile(r'[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]')
UESC = re.compile(r'(?:\\u[0-9a-fA-F]{4})+')


def conv(text):
    s = cc.convert(text)
    for a, b in WORDS:
        s = s.replace(a, b)
    return s


def conv_escapes(text, log):
    def repl(m):
        raw = m.group(0)
        try:
            s = raw.encode('ascii').decode('unicode_escape')
        except Exception:
            return raw
        if not CJK.search(s):
            return raw
        t = conv(s)
        if t == s:
            return raw
        log.add((s, t))
        return ''.join('\\u%04x' % ord(c) for c in t)
    return UESC.sub(repl, text)


def process_file(path, log, mode):
    try:
        with io.open(path, 'r', encoding='utf-8', errors='strict') as f:
            src = f.read()
    except UnicodeDecodeError:
        return False
    orig = src
    if mode == 'esc_only':
        out = conv_escapes(src, log)
    else:
        if path.endswith(('.js', '.json', '.html')):
            src = conv_escapes(src, log)

        def repl(m):
            s = m.group(0)
            t = conv(s)
            if t != s:
                log.add((s, t))
            return t
        out = CJK.sub(repl, src)
    if out != orig:
        with io.open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        return True
    return False


def main():
    log = set()
    changed = []
    pub = os.path.join(OUT, 'assets', 'public')
    for dp, _, fs in os.walk(pub):
        for fn in fs:
            if not fn.endswith(('.js', '.html', '.json', '.css', '.txt', '.webmanifest')):
                continue
            p = os.path.join(dp, fn)
            if process_file(p, log, 'text'):
                changed.append(os.path.relpath(p, ROOT))
    res = os.path.join(OUT, 'res')
    nres = 0
    for d in sorted(os.listdir(res)):
        if not d.startswith('values'):
            continue
        dd = os.path.join(res, d)
        if not os.path.isdir(dd):
            continue
        for fn in os.listdir(dd):
            if not fn.endswith('.xml'):
                continue
            nres += 1
            p = os.path.join(dd, fn)
            if process_file(p, log, 'text'):
                changed.append(os.path.relpath(p, ROOT))
    nsml = 0
    for d in ('smali', 'smali_classes2'):
        base = os.path.join(OUT, d)
        if not os.path.isdir(base):
            continue
        for dp, _, fs in os.walk(base):
            for fn in fs:
                if not fn.endswith('.smali'):
                    continue
                p = os.path.join(dp, fn)
                if process_file(p, log, 'esc_only'):
                    nsml += 1
    print('assets changed:', len([c for c in changed if c.startswith('work\\out\\assets')]))
    print('res values xml scanned:', nres, ' changed:', len([c for c in changed if '\\res\\' in c]))
    print('smali changed:', nsml)
    pairs = sorted(log, key=lambda x: -len(x[0]))
    with io.open(os.path.join(ROOT, 'analysis', 't2s-map.json'), 'w', encoding='utf-8') as f:
        json.dump([[a, b] for a, b in pairs], f, ensure_ascii=False, indent=1)
    print('distinct conversions:', len(pairs))
    for a, b in pairs[:20]:
        print('  %s  ->  %s' % (a[:50], b[:50]))


if __name__ == '__main__':
    main()
