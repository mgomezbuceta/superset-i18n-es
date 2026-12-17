# Añadir al final de tu superset_config.py existente (no sustituirlo).
# Verificado contra Superset 6.1.0 y Flask-AppBuilder 5.0.2:
#  - Flask-AppBuilder toma el idioma de session["locale"] y, si no existe, de BABEL_DEFAULT_LOCALE.
#  - LANGUAGES solo valida el parámetro _l_ y rellena el selector de idioma.
BABEL_DEFAULT_LOCALE = "es"
LANGUAGES = {
    "es": {"flag": "es", "name": "Español"},
    "en": {"flag": "us", "name": "English"},
}
