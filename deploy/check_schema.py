"""Refuses a schema/*.sql file that could change or remove data. The workflow applies every file to the live D1 database on
each deploy, so a file may only hold CREATE TABLE / CREATE [UNIQUE] INDEX / CREATE TRIGGER ... IF NOT EXISTS and INSERT OR IGNORE.
    python3 deploy/check_schema.py schema"""
import os, re, sys

d = sys.argv[1] if len(sys.argv) > 1 else 'schema'
bad = []
files = sorted(f for f in os.listdir(d) if f.endswith('.sql')) if os.path.isdir(d) else []
for f in files:
    sql = open(os.path.join(d, f), encoding='utf-8').read()
    sql = re.sub(r'--[^\n]*', '', sql)                       # line comments
    sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.S)           # block comments
    sql = re.sub(r"'(?:[^']|'')*'", "''", sql)                # string literals
    for st in [s.strip() for s in sql.split(';') if s.strip()]:
        u = re.sub(r'\s+', ' ', st.upper())
        ok = (re.match(r'^CREATE (TABLE|(UNIQUE )?INDEX|TRIGGER|VIEW) IF NOT EXISTS ', u)
              or u.startswith('INSERT OR IGNORE INTO '))
        if not ok or re.search(r'\b(DROP|DELETE|UPDATE|ALTER|REPLACE|TRUNCATE|ATTACH|DETACH|PRAGMA)\b', u.split(' BEGIN ', 1)[0] if u.startswith('CREATE TRIGGER') else u):
            bad.append('%s: %s' % (f, u[:120]))
if bad:
    print('schema: REFUSED (only CREATE ... IF NOT EXISTS and INSERT OR IGNORE are allowed)\n  ' + '\n  '.join(bad)); sys.exit(1)
print('schema: OK, %d file(s): %s' % (len(files), ', '.join(files)))
