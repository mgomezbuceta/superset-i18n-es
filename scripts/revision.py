"""Controles automáticos de calidad del catálogo .po (capas 1 a 3 de la revisión automática).

Capa 1  estructura: placeholders, espacios en extremos, formas de plural.
Capa 2  glosario: cada término de glosario.csv debe traducirse como se acordó.
Capa 3  restos en inglés: traducciones idénticas al original o escritas en inglés.

Este módulo solo contiene la lógica; se usa desde revisar.py y probar_inyeccion.py.
Las capas 4 y 5 (retrotraducción y juez con rúbrica) no están implementadas."""
import csv
import json
import os
import re
import subprocess
import sys

from babel.messages.pofile import read_po

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validar import problemas as problemas_estructura  # noqa: E402

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
LINT = os.path.join(RAIZ, 'lint')

# ---------------------------------------------------------------- catálogo

def cargar_catalogo(ruta):
    return read_po(open(ruta, 'rb'), locale='es')


def entradas(cat, incluir_fuzzy=False):
    """Devuelve (clave, en, es, indice_forma) por cada forma traducida. clave = msgid (o singular)."""
    for m in cat:
        if not m.id or (m.fuzzy and not incluir_fuzzy):
            continue
        if isinstance(m.id, tuple):
            cadenas = m.string if isinstance(m.string, (tuple, list)) else (m.string,)
            if not any(cadenas):
                continue
            for i, en in enumerate(m.id):
                es = cadenas[i] if i < len(cadenas) else ''
                yield m.id[0], en, es, i
        else:
            if m.string:
                yield m.id, m.id, m.string, 0


# ---------------------------------------------------------------- capa 1

def problemas_plural(clave, n_formas):
    return [] if n_formas == 2 else [f'plural con {n_formas} formas (el castellano tiene 2)']


def revisar_estructura(cat):
    out = []
    for m in cat:
        if not m.id or m.fuzzy:
            continue
        if isinstance(m.id, tuple):
            cadenas = m.string if isinstance(m.string, (tuple, list)) else (m.string,)
            if any(cadenas):
                for p in problemas_plural(m.id[0], len(cadenas)):
                    out.append(('estructura', m.id[0], '', p))
    for clave, en, es, _ in entradas(cat):
        for p in problemas_estructura(en, es):
            out.append(('estructura', clave, es, p))
    return out


# ---------------------------------------------------------------- capa 2

PREPOSICIONES = {'de', 'del', 'para', 'en', 'por', 'con'}


def _plural_palabra(p):
    if not p or p.isupper() or not p[-1].isalpha():
        return p
    b = p.lower()
    if b.endswith('ón'):
        return p[:-2] + 'ones'
    if b.endswith('z'):
        return p[:-1] + 'ces'
    if b[-1] in 'aeiouáéíóú' and b[-1] not in 'áéíóú':
        return p + 's'
    if b.endswith('s'):
        return p
    return p + 'es'


def variantes_castellano(termino):
    """Forma singular y plural del término (se pluralizan las palabras anteriores a la primera preposición)."""
    palabras = termino.split()
    plural = []
    antes = True
    for p in palabras:
        if p.lower() in PREPOSICIONES:
            antes = False
        plural.append(_plural_palabra(p) if antes else p)
    return {termino, ' '.join(plural)}


def _patron_ingles(termino):
    t = re.escape(termino)
    alternativas = [t + r'(?:s|es)?']
    if termino.lower().endswith('y'):
        alternativas.append(re.escape(termino[:-1]) + 'ies')
    return re.compile(r'(?<![A-Za-z0-9_])(?:' + '|'.join(alternativas) + r')(?![A-Za-z0-9_])', re.I)


_CODIGO = re.compile(r'\S*://\S*|`[^`]*`|%\([^)]+\)[sdif]|\{\{[^}]+\}\}|\{[A-Za-z_][A-Za-z0-9_]*\}')


def sin_codigo(texto):
    return _CODIGO.sub(' ', texto)


