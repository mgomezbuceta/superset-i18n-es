"""Ejecuta las capas automáticas de revisión sobre un catálogo .po.

Uso: python3 scripts/revisar.py catalogo.po [--capas estructura,glosario,ingles] [--json informe.json]
Código de salida 1 si alguna capa encuentra problemas en entradas traducidas no `fuzzy`."""
import argparse
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revision  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('po')
    ap.add_argument('--capas', default=','.join(revision.CAPAS))
    ap.add_argument('--json')
    a = ap.parse_args()

    cat = revision.cargar_catalogo(a.po)
    capas = a.capas.split(',')
    hallazgos = revision.revisar(cat, capas)

    por_capa = collections.Counter(h[0] for h in hallazgos)
    for capa, clave, es, motivo in hallazgos:
        print(f'[{capa}] {motivo}\n    EN: {clave[:110]!r}\n    ES: {es[:110]!r}')
    print()
    for capa in capas:
        print(f'{capa:<11} {por_capa.get(capa, 0)} problemas')
    if a.json:
        json.dump([dict(capa=c, msgid=k, msgstr=e, motivo=m) for c, k, e, m in hallazgos],
                  open(a.json, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    return 1 if hallazgos else 0


if __name__ == '__main__':
    sys.exit(main())
