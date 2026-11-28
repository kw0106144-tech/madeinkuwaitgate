# Step 2 of the Qatar conversion: the 7 UAE emirate codes → the 8 municipalities of Qatar in every hard-coded code map
# (run once after tools/rebrand_qa.py). A map is recognised from its first UAE code (AUH) to the entry of its last one (FUJ) on one
# line; each entry is rewritten in the same shape (a name, an English name, [Arabic, English], [English, Arabic] or a Python tuple).
# Source of the list: the 8 municipalities since 2014/2015 (Ministry of Municipality; Al-Shahaniya split off from Al Rayyan in 2014).
import os, re, sys, json
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
R = [("DOH", "الدوحة", "Doha"), ("RAY", "الريان", "Al Rayyan"), ("WAK", "الوكرة", "Al Wakrah"),
     ("KHO", "الخور والذخيرة", "Al Khor and Al Thakhira"), ("SHA", "الشمال", "Al Shamal"), ("USL", "أم صلال", "Umm Salal"),
     ("DAA", "الضعاين", "Al Daayen"), ("SHH", "الشحانية", "Al Shahaniya")]
UAE = ['AUH', 'DXB', 'SHJ', 'AJM', 'UAQ', 'RAK', 'FUJ']
AR = re.compile(r'[؀-ۿ]')
STR = r'(?:"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')'
VAL = r'(?:%s|\[\s*%s\s*,\s*%s\s*\]|\(\s*%s\s*,\s*%s\s*\))' % (STR, STR, STR, STR, STR)
ENTRY = re.compile(r'(?P<q>["\']?)(?P<code>AUH|DXB|SHJ|AJM|UAQ|RAK|FUJ)(?P=q)(?P<sep>\s*:\s*)(?P<val>%s)' % VAL)

def shape(val):
    """'s' plain string (ar|en), or ('[', order) / ('(', order) for pairs"""
    strs = re.findall(STR, val)
    q = strs[0][0]
    if len(strs) == 1:
        return ('s', 'ar' if AR.search(strs[0]) else 'en', q)
    order = ['ar' if AR.search(x) else 'en' for x in strs]
    return (val.strip()[0], order, q)

def render(sh, ar, en):
    kind, how, q = sh
    lit = lambda t: q + t + q
    if kind == 's':
        return lit(ar if how == 'ar' else en)
    a, b = [lit(ar if o == 'ar' else en) for o in how]
    return ('[%s, %s]' if kind == '[' else '(%s, %s)') % (a, b)

def conv_line(line):
    ms = list(ENTRY.finditer(line))
    codes = [m.group('code') for m in ms]
    if 'AUH' not in codes or 'FUJ' not in codes:
        return line
    i0 = codes.index('AUH'); i1 = len(codes) - 1 - codes[::-1].index('FUJ')
    first, last = ms[i0], ms[i1]
    between = line[first.end():ms[i0 + 1].start()] if i1 > i0 else ', '
    q, sep = first.group('q'), first.group('sep')
    sh = shape(first.group('val'))
    new = between.join('%s%s%s%s%s' % (q, c, q, sep, render(sh, ar, en)) for c, ar, en in R)
    return line[:first.start()] + new + line[last.end():]

def conv_arrays(s):
    # ["AUH", "DXB", … "FUJ"] / ('AUH', … 'FUJ') lists of codes only
    def rep(m):
        q = m.group(1)
        sepm = re.search(r'%sAUH%s(\s*,\s*)' % (q, q), m.group(0))
        return (q + (q + sepm.group(1) + q).join(c for c, _, _ in R) + q)
    return re.sub(r'(["\'])AUH\1(?:\s*,\s*\1(?:DXB|SHJ|AJM|UAQ|RAK|FUJ)\1)+', rep, s)

if __name__ == '__main__':
    files = sys.argv[1:]
    for f in files:
        p = B + f; s = open(p, encoding='utf-8').read()
        o = '\n'.join(conv_line(l) for l in s.split('\n'))
        o = conv_arrays(o)
        o = o.replace('AUH DXB SHJ AJM UAQ RAK FUJ', ' '.join(c for c, _, _ in R)).replace('AUH|DXB|SHJ|AJM|UAQ|RAK|FUJ', '|'.join(c for c, _, _ in R))
        if o != s:
            open(p, 'w', encoding='utf-8').write(o); print('converted', f)
