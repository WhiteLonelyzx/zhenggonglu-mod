# -*- coding: utf-8 -*-
import sys, os, re, io, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from opencc import OpenCC
cc = OpenCC('t2s')
ROOT = r'D:\Zhenggonglu-APK-Patch'
OUT = os.path.join(ROOT, 'work', 'out')
CJK = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff]+')
UESC = re.compile(r'(?:\\u[dD][89abAB][0-9a-fA-F]{2}(?:\\u[dD][c-fC-F][0-9a-fA-F]{2})+)'
                  r'|(?:\\u[0-9a-fA-F]{4})')
left = {}

def check(text, where):
    for m in UESC.finditer(text):
        raw = m.group(0)
        try:
            s = raw.encode('ascii').decode('unicode_escape')
        except Exception:
            continue
        if not CJK.search(s):
            continue
        if cc.convert(s) != s:
            left.setdefault(where, []).append(raw)
    def repl(m):
        s = m.group(0)
        if cc.convert(s) != s:
            left.setdefault(where, []).append(s)
        return s
    CJK.sub(repl, UESC.sub('', text))

for dp, _, fs in os.walk(os.path.join(OUT, 'assets')):
    for fn in fs:
        if fn.endswith(('.js', '.html', '.json', '.css')):
            p = os.path.join(dp, fn)
            check(io.open(p, encoding='utf-8', errors='replace').read(), 'assets/' + fn)
for d in sorted(os.listdir(os.path.join(OUT, 'res'))):
    if d.startswith('values') and os.path.isdir(os.path.join(OUT, 'res', d)):
        for fn in os.listdir(os.path.join(OUT, 'res', d)):
            if fn.endswith('.xml'):
                p = os.path.join(OUT, 'res', d, fn)
                check(io.open(p, encoding='utf-8', errors='replace').read(), 'res/%s/%s' % (d, fn))
tot = sum(len(v) for v in left.values())
print('remaining traditional strings:', tot)
for k, v in sorted(left.items(), key=lambda x: -len(x[1]))[:20]:
    print('%5d  %s   e.g. %s' % (len(v), k, str(v[:5])[:200]))
