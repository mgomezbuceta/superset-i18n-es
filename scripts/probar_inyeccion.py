"""Prueba de inyección de errores: mide qué porcentaje de errores provocados detecta cada capa.

Se toman entradas reales del catálogo, se corrompen de una forma concreta y se comprueba si la capa
correspondiente las marca. La tasa de detección es la garantía real de la revisión automática.

Uso: python3 scripts/probar_inyeccion.py catalogo.po [--n 150] [--semilla 1]
Código de salida 1 si alguna mutación cubierta queda por debajo de su umbral.
Las mutaciones «no cubiertas» solo se informan: requieren las capas 4 y 5 (no implementadas)."""
import argparse
import copy
import random
import re
import sys
import os

from babel.messages.catalog import Catalog

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revision  # noqa: E402

PH = re.compile(r'%\([^)]+\)[sdif]|%[sdif]|\{\{[^}]+\}\}|\{[A-Za-z_][A-Za-z0-9_]*\}')
FRASE_EN = 'Please select the value of this field before you continue to the next step'


def simples(cat):
    return [m for m in cat if m.id and isinstance(m.id, str) and m.string and not m.fuzzy]


def plurales(cat):
    return [m for m in cat if m.id and isinstance(m.id, tuple) and not m.fuzzy
            and isinstance(m.string, (tuple, list)) and all(m.string)]


# Cada mutación recibe (mensaje copiado, glosario) y devuelve True si pudo aplicarla.

def quitar_placeholder(m, _):
    ph = PH.findall(m.string)
    if not ph:
        return False
    m.string = m.string.replace(ph[0], '', 1)
    return True


def renombrar_placeholder(m, _):
    nombrados = [p for p in PH.findall(m.string) if p.startswith('%(')]
    if not nombrados:
        return False
    m.string = m.string.replace(nombrados[0], nombrados[0][:-2] + 'x' + nombrados[0][-2:], 1)
    return True


def espacio_extremo(m, _):
    if m.string[-1:].isspace():
        return False
    m.string += ' '
    return True


def plural_incompleto(m, _):
    m.string = (m.string[0],)
    return True


def termino_incorrecto(m, terminos):
    for t in terminos:
        if t.aplica(m.id) and t.cumple(m.string):
            nuevo = t.patron_es.sub('elemento', m.string)
            if nuevo != m.string:
                m.string = nuevo
                return True
    return False


def resto_ingles(m, _):
    if not any(len(p) >= 3 and p.islower() for p in revision._palabras(m.id)):
        return False
    m.string = m.id
    return True


