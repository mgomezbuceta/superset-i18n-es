import json, sys
from babel.messages.pofile import read_po
src, out = sys.argv[1], sys.argv[2]
with open(src,'rb') as f: cat = read_po(f, locale='es')
items=[]
for m in cat:
    if not m.id: continue
    pl = isinstance(m.id, tuple)
    s = m.string
    empty = (not s) if not pl else all(not x for x in s)
    if not (empty or m.fuzzy): continue
    items.append({
        "id": m.id if not pl else list(m.id),
        "cur": s if not pl else list(s),
        "estado": "sin_traducir" if empty else "fuzzy",
        "ctx": m.auto_comments + m.user_comments,
    })
json.dump(items, open(out,'w'), ensure_ascii=False, indent=0)
print(len(items), sum(1 for i in items if i["estado"]=="sin_traducir"), sum(1 for i in items if i["estado"]=="fuzzy"), sum(1 for i in items if isinstance(i["id"],list)))
