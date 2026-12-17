# superset-i18n-es

Traducción completa al castellano de [Apache Superset](https://superset.apache.org/), mantenida fuera de la imagen oficial para poder aplicarla sin reconstruirla.

**Versión soportada: Superset 6.1.0.** Los catálogos de otra versión no son intercambiables: las cadenas nuevas saldrían en inglés (ver [Actualizar a una versión nueva](#actualizar-a-una-versión-nueva-de-superset)).

## Estado del catálogo

Catálogo `es` de 6.1.0, partiendo del de upstream (4 597 entradas, 3 883 traducidas, 530 `fuzzy` y 184 sin traducir):

| Resultado | Entradas |
| --- | --- |
| Traducciones firmes | 4 588 |
| `fuzzy` (dudosas, pendientes de decisión) | 9 |
| Sin traducir | 0 |

Además se han corregido 12 traducciones erróneas de upstream (placeholders, espacios al borde y dos textos de error). El detalle está en [`CHANGELOG.md`](CHANGELOG.md).

> **Aviso de calidad:** las 714 cadenas nuevas o `fuzzy` las ha traducido y revisado un modelo de lenguaje, no un hablante nativo. Se recomienda una revisión humana antes de usarlo en producción o de proponerlo a upstream. Las correcciones son bienvenidas (ver [Contribuir](#contribuir)).

## Qué incluye

| Ruta | Contenido |
| --- | --- |
| `versiones/<v>/es/LC_MESSAGES/messages.po` | Fuente editable. `messages.original.po` es el de upstream, para comparar |
| `dist/<v>/es/LC_MESSAGES/` | `messages.mo` (backend) y `messages.json` (frontend), compilados y versionados para desplegar sin Node |
| `compose/` | Override de Docker Compose y fragmento de `superset_config.py` |
| `docs/` | Guías de instalación |
| `scripts/` | Extracción, validación, compilación y migración entre versiones |
| `review/` | Traducciones por lotes y listado de entradas dudosas |
| `glosario.csv` | Términos acordados (por ejemplo, Dashboard → «Panel de control») |

## Instalación rápida

La guía completa, con la instalación `pip` + `systemd` y con Docker Compose, está en [`docs/instalar-traduccion-es-superset-6.1.0.md`](docs/instalar-traduccion-es-superset-6.1.0.md).

En resumen:

1. Copiar `dist/6.1.0/es/LC_MESSAGES/messages.mo` y `messages.json` a `superset/translations/es/LC_MESSAGES/` (en Docker, montarlos como volumen de solo lectura).
2. En `superset_config.py`:

   ```python
   BABEL_DEFAULT_LOCALE = "es"
   LANGUAGES = {
       "es": {"flag": "es", "name": "Español"},
       "en": {"flag": "us", "name": "English"},
   }
   ```

3. Reiniciar Superset. Quien tenga una sesión abierta en inglés debe cerrarla y volver a entrar.
4. Opcional: para traducir también la pantalla de login hace falta `AUTH_ROLE_PUBLIC = "Public"` y el permiso `can language pack on Superset` en ese rol. Las implicaciones están en la guía.

### Qué está verificado

- **Instalación `pip` + `systemd`:** probada en una instancia real de 6.1.0 (interfaz, SQL Lab y rol Public).
- **Docker Compose:** **no probada en un contenedor real.** Está contrastada con el código de 6.1.0 y con `docker compose config`.
- Con la imagen oficial (`BUILD_TRANSLATIONS=false`), algunos formatos de fecha pueden seguir en inglés. No está comprobado; solo una imagen propia lo resolvería.

## Desarrollo

Requisitos: Python 3 con [Babel](https://babel.pocoo.org/), Node.js (para `po2json` y `prettier`).

```bash
(cd tools && npm ci)                                          # una vez
python3 -I scripts/validar.py versiones/6.1.0/es/LC_MESSAGES/messages.po
scripts/compilar.sh 6.1.0                                     # valida y regenera dist/
```

`validar.py` comprueba placeholders (`%s`, `%(nombre)s`, `{nombre}`), espacios al borde y las dos formas de plural del castellano. `compilar.sh` genera `messages.mo` y `messages.json`; `pybabel compile` muestra 3 avisos de entradas de upstream (`% of total` y similares) que no afectan al resultado.

## Actualizar a una versión nueva de Superset

1. Obtener el `es/LC_MESSAGES/messages.po` del tag nuevo (el de upstream).
2. Fusionar con las traducciones existentes:

   ```bash
   python3 -I scripts/migrar.py \
     --previo versiones/<anterior>/es/LC_MESSAGES/messages.po \
     --upstream <po-nuevo> \
     --salida versiones/<nueva>/es/LC_MESSAGES/messages.po
   ```

3. Traducir las cadenas sin traducir, revisar las `fuzzy`, validar y compilar.
4. Actualizar la ruta de versión en `compose/compose.override.yml`.

## Contribuir

Las propuestas se hacen sobre el `.po`:

1. Parte de la rama `develop`, no de `main`: `feat/*` para cambios nuevos y `fix/*` para correcciones.
2. Respeta el [glosario](glosario.csv) y las [pautas de traducción de Superset](https://superset.apache.org/developer-docs/contributing/translation-guide/): no traduzcas nombres de producto ni cadenas que lee una máquina, y conserva los placeholders.
3. Ejecuta `scripts/validar.py` y `scripts/compilar.sh` antes de abrir la pull request.

## Licencia y atribución

Distribuido bajo la [licencia Apache 2.0](LICENSE.md). Este proyecto es una obra derivada de los catálogos de traducción de Apache Superset, publicados por The Apache Software Foundation con esa misma licencia; la atribución figura en [`NOTICE`](NOTICE).

Apache, Apache Superset y el logotipo de Apache son marcas de The Apache Software Foundation. Este proyecto es independiente y no está afiliado ni respaldado por la Apache Software Foundation.
