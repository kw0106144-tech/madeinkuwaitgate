#!/usr/bin/env python3
"""No page address of the platform shows a file extension (khaled 2026-12-22, a standing rule for every platform):
/tenders.html -> /tenders, /home.html and /index.html -> /.
  python3 deploy/clean_urls.py <built site> [<functions/_gen>]     rewrites every internal link of the build
  python3 deploy/clean_urls.py --source <file> ...                  the same on source files (the Functions, once)
The generator's sources may go on naming a page by its file (href="tenders.html"): this step cleans what is published, so a page added
later is clean too, and deploy/check.py refuses a build that still links a page with its extension. The old addresses keep working:
functions/_middleware.js answers them with one 301. Links to other sites are never touched."""
import os, re, sys
DOM = 'madeinkuwaitgate.com/'

def cleaner(pages):
    names = '|'.join(sorted(map(re.escape, set(pages) | {'home', 'index'}), key=len, reverse=True))
    # (a name right after «/» is a path: whose, the text before the slash says)
    rx = re.compile(r'(/|(?<![\w.%/-]))(' + names + r')\.html(?=\?\w|(?![\w.*?\\]))')
    def sub(m):
        s, a = m.string, m.start()
        slash, name = m.group(1), m.group(2)
        if slash:
            before = s[max(0, a - 60):a]
            own = before.endswith(DOM[:-1]) or before.endswith('.pages.dev') or before.endswith('SITE}') or before.endswith('origin}')
            # a path of another site («https://x.com/contact.html», «…/en/contact.html»): not ours
            if not own and before and (before[-1].isalnum() or before[-1] in '-_~/%.'): return m.group(0)
        if name in ('home', 'index'): return '/'
        return slash + name
    return lambda t: rx.sub(sub, t)

def page_names(out):
    return [f[:-5] for f in os.listdir(out) if f.endswith('.html')]

if __name__ == '__main__':
    if sys.argv[1] == '--source':
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
        names = set(re.findall(r"^PAGES\['([a-z0-9-]+)'\]", '\n'.join(open(os.path.join(root, f), encoding='utf-8').read() for f in os.listdir(root) if f.endswith('.py')), re.M)) | {'company', 'market', 'dashboard', 'pay', 'pay-admin', 'admin', 'advisor', 'opportunity', 'news', 'videos', 'event', 'events'}
        fn = cleaner(names); files = sys.argv[2:]
    else:
        out = sys.argv[1]; fn = cleaner(page_names(out)); files = []
        for d in sys.argv[1:]:
            for r, _, fs in os.walk(d):
                files += [os.path.join(r, f) for f in fs if f.endswith(('.html', '.js', '.json', '.txt', '.xml', '.webmanifest'))]
    n = 0
    for p in files:
        t = open(p, encoding='utf-8').read(); u = fn(t)
        if u != t: open(p, 'w', encoding='utf-8').write(u); n += 1
    print('clean addresses: %d files of %d' % (n, len(files)))
