"""Valida un catálogo .po: placeholders, espacios/saltos en extremos y formas de plural.
Uso: python3 -I scripts/validar.py catalogo.po [--incluir-fuzzy]
Sale con código 1 si encuentra problemas en entradas traducidas."""
import re, sys
from babel.messages.pofile import read_po

PH = re.compile(r'%\([^)]+\)[sdif]|%[sdif]|\{\{[^}]+\}\}|\{[A-Za-z_][A-Za-z0-9_]*\}')

def problemas(en, es):
    out = []
    if sorted(PH.findall(en)) != sorted(PH.findall(es)):
        out.append(f"placeholders: {PH.findall(en)} != {PH.findall(es)}")
    if en[:1].isspace() != es[:1].isspace() or en[-1:].isspace() != es[-1:].isspace():
        out.append("espacios en extremos")
    return out

def main(ruta, incluir_fuzzy):
    cat = read_po(open(ruta, 'rb'), locale='es')
    n = 0
    for m in cat:
        if not m.id: continue
        if m.fuzzy and not incluir_fuzzy: continue
        if isinstance(m.id, tuple):
            if not (isinstance(m.string, (tuple, list)) and len(m.string) == 2): 
                print("plural sin 2 formas:", m.id); n += 1; continue
            pares = zip(m.id, m.string)
        else:
            pares = [(m.id, m.string)]
        for en, es in pares:
            if not es: continue
            for p in problemas(en, es):
                n += 1
                print(f"- {p}\n    EN: {en[:110]!r}\n    ES: {es[:110]!r}")
    print(f"\n{n} problemas")
    return 1 if n else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1], '--incluir-fuzzy' in sys.argv))
