"""Aplica correcciones puntuales {msgid: msgstr} a un .po de msgid simple (sin plural)."""
import json, sys
from babel.messages.pofile import read_po, write_po
ruta, correcciones = sys.argv[1], json.load(open(sys.argv[2], encoding='utf8'))
cat = read_po(open(ruta, 'rb'), locale='es')
hechas = 0
for m in cat:
    if isinstance(m.id, str) and m.id in correcciones:
        m.string = correcciones[m.id]; m.flags.discard('fuzzy'); hechas += 1
assert hechas == len(correcciones), (hechas, len(correcciones))
with open(ruta, 'wb') as f:
    write_po(f, cat, width=76, no_location=True, include_previous=True)
print("correcciones aplicadas:", hechas)