class Termino:
    def __init__(self, ingles, castellano, exacto, alias=()):
        self.ingles = ingles
        self.castellano = castellano
        self.exacto = exacto
        formas = set()
        for f in (castellano, *alias):
            formas |= variantes_castellano(f)
        self.patron_en = _patron_ingles(ingles)
        self.patron_es = re.compile(
            r'(?<!\w)(?:' + '|'.join(re.escape(v) for v in sorted(formas)) + r')(?!\w)',
            re.I | re.U)

    def aplica(self, en):
        if self.exacto:
            return bool(self.patron_en.fullmatch(en.strip()))
        return bool(self.patron_en.search(sin_codigo(en)))

    def cumple(self, es):
        return bool(self.patron_es.search(es))


def cargar_config(nombre):
    ruta = os.path.join(LINT, nombre)
    return json.load(open(ruta, encoding='utf8')) if os.path.exists(ruta) else {}


def cargar_excepciones(nombre):
    """Lee lint/<nombre>: {"grupos": [{"motivo": "...", "msgids": [...]}]} y devuelve el conjunto de msgids."""
    cfg = cargar_config(nombre)
    return {m for g in cfg.get('grupos', []) for m in g['msgids']}


def cargar_glosario(ruta=None):
    ruta = ruta or os.path.join(RAIZ, 'glosario.csv')
    cfg = cargar_config('glosario_config.json')
    exactos = {t.lower() for t in cfg.get('solo_exacto', [])}
    ignorar = {t.lower() for t in cfg.get('ignorar', [])}
    alias = {k.lower(): v for k, v in cfg.get('alias_aceptados', {}).items()}
    terminos = []
    for fila in csv.DictReader(open(ruta, encoding='utf8')):
        en = fila['ingles'].strip()
        if not en or en.lower() in ignorar:
            continue
        nota = fila['castellano']
        es = en if '(no se traduce)' in nota else re.sub(r'\s*\(.*?\)\s*$', '', nota).strip()
        terminos.append(Termino(en, es, en.lower() in exactos, alias.get(en.lower(), ())))
    return terminos


def problemas_glosario(en, es, terminos, excepciones=()):
    if en in excepciones:
        return []
    return [f'«{t.ingles}» debería traducirse «{t.castellano}»'
            for t in terminos if t.aplica(en) and not t.cumple(es)]


def revisar_glosario(cat, terminos=None):
    terminos = terminos if terminos is not None else cargar_glosario()
    excepciones = cargar_excepciones('excepciones_glosario.json')
    out = []
    for clave, en, es, _ in entradas(cat):
        for p in problemas_glosario(en, es, terminos, excepciones):
            out.append(('glosario', clave, es, p))
    return out


# ---------------------------------------------------------------- capa 3

EN_PALABRAS = set(
    'the of and to is for with you your are this that be can will not or in on by as at from if it an all '
    'please have was were been their them its into more only than then when where which while who what '
    'how why also but so we our do does did should would could may might other any each such these those '
    'there here use used using select selected enter choose click'.split())
ES_PALABRAS = set(
    'el la los las de del que en y un una unos unas por para con se su sus es son o al lo como más pero sin '
    'sobre entre este esta estos estas ese esa cuando donde desde hasta ya muy también si ser está están han '
    'ha fue puede pueden debe deben tu tus te nos mi'.split())

_QUITAR = re.compile(r'%\([^)]+\)[sdif]|%[sdif]|\{\{[^}]+\}\}|\{[A-Za-z_][A-Za-z0-9_]*\}|<[^>]+>|&[a-z]+;')
_PALABRA = re.compile(r"[A-Za-zÁÉÍÓÚáéíóúñÑüÜ']+")


def _palabras(texto):
    return _PALABRA.findall(_QUITAR.sub(' ', texto))


def _parece_nombre_propio(p):
    # siglas, CamelCase, identificadores
    return p.isupper() or (any(c.isupper() for c in p[1:])) or '_' in p


def _fragmento_copiado(en, es):
    """Fragmento de ≥2 palabras seguidas, en minúsculas y con alguna palabra vacía inglesa, idéntico en el original.
    Sirve para pillar frases cortas sin traducir («has a dataset») que la lista de palabras no ve."""
    pe = [p.lower() for p in _palabras(en)]
    ps = _palabras(es)
    bajas = [p.lower() for p in ps]
    conjunto = {tuple(pe[i:i + 2]) for i in range(len(pe) - 1)}
    for i in range(len(bajas) - 1):
        par = tuple(bajas[i:i + 2])
        if (par in conjunto and all(p.islower() and len(p) >= 2 and p.isalpha() for p in ps[i:i + 2])
                and any(p in EN_PALABRAS for p in par) and not any(p in ES_PALABRAS for p in par)):
            return ' '.join(ps[i:i + 2])
    return None


