import json, re, sys, glob
from babel.messages.pofile import read_po, write_po
base, out = sys.argv[1], sys.argv[2]
cat = read_po(open(base,'rb'), locale='es')
dud = set(json.load(open('review/dudosas.json')))
trad = {}
for f in sorted(glob.glob('review/trad_*.json')):
    trad.update({int(k): v for k, v in json.load(open(f)).items()})

pend = []
for m in cat:
    if not m.id: continue
    pl = isinstance(m.id, tuple)
    s = m.string
    empty = (not s) if not pl else all(not x for x in s)
    if empty or m.fuzzy: pend.append(m)
assert len(pend) == 714, len(pend)
missing = [i for i in range(len(pend)) if i not in trad]
assert not missing, f"sin traducir: {missing[:10]}"

PH = re.compile(r'%\([^)]+\)[sdif]|%[sdif]|\{\{[^}]+\}\}|\{[A-Za-z_][A-Za-z0-9_]*\}')
errs = []
def check(i, en, es):
    if sorted(PH.findall(en)) != sorted(PH.findall(es)):
        errs.append((i, 'placeholders', en, es))
    if (en[:1].isspace()) != (es[:1].isspace()) or (en[-1:].isspace()) != (es[-1:].isspace()):
        errs.append((i, 'espacios en extremos', en, es))
    if en.endswith('\n') != es.endswith('\n') or en.startswith('\n') != es.startswith('\n'):
        errs.append((i, 'saltos en extremos', en, es))
for i, m in enumerate(pend):
    t = trad[i]
    if isinstance(m.id, tuple):
        if not (isinstance(t, list) and len(t) == 2):
            errs.append((i, 'plural: se esperan 2 formas', m.id, t)); continue
        for k in (0, 1): check(i, m.id[k], t[k])
        m.string = tuple(t)
    else:
        if not isinstance(t, str) or not t.strip():
            errs.append((i, 'vacía', m.id, t)); continue
        check(i, m.id, t)
        m.string = t
    if i in dud:
        m.flags.add('fuzzy')
    else:
        m.flags.discard('fuzzy')
if errs:
    for e in errs: print(e)
    sys.exit(f"{len(errs)} errores de validación")
with open(out, 'wb') as f:
    write_po(f, cat, width=76, no_location=True, include_previous=True, sort_output=False)
print("aplicadas", len(pend), "dudosas (siguen fuzzy):", len(dud))
