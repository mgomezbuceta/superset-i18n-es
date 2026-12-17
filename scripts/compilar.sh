#!/usr/bin/env bash
# Compila el catálogo es de una versión de Superset a los dos formatos que usa la aplicación:
#   messages.mo   -> backend (Flask-Babel)
#   messages.json -> frontend (po2json, formato jed1.x, igual que superset-frontend/scripts/po2json.sh)
# Uso: scripts/compilar.sh 6.1.0
set -euo pipefail
VERSION="${1:?Uso: scripts/compilar.sh <version>  (p. ej. 6.1.0)}"
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PO="$RAIZ/versiones/$VERSION/es/LC_MESSAGES/messages.po"
DEST="$RAIZ/dist/$VERSION/es/LC_MESSAGES"
BIN="$RAIZ/tools/node_modules/.bin"

[ -f "$PO" ] || { echo "No existe $PO" >&2; exit 1; }
[ -x "$BIN/po2json" ] || { echo "Falta ejecutar: (cd tools && npm ci)" >&2; exit 1; }

# 1. Revisión automática previa: estructura, glosario, restos en inglés y ortografía.
#    Falla (y no compila) si encuentra problemas en entradas traducidas.
python3 "$RAIZ/scripts/revisar.py" "$PO"

mkdir -p "$DEST"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/es/LC_MESSAGES"; cp "$PO" "$TMP/es/LC_MESSAGES/messages.po"

# 2. Backend. Las entradas `fuzzy` NO se compilan: una cadena dudosa sale en inglés, no mal traducida.
#    Los avisos que quedan son entradas de upstream con el flag python-format ("% of total", etc.).
pybabel compile -d "$TMP" -l es -D messages || true
[ -f "$TMP/es/LC_MESSAGES/messages.mo" ] || { echo "No se generó messages.mo" >&2; exit 1; }
cp "$TMP/es/LC_MESSAGES/messages.mo" "$DEST/messages.mo"

# 3. Frontend (argumentos de po2json.sh de Superset 6.1.0, salvo --fuzzy: aquí no se incluyen las dudosas)
NODE_NO_WARNINGS=1 "$BIN/po2json" --domain superset --format jed1.x "$PO" "$DEST/messages.json"
NODE_NO_WARNINGS=1 "$BIN/prettier" --write "$DEST/messages.json" >/dev/null

chmod 644 "$DEST/messages.mo" "$DEST/messages.json"
python3 -I - "$DEST/messages.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding='utf8'))
ld = d['locale_data']['superset']
vacias = [k for k, v in ld.items() if k and (not v or all(not x for x in v))]
assert d['domain'] == 'superset' and not vacias, f"messages.json no válido (vacías: {len(vacias)})"
print(f"OK: {len(ld)-1} entradas en messages.json")
PY
ls -l "$DEST"
