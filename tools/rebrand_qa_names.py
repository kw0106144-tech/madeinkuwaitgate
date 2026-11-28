# Step 3 of the Qatar conversion: in the server code (functions/**/*.js, *.mjs) the assistants' visible names come from
# config/assistants.mjs through functions/_lib/names.js. tools/rebrand_qa.py left tokens (@@ASSISTANT_AR@@ …) in the source; here a
# small JavaScript lexer turns each token, by where it stands, into
#   - a string:            "… " + N.assistant.ar + " …"      (single / double quotes)
#   - a template literal:  `… ${N.assistant.ar} …`
#   - a comment or regex:  the plain name (comments are documentation; a regex matches the name as written today)
# and adds `import { NAMES as N } from "<relative>/_lib/names.js";` to every file that needs it. Run once (repo root).
import os, re, sys, json
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
cfg = open(B + 'config/assistants.mjs', encoding='utf-8').read()
C = json.loads(cfg[cfg.index('{', cfg.index('export default')):cfg.rindex('}') + 1])
TOK = {'ASSISTANT_AR': ('assistant', 'ar'), 'ASSISTANT_EN': ('assistant', 'en'), 'ADVISOR_AR': ('advisor', 'ar'), 'ADVISOR_EN': ('advisor', 'en')}
RX = re.compile(r'@@(ASSISTANT_AR|ASSISTANT_EN|ADVISOR_AR|ADVISOR_EN)@@')
PLAIN = lambda m: C[TOK[m.group(1)][0]][TOK[m.group(1)][1]]
EXPR = lambda m: 'N.%s.%s' % TOK[m.group(1)]
REGEX_PREV = set('(,=:[!&|?{};+-*%<>~^') | {''}

def convert(src):
    out, i, n, used = [], 0, len(src), False
    stack = []          # template nesting: each entry = brace depth inside ${ }
    prev = ''           # last significant code character (regex detection)
    while i < n:
        c = src[i]
        if src.startswith('//', i):
            j = src.find('\n', i); j = n if j < 0 else j
            out.append(RX.sub(PLAIN, src[i:j])); i = j; continue
        if src.startswith('/*', i):
            j = src.find('*/', i + 2); j = n if j < 0 else j + 2
            out.append(RX.sub(PLAIN, src[i:j])); i = j; continue
        if c in '"\'':
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == '\\' else 1
            body = src[i + 1:j]
            if RX.search(body):
                used = True
                parts = RX.split(body)          # text, tok, text, tok, …
                seg = []
                for k, p in enumerate(parts):
                    if k % 2: seg.append('N.%s.%s' % TOK[p])
                    elif p: seg.append(c + p + c)
                out.append('(' + ' + '.join(seg) + ')' if len(seg) > 1 else (seg[0] if seg else c + c))
            else:
                out.append(src[i:j + 1])
            i = j + 1; prev = c; continue
        if c == '`' or (c == '}' and stack and stack[-1] == 0):
            if c == '}': stack.pop()
            j = i + 1; buf = []
            while j < n and src[j] != '`':
                if src[j] == '\\': buf.append(src[j:j + 2]); j += 2; continue
                if src.startswith('${', j): break
                buf.append(src[j]); j += 1
            text = ''.join(buf)
            if RX.search(text): used = True
            out.append(c + RX.sub(lambda m: '${' + EXPR(m) + '}', text))
            if j < n and src.startswith('${', j):
                out.append('${'); stack.append(0); i = j + 2; prev = '{'; continue
            out.append('`'); i = j + 1; prev = '`'; continue
        if c == '/' and prev in REGEX_PREV or (c == '/' and re.search(r'(return|typeof|case|in)\s*$', ''.join(out[-3:]))):
            # a regex literal
            j = i + 1; cls = False
            while j < n:
                if src[j] == '\\': j += 2; continue
                if src[j] == '[': cls = True
                elif src[j] == ']': cls = False
                elif src[j] == '/' and not cls: break
                elif src[j] == '\n': break
                j += 1
            if j < n and src[j] == '/':
                j += 1
                while j < n and src[j].isalpha(): j += 1
                out.append(RX.sub(PLAIN, src[i:j])); i = j; prev = 'a'; continue
        if stack:
            if c == '{': stack[-1] += 1
            elif c == '}': stack[-1] -= 1
        out.append(c)
        if not c.isspace(): prev = c if not (c.isalnum() or c in '_$') else 'a'
        i += 1
    return ''.join(out), used

def add_import(s, path):
    rel = os.path.relpath(B + 'functions/_lib/names.js', os.path.dirname(path))
    rel = rel if rel.startswith('.') else './' + rel
    line = 'import { NAMES as N } from "%s";\n' % rel
    if line in s: return s
    m = list(re.finditer(r'(?m)^import [^\n]*;\n', s))
    k = m[-1].end() if m else 0
    if not m:  # after a leading comment block
        h = re.match(r'(\s*(?://[^\n]*\n|/\*.*?\*/\s*\n))*', s, re.S); k = h.end() if h else 0
    return s[:k] + line + s[k:]

if __name__ == '__main__':
    for root, _, files in os.walk(B + 'functions'):
        if '/_gen' in root: continue
        for f in files:
            if not f.endswith(('.js', '.mjs')) or f == 'names.js': continue
            p = os.path.join(root, f); s = open(p, encoding='utf-8').read()
            if not RX.search(s): continue
            o, used = convert(s)
            if used: o = add_import(o, p)
            open(p, 'w', encoding='utf-8').write(o); print('converted', p[len(B):], '(import)' if used else '')