def mezcla_ingles(m, _):
    pals = m.string.split()
    en = m.id.split()
    if len(pals) < 4 or len(en) < 4:
        return False
    m.string = ' '.join(pals[:len(pals) // 2] + en[len(en) // 2:])
    return True


def typo_ortografico(m, _):
    cand = [p for p in revision._palabras_para_ortografia(m.string) if len(p) >= 6]
    if not cand:
        return False
    p = cand[0]
    i = len(p) // 2
    if p[i] == p[i + 1]:
        return False
    mal = p[:i] + p[i + 1] + p[i] + p[i + 2:]
    m.string = m.string.replace(p, mal, 1)
    return True


def palabras_pegadas(m, _):
    # error del tipo «segurode»: se pegan dos palabras consecutivas
    mo = re.search(r'(?<![\w])([a-záéíóúñ]{4,}) ([a-záéíóúñ]{3,})(?![\w])', m.string)
    if not mo:
        return False
    m.string = m.string[:mo.start()] + mo.group(1) + mo.group(2) + m.string[mo.end():]
    return True


def omitir_frase(m, _):
    partes = re.split(r'(?<=[.;:])\s+', m.string)
    if len(partes) < 2:
        return False
    m.string = partes[0]
    return True


def significado_ajeno(m, _, _otras=[]):
    return False  # se trata aparte (necesita otra entrada)


# nombre, función, población, capas que deben detectarlo, umbral (None = solo informativo), descripción
MUTACIONES = [
    ('quitar_placeholder', quitar_placeholder, simples, ['estructura'], 0.99, 'se elimina un placeholder'),
    ('renombrar_placeholder', renombrar_placeholder, simples, ['estructura'], 0.99, '%(x)s pasa a %(xx)s'),
    ('espacio_extremo', espacio_extremo, simples, ['estructura'], 0.99, 'espacio sobrante al final'),
    ('plural_incompleto', plural_incompleto, plurales, ['estructura'], 0.99, 'plural con una sola forma'),
    ('termino_incorrecto', termino_incorrecto, simples, ['glosario'], 0.95, 'término del glosario sustituido'),
    ('resto_ingles', resto_ingles, simples, ['ingles'], 0.99, 'traducción idéntica al original'),
    ('mezcla_ingles', mezcla_ingles, simples, ['ingles', 'ortografia'], 0.90, 'mitad de la frase en inglés'),
    ('typo_ortografico', typo_ortografico, simples, ['ortografia'], 0.90, 'dos letras intercambiadas'),
    ('palabras_pegadas', palabras_pegadas, simples, ['ortografia'], 0.90, 'dos palabras sin espacio'),
    ('omitir_frase', omitir_frase, simples, [], None, 'se omite parte del texto (no cubierto)'),
]


def medir(cat, terminos, n, rng, nombre, f, poblacion, capas):
    excepciones = (revision.cargar_excepciones('excepciones_glosario.json')
                   | revision.cargar_excepciones('excepciones_ingles.json'))
    candidatas = [m for m in poblacion(cat) if (m.id if isinstance(m.id, str) else m.id[0]) not in excepciones]
    rng.shuffle(candidatas)
    mini = Catalog(locale='es')
    aplicadas = []
    for m in candidatas:
        if len(aplicadas) >= n:
            break
        c = copy.deepcopy(m)
        if f(c, terminos):
            mini[c.id] = c
            aplicadas.append(c.id if isinstance(c.id, str) else c.id[0])
    if not aplicadas:
        return 0, 0
    detectadas = set()
    if capas:
        for capa in capas:
            for _, clave, _, _ in revision.CAPAS[capa](mini):
                detectadas.add(clave)
    return len(aplicadas), len(detectadas & set(aplicadas))


def significado_ajeno_medir(cat, n, rng):
    """Intercambia la traducción por la de otra entrada. Ninguna capa determinista debería verlo
    (salvo coincidencias de placeholders); se informa para dejar claro el límite."""
    ms = simples(cat)
    rng.shuffle(ms)
    mini = Catalog(locale='es')
    ids = []
    for a, b in zip(ms[:n], ms[n:2 * n]):
        c = copy.deepcopy(a)
        c.string = b.string
        mini[c.id] = c
        ids.append(c.id)
    det = {clave for capa in ('estructura', 'glosario', 'ingles') for _, clave, _, _ in revision.CAPAS[capa](mini)}
    return len(ids), len(det & set(ids))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('po')
    ap.add_argument('--n', type=int, default=150)
    ap.add_argument('--semilla', type=int, default=1)
    a = ap.parse_args()

    cat = revision.cargar_catalogo(a.po)
    terminos = revision.cargar_glosario()
    rng = random.Random(a.semilla)
    fallos = 0
    print(f'{"mutación":<22} {"capa":<11} {"aplicadas":>9} {"detectadas":>10} {"tasa":>7}  umbral')
    for nombre, f, poblacion, capas, umbral, desc in MUTACIONES:
        total, det = medir(cat, terminos, a.n, rng, nombre, f, poblacion, capas)
        tasa = det / total if total else 0.0
        if umbral is None:
            marca = 'informativo'
        else:
            ok = total > 0 and tasa >= umbral
            marca = f'{umbral:.0%} ' + ('OK' if ok else 'FALLA')
            fallos += 0 if ok else 1
        print(f'{nombre:<22} {",".join(capas) or "-":<11} {total:>9} {det:>10} {tasa:>7.1%}  {marca}   ({desc})')
    total, det = significado_ajeno_medir(cat, a.n, rng)
    print(f'{"significado_ajeno":<22} {"1-3":<11} {total:>9} {det:>10} {det / total if total else 0:>7.1%}  informativo   '
          '(traducción de otra cadena; requiere capas 4-5)')
    return 1 if fallos else 0


if __name__ == '__main__':
    sys.exit(main())
