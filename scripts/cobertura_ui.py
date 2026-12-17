"""Capa 6: cobertura de la interfaz. Compara los textos visibles de una instancia con el catálogo.

Entrada: uno o más JSON generados con scripts/recolectar_textos.js ({"pagina": ..., "textos": [...]}).
Clasifica cada texto:
  traducido        coincide con una traducción del catálogo
  en_ingles        coincide con un msgid que SÍ está traducido: se está mostrando en inglés pese a todo
                   (paquete de idioma sin cargar, sesión en otro idioma o cadena que no pasa por t())
  ausente          parece inglés y no está en el catálogo: cadena que falta o que no se puede traducir
  sin_clasificar   datos del usuario, números, nombres propios... (no se informa)

Uso: python3 scripts/cobertura_ui.py catalogo.po pagina1.json [pagina2.json ...] [--json informe.json]
Código de salida 1 si hay textos «en_ingles» o «ausente»."""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revision  # noqa: E402

PH = re.compile(r'%\([^)]+\)[sdif]|%[sdif]|\{\{[^}]+\}\}|\{[A-Za-z_][A-Za-z0-9_]*\}')


def norm(t):
    return re.sub(r'\s+', ' ', t).strip()


def plantilla(texto):
    """Convierte una cadena con placeholders en una expresión regular."""
    partes = PH.split(norm(texto))
    return re.compile('^' + '.+?'.join(re.escape(p) for p in partes) + '$', re.S)


def tiene_texto_literal(cadena, minimo=6):
    """Una plantilla casi sin texto fuera de los placeholders («%s - %s») coincidiría con cualquier cosa."""
    return sum(c.isalpha() for c in PH.sub('', cadena)) >= minimo


def indices(cat):
    traducidos, ingles_con_traduccion, plantillas_es, plantillas_en = set(), set(), [], []
    for clave, en, es, _ in revision.entradas(cat):
        n_en, n_es = norm(en), norm(es)
        if PH.search(en):
            if tiene_texto_literal(es):
                plantillas_es.append(plantilla(es))
            if tiene_texto_literal(en):
                plantillas_en.append(plantilla(en))
        else:
            ingles_con_traduccion.add(n_en)
        traducidos.add(n_es)
    return traducidos, ingles_con_traduccion, plantillas_es, plantillas_en


def parece_ingles(t):
    pals = [p.lower() for p in revision._palabras(t)]
    n_en = sum(p in revision.EN_PALABRAS for p in pals)
    n_es = sum(p in revision.ES_PALABRAS for p in pals)
    return n_en >= 1 and n_en > n_es


def clasificar(texto, idx):
    traducidos, en_trad, pl_es, pl_en = idx
    t = norm(texto)
    if t in traducidos or any(p.match(t) for p in pl_es):
        return 'traducido'
    if t in en_trad or any(p.match(t) for p in pl_en):
        return 'en_ingles'
    if parece_ingles(t):
        return 'ausente'
    return 'sin_clasificar'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('po')
    ap.add_argument('paginas', nargs='+')
    ap.add_argument('--json')
    a = ap.parse_args()
    idx = indices(revision.cargar_catalogo(a.po))
    informe, total = [], {'traducido': 0, 'en_ingles': 0, 'ausente': 0, 'sin_clasificar': 0}
    for ruta in a.paginas:
        d = json.load(open(ruta, encoding='utf8'))
        for t in d['textos']:
            c = clasificar(t, idx)
            total[c] += 1
            if c in ('en_ingles', 'ausente'):
                informe.append({'pagina': d['pagina'], 'clase': c, 'texto': t})
    for h in informe:
        print(f"[{h['clase']}] {h['pagina']}: {h['texto'][:120]!r}")
    print('\n' + ', '.join(f'{k}: {v}' for k, v in total.items()))
    if a.json:
        json.dump(informe, open(a.json, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    return 1 if informe else 0


if __name__ == '__main__':
    sys.exit(main())
