# superset-i18n-es

Traducción completa al castellano de [Apache Superset](https://superset.apache.org/), mantenida fuera de la imagen oficial para poder aplicarla sin reconstruirla.

**Versión soportada: Superset 6.1.0.** Los catálogos de otra versión no son intercambiables: las cadenas nuevas saldrían en inglés (ver [Actualizar a una versión nueva](#actualizar-a-una-versión-nueva-de-superset)).

## Estado del catálogo

Catálogo `es` de 6.1.0, partiendo del de upstream (4 597 entradas, 3 883 traducidas, 530 `fuzzy` y 184 sin traducir):

| Resultado | Entradas |
| --- | --- |
| Traducciones firmes | 4 597 |
| `fuzzy` (dudosas; no se compilan y salen en inglés) | 0 |
| Sin traducir | 0 |

Además se han corregido 12 traducciones erróneas de upstream (placeholders, espacios al borde y dos textos de error). El detalle está en [`CHANGELOG.md`](CHANGELOG.md).

> **Aviso de calidad:** las 714 cadenas nuevas o `fuzzy` de upstream las ha traducido y revisado un modelo de lenguaje, no un hablante nativo. La [revisión automática](#revisión-automática) detecta con fiabilidad medida los errores formales, de glosario, de ortografía y de texto sin traducir, pero **no** los errores de sentido ni de naturalidad. Las correcciones son bienvenidas (ver [Contribuir](#contribuir)).

## Qué incluye

| Ruta | Contenido |
| --- | --- |
| `versiones/<v>/es/LC_MESSAGES/messages.po` | Fuente editable. `messages.original.po` es el de upstream, para comparar |
| `dist/<v>/es/LC_MESSAGES/` | `messages.mo` (backend) y `messages.json` (frontend), compilados y versionados para desplegar sin Node |
| `compose/` | Override de Docker Compose y fragmento de `superset_config.py` |
| `docs/` | Guías de instalación |
| `scripts/` | Extracción, revisión automática, validación, compilación y migración entre versiones |
| `lint/` | Configuración de la revisión: excepciones documentadas por motivo y vocabulario base |
| `review/` | Traducciones por lotes y listado de entradas dudosas |
| `glosario.csv` | Términos acordados (por ejemplo, Dashboard → «Panel de control») |

## Instalación rápida

La guía completa, con la instalación `pip` + `systemd` y con Docker Compose, está en [`docs/instalar-traduccion-es-superset-6.1.0.md`](docs/instalar-traduccion-es-superset-6.1.0.md). Para Docker con la imagen oficial y el procedimiento de actualizaciones: [`docs/docker-imagen-oficial-y-actualizaciones.md`](docs/docker-imagen-oficial-y-actualizaciones.md).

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

## Revisión automática

Cada cambio del catálogo pasa por varias capas antes de compilarse y en CI (`.github/workflows/revision.yml`):

| Capa | Qué comprueba | Tipo |
| --- | --- | --- |
| 1. Estructura | Placeholders, espacios en los extremos, dos formas de plural | Determinista |
| 2. Glosario | Cada término de `glosario.csv` se traduce como se acordó (con plurales y formas cortas aceptadas) | Determinista |
| 3. Restos en inglés | Traducciones idénticas al original, frases o fragmentos en inglés, fragmentos copiados del `msgid` | Heurística |
| 3b. Ortografía | Palabras desconocidas para el diccionario Hunspell `es`, salvo las del vocabulario base revisado (`lint/vocabulario.txt`) | Diccionario |
| 6. Cobertura de la interfaz | Textos visibles de una instancia real que no están en el catálogo o salen en inglés (`scripts/recolectar_textos.js` + `scripts/cobertura_ui.py`) | Empírica, manual |

Las entradas `fuzzy` no se compilan: una cadena dudosa sale en inglés en lugar de mal traducida.

### Qué detecta, medido

`scripts/probar_inyeccion.py` corrompe a propósito entradas reales del catálogo y mide qué porcentaje detecta cada capa. Resultado con 150 entradas por tipo de error, 5 semillas distintas (mínimo y máximo):

| Error inyectado | Capa | Tasa de detección |
| --- | --- | --- |
| Se elimina o se renombra un placeholder | Estructura | 100 % |
| Espacio sobrante al final; plural con una sola forma | Estructura | 100 % |
| Término del glosario sustituido por otro | Glosario | 100 % |
| Traducción idéntica al original | Restos en inglés | 100 % |
| Mitad de la frase en inglés | Restos en inglés + ortografía | 95,3 – 98,7 % |
| Dos letras intercambiadas en una palabra | Ortografía | 98,7 – 100 % |
| Dos palabras pegadas sin espacio | Ortografía | 94,7 – 98,7 % |
| **Se omite parte del texto** | — | **0 %** |
| **Se pone la traducción de otra cadena** | — | **35 – 42 %** (solo cuando casualmente cambian los placeholders) |

Estas tasas se miden sobre errores sintéticos y de un tipo concreto: no son la tasa de error del catálogo. Sirven para saber qué puede detectar la revisión y para que CI avise si una capa se degrada (cada capa tiene un umbral mínimo).

### Qué no detecta

- **Errores de sentido:** omisiones, inversiones o traducciones fluidas pero equivocadas. Requieren una comparación semántica (retrotraducción o un juez con rúbrica) que no está implementada.
- **Naturalidad y tono:** «hace un día modificado» pasa todas las capas.
- **Término mal traducido en una sola aparición:** la capa de glosario comprueba que el término aparezca, no que lo haga siempre.
- **Cadenas del propio Superset que no pasan por `t()`** y los textos de Ant Design (por ejemplo, la paginación «1-10 of 10», «Previous Page»): no están en el catálogo y no se pueden traducir desde aquí.
- **Inglés de una o dos palabras sin palabras vacías** y sin diccionario: lo cubre solo la ortografía, y solo si no está en el vocabulario base.

La revisión baja la dependencia de una persona, pero no la elimina: sigue haciendo falta una muestra revisada por un humano para acotar el error residual de lo que estas capas no ven.

### Excepciones y vocabulario

Los falsos positivos revisados se registran por motivo en `lint/excepciones_glosario.json` y `lint/excepciones_ingles.json`, y las palabras válidas que el diccionario no conoce en `lint/vocabulario.txt`. Añade una entrada solo tras comprobarla y con su motivo.

### Cobertura de la interfaz

Con una instancia de Superset en castellano y la sesión iniciada:

1. Ejecuta `scripts/recolectar_textos.js` en la consola del navegador en cada página que quieras revisar y guarda cada resultado como un `.json`.
2. `python3 scripts/cobertura_ui.py versiones/6.1.0/es/LC_MESSAGES/messages.po pagina1.json pagina2.json`

No se ejecuta en CI porque necesita una instancia en marcha. Los textos recolectados pueden contener datos tuyos: no los subas al repositorio.

## Desarrollo

Requisitos: Python 3 con [Babel](https://babel.pocoo.org/) (`pip install -r requirements.txt`) y Node.js (para `po2json`, `prettier` y el corrector ortográfico).

```bash
pip install -r requirements.txt
(cd tools && npm ci)                                          # una vez
python3 scripts/revisar.py versiones/6.1.0/es/LC_MESSAGES/messages.po
python3 scripts/probar_inyeccion.py versiones/6.1.0/es/LC_MESSAGES/messages.po
scripts/compilar.sh 6.1.0                                     # revisa y regenera dist/
```

`compilar.sh` ejecuta primero la revisión y no compila si falla; después genera `messages.mo` y `messages.json` (sin las entradas `fuzzy`). La compilación es reproducible: CI regenera `dist/` y falla si no coincide con lo versionado. `pybabel compile` muestra 3 avisos de entradas de upstream (`% of total` y similares) que no afectan al resultado.

## Actualizar a una versión nueva de Superset

1. Obtener el `es/LC_MESSAGES/messages.po` del tag nuevo (el de upstream).
2. Fusionar con las traducciones existentes:

   ```bash
   python3 -I scripts/migrar.py \
     --previo versiones/<anterior>/es/LC_MESSAGES/messages.po \
     --upstream <po-nuevo> \
     --salida versiones/<nueva>/es/LC_MESSAGES/messages.po
   ```

3. Traducir las cadenas sin traducir, revisar las `fuzzy`, ejecutar `scripts/revisar.py` y compilar.
4. Actualizar la ruta de versión en `compose/compose.override.yml`.

## Contribuir

Las propuestas se hacen sobre el `.po`:

1. Parte de la rama `develop`, no de `main`: `feat/*` para cambios nuevos y `fix/*` para correcciones.
2. Respeta el [glosario](glosario.csv) y las [pautas de traducción de Superset](https://superset.apache.org/developer-docs/contributing/translation-guide/): no traduzcas nombres de producto ni cadenas que lee una máquina, y conserva los placeholders.
3. Ejecuta `scripts/revisar.py` y `scripts/compilar.sh` antes de abrir la pull request; CI repite las mismas comprobaciones.

## Licencia y atribución

Distribuido bajo la [licencia Apache 2.0](LICENSE.md). Este proyecto es una obra derivada de los catálogos de traducción de Apache Superset, publicados por The Apache Software Foundation con esa misma licencia; la atribución figura en [`NOTICE`](NOTICE).

Apache, Apache Superset y el logotipo de Apache son marcas de The Apache Software Foundation. Este proyecto es independiente y no está afiliado ni respaldado por la Apache Software Foundation.
