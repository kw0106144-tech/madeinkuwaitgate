"""Checks a built folder before it is uploaded to Cloudflare Pages.
Refuses: too many files, a file over 25 MiB, a secret-looking value, an empty home page."""
import os, re, sys

out = sys.argv[1]
LIMIT_FILES, LIMIT_BYTES = 20000, 25 * 1024 * 1024
SECRET = re.compile(rb'(sk-[A-Za-z0-9_-]{24,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|cfut_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)')
errors, n = [], 0
for d, _, fs in os.walk(out):
    for f in fs:
        p = os.path.join(d, f); n += 1
        size = os.path.getsize(p)
        if size > LIMIT_BYTES:
            errors.append('too big (%d MiB): %s' % (size // 1048576, os.path.relpath(p, out)))
        if f.endswith(('.html', '.js', '.json', '.txt', '.xml', '.css', '.webmanifest')):
            with open(p, 'rb') as fh:
                if SECRET.search(fh.read()):
                    errors.append('secret-looking value: ' + os.path.relpath(p, out))
if n > LIMIT_FILES:
    errors.append('too many files: %d' % n)
idx = os.path.join(out, 'index.html')
if not os.path.exists(idx) or os.path.getsize(idx) < 5000:
    errors.append('index.html is missing or empty')
if errors:
    print('check: REFUSED\n  ' + '\n  '.join(errors)); sys.exit(1)
print('check: OK, %d files' % n)
