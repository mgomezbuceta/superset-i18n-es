"""Fase 3: lleva nuestra traducción de una versión de Superset a la siguiente sin perder trabajo.

Parte del catálogo es de la versión NUEVA (el de upstream, ya sincronizado con su messages.pot) y
le aplica nuestras traducciones de la versión PREVIA:
  - entrada con la misma cadena en inglés y traducción nuestra revisada (no fuzzy) -> gana la nuestra;
  - entrada nuestra dudosa (fuzzy)                                                  -> gana la de upstream si es firme;
  - cadena nueva o cambiada                                                         -> queda como la dejó upstream
    (vacía o fuzzy) y se lista para revisar.
Uso: python3 -I scripts/migrar.py --previo A.po --upstream B.po --salida C.po
"""
import argparse, shutil, os
from babel.messages.pofile import read_po, write_po

def vacia(m):
    s = m.string
    return (not s) if isinstance(m.id, str) else all(not x for x in s)

ap = argparse.ArgumentParser()
ap.add_argument('--previo', required=True); ap.add_argument('--upstream', required=True)
ap.add_argument('--salida', required=True)
a = ap.parse_args()

previo = read_po(open(a.previo, 'rb'), locale='es')
nuevo = read_po(open(a.upstream, 'rb'), locale='es')
n_nuestras = n_upstream = 0
for m in nuevo:
    if not m.id: continue
    p = previo.get(m.id, m.context)
    if p is None or vacia(p): continue
    if not p.fuzzy:
        if tuple(p.string if not isinstance(p.string, str) else [p.string]) != tuple(m.string if not isinstance(m.string, str) else [m.string]) or m.fuzzy:
            m.string = p.string; m.flags.discard('fuzzy'); n_nuestras += 1
    elif vacia(m) or m.fuzzy:
        m.string = p.string; m.flags.add('fuzzy')   # sigue pendiente de revisión

os.makedirs(os.path.dirname(a.salida), exist_ok=True)
shutil.copyfile(a.upstream, os.path.join(os.path.dirname(a.salida), 'messages.original.po'))
with open(a.salida, 'wb') as f:
    write_po(f, nuevo, width=76, no_location=True, include_previous=True, sort_output=False)

tot = firmes = fz = sin = 0
for m in nuevo:
    if not m.id: continue
    tot += 1
    if vacia(m): sin += 1
    elif m.fuzzy: fz += 1
    else: firmes += 1
print(f"total {tot} | firmes {firmes} | fuzzy {fz} | sin traducir {sin} | sobrescritas con las nuestras {n_nuestras}")
print("Siguiente paso: traducir las sin traducir, revisar las fuzzy, scripts/validar.py y scripts/compilar.sh")