def problemas_ingles(en, es, excepciones=()):
    if en in excepciones:
        return []
    pals = _palabras(es)
    if not pals:
        return []
    if es.strip() == en.strip():
        candidatas = [p for p in pals if len(p) >= 3 and p.islower()]
        if candidatas:
            return ['traducción idéntica al original (sin traducir)']
        return []
    bajas = [p.lower() for p in pals]
    n_en = sum(p in EN_PALABRAS for p in bajas)
    n_es = sum(p in ES_PALABRAS for p in bajas)
    if len(pals) >= 3 and n_en >= 2 and n_en > n_es and n_en / len(pals) >= 0.25:
        return [f'parece inglés ({n_en} palabras inglesas frente a {n_es} españolas)']
    # fragmento en inglés dentro de una frase en castellano: ventana de 5 palabras con ≥2 inglesas y ninguna española
    for i in range(max(1, len(bajas) - 4)):
        v = bajas[i:i + 5]
        if len(v) >= 4 and sum(p in EN_PALABRAS for p in v) >= 2 and not any(p in ES_PALABRAS for p in v):
            return ['contiene un fragmento en inglés: «' + ' '.join(pals[i:i + 5]) + '»']
    copiado = _fragmento_copiado(en, es)
    if copiado:
        return [f'contiene un fragmento copiado del original: «{copiado}»']
    return []


def revisar_ingles(cat):
    excepciones = cargar_excepciones('excepciones_ingles.json')
    out = []
    for clave, en, es, _ in entradas(cat):
        for p in problemas_ingles(en, es, excepciones):
            out.append(('ingles', clave, es, p))
    return out


# ---------------------------------------------------------------- capa 3b: ortografía

def _palabras_para_ortografia(es):
    texto = re.sub(r'<[^>]+>|&[a-z]+;', ' ', sin_codigo(es))
    # se omiten identificadores (con «_» o dígitos pegados) y se evalúa solo texto corrido
    for p in re.findall(r"(?<![\w.@/-])[A-Za-zÁÉÍÓÚáéíóúñÑüÜ]{3,}(?![\w@/-])", texto):
        if p.isupper() or any(c.isupper() for c in p[1:]):
            continue  # siglas y CamelCase
        yield p


def cargar_vocabulario():
    ruta = os.path.join(LINT, 'vocabulario.txt')
    if not os.path.exists(ruta):
        return set()
    return {l.strip().lower() for l in open(ruta, encoding='utf8') if l.strip() and not l.startswith('#')}


def palabras_desconocidas(palabras):
    """Consulta al diccionario Hunspell es (tools/ortografia.mjs). Exige `npm ci` en tools/."""
    script = os.path.join(RAIZ, 'tools', 'ortografia.mjs')
    if not os.path.isdir(os.path.join(RAIZ, 'tools', 'node_modules', 'nspell')):
        raise RuntimeError('Falta el corrector: ejecuta (cd tools && npm ci)')
    r = subprocess.run(['node', script], input=json.dumps(sorted(set(palabras))),
                       capture_output=True, text=True, cwd=os.path.join(RAIZ, 'tools'))
    if r.returncode != 0:
        raise RuntimeError('Falló el corrector ortográfico: ' + r.stderr.strip()[:300])
    return set(json.loads(r.stdout))


def revisar_ortografia(cat):
    vocabulario = cargar_vocabulario()
    donde = {}
    for clave, en, es, _ in entradas(cat):
        for p in set(_palabras_para_ortografia(es)):
            donde.setdefault(p, []).append((clave, es))
    desconocidas = palabras_desconocidas(donde)
    return [('ortografia', clave, es, f'palabra desconocida «{w}»')
            for w in sorted(desconocidas) if w.lower() not in vocabulario
            for clave, es in donde[w]]


CAPAS = {'estructura': revisar_estructura, 'glosario': revisar_glosario, 'ingles': revisar_ingles,
         'ortografia': revisar_ortografia}


def revisar(cat, capas=None):
    out = []
    for nombre in (capas or CAPAS):
        out.extend(CAPAS[nombre](cat))
    return out
