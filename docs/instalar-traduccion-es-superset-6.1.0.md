# Instalar la traducción al castellano en una instancia nueva de Apache Superset 6.1.0

Guía para aplicar el catálogo `es` de este repositorio (`superset-i18n-es`) a una instancia de Superset **6.1.0**, sin modificar la imagen oficial en el caso de Docker.

## Estado de la verificación

| Despliegue | Estado |
| --- | --- |
| Instalación `pip` + `systemd` + `gunicorn` | Probado en una instancia real de 6.1.0 (interfaz, SQL Lab, rol Public) |
| Docker Compose sobre `apache/superset:6.1.0` | **No probado en un contenedor real.** Verificado en el código de 6.1.0 y con `docker compose config` |

Antes de usarlo en producción, pruébalo en una instancia de desarrollo y revisa la traducción con un hablante nativo: la ha traducido y revisado un modelo. No quedan entradas `fuzzy` ni sin traducir. Las entradas `fuzzy` que aparezcan en el futuro no se compilan y se muestran en inglés.

## Contenido del repositorio que se necesita

| Fichero | Uso |
| --- | --- |
| `dist/6.1.0/es/LC_MESSAGES/messages.mo` | Catálogo del backend (Flask-Babel) |
| `dist/6.1.0/es/LC_MESSAGES/messages.json` | Catálogo del frontend (jed 1.x) |
| `versiones/6.1.0/es/LC_MESSAGES/messages.po` | Fuente editable (opcional en destino) |

Si los `.mo` y `.json` no existen, se generan con `scripts/compilar.sh 6.1.0` (requiere Python con Babel, Node, `po2json` y `prettier`; ver `README.md`).

## Cómo funciona

- El backend lee `superset/translations/es/LC_MESSAGES/messages.mo`.
- El frontend descarga `messages.json` desde `/superset/language_pack/es/`, que sirve el fichero de esa misma carpeta.
- El idioma por defecto lo fija `BABEL_DEFAULT_LOCALE`. En 6.1.0, `LANGUAGES` vale `{}` por defecto, así que conviene declararlo.

## Opción A. Instalación `pip` (probada)

Las rutas son de ejemplo; ajústalas a tu instancia.

### 1. Localizar la carpeta de traducciones

```bash
T=$(/ruta/al/venv/bin/python -c "import superset,os;print(os.path.dirname(superset.__file__))")/translations/es/LC_MESSAGES
echo "$T"
```

### 2. Copia de seguridad de los ficheros originales

```bash
mkdir -p ~/superset-i18n-backup
cp --update=none "$T"/messages.json "$T"/messages.mo "$T"/messages.po ~/superset-i18n-backup/
cp --update=none /ruta/a/superset_config.py ~/superset-i18n-backup/superset_config.py
```

### 3. Instalar el catálogo

```bash
cd /ruta/a/superset-i18n-es
cp dist/6.1.0/es/LC_MESSAGES/messages.json dist/6.1.0/es/LC_MESSAGES/messages.mo "$T"/
cp versiones/6.1.0/es/LC_MESSAGES/messages.po "$T"/
```

Comprueba que los tamaños coinciden con los del repositorio (en la compilación actual: `messages.json` 455 726 B y `messages.mo` 438 244 B).

### 4. Configuración

Añade al `superset_config.py` existente, sin sustituirlo. Si ya definías `BABEL_DEFAULT_LOCALE` o `LANGUAGES`, reemplaza esas líneas:

```python
BABEL_DEFAULT_LOCALE = "es"

LANGUAGES = {
    "es": {"flag": "es", "name": "Español"},
    "en": {"flag": "us", "name": "English"},
}

# Necesario para que la pantalla de login (usuario anónimo) pueda descargar
# el paquete de idioma. Ver el apartado "Pantalla de login".
AUTH_ROLE_PUBLIC = "Public"
```

### 5. Permiso del rol Public

`/superset/language_pack/<lang>/` exige el permiso `can language pack on Superset`. Compruébalo en **Settings → List Roles**: el rol **Public** debe tenerlo. En la instancia probada ya lo tenía. Si no, añádelo desde la edición del rol.

### 6. Reiniciar

```bash
sudo systemctl restart superset
```

### 7. Verificar

Ver el apartado [Verificación](#verificación).

## Opción B. Docker Compose sobre la imagen oficial (no probada en contenedor)

La traducción se monta como volumen de solo lectura; no hay que construir una imagen nueva.

### 1. Fichero `compose.override.yml`

```yaml
x-i18n-es: &i18n-es
  - ${SUPERSET_I18N_ES_DIR:?Define SUPERSET_I18N_ES_DIR con la ruta absoluta de superset-i18n-es}/dist/6.1.0/es/LC_MESSAGES:/app/superset/translations/es/LC_MESSAGES:ro

services:
  superset:
    volumes: *i18n-es
  superset-worker:
    volumes: *i18n-es
  superset-worker-beat:
    volumes: *i18n-es
```

Docker Compose combina los `volumes` de los ficheros por ruta de montaje en el contenedor, de modo que se conservan los montajes del compose base. Ajusta los nombres de servicio a los de tu compose.

### 2. Configuración

Añade el fragmento del apartado 4 de la Opción A a tu `superset_config.py` (el que ya montas en el contenedor). El repositorio incluye `compose/superset_config_i18n.py` con las dos primeras variables.

### 3. Permiso del rol Public

Igual que en el apartado 5 de la Opción A.

### 4. Arrancar

```bash
export SUPERSET_I18N_ES_DIR=/ruta/absoluta/a/superset-i18n-es
docker compose -f docker-compose.yml -f compose.override.yml config   # revisar el resultado
docker compose -f docker-compose.yml -f compose.override.yml up -d --force-recreate
```

Para fijar la imagen, el ciclo de vida del despliegue y las actualizaciones futuras, ver [`docker-imagen-oficial-y-actualizaciones.md`](docker-imagen-oficial-y-actualizaciones.md).

### Limitación con la imagen oficial

La imagen oficial se construye con `BUILD_TRANSLATIONS=false`, que elimina de moment-timezone los idiomas distintos del inglés. Algunos formatos de fecha pueden seguir en inglés. No lo he comprobado; la única solución sería construir una imagen propia con `BUILD_TRANSLATIONS=true`.

## Pantalla de login

La pantalla de login la ve un usuario anónimo y el frontend descarga el paquete de idioma desde una ruta protegida. Sin `AUTH_ROLE_PUBLIC` y el permiso en Public, el login se queda en inglés aunque el resto de la aplicación esté traducido.

Consecuencias de activarlo:

- Cualquier visitante sin sesión puede descargar el JSON de traducciones, que no es información sensible.
- Todo permiso que se añada al rol Public se aplicará también a los anónimos. Mantén ese rol con el permiso `can language pack on Superset` y nada más.
- Comprobado en la instancia probada: tras el cambio, `/superset/welcome/` redirige al login y `/api/v1/dashboard/` devuelve 401.

Si prefieres no abrir ese acceso, omite `AUTH_ROLE_PUBLIC`: el login quedará en inglés y el resto en castellano.

## Verificación

1. **Paquete de idioma sin sesión** (solo si activaste `AUTH_ROLE_PUBLIC`):

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" http://HOST:8088/superset/language_pack/es/
   ```

   Debe devolver `200`.

2. **Paquete de idioma con sesión.** Con la sesión iniciada, abre `/superset/language_pack/es/` en el navegador. Debe aparecer `"lang": "es"` y, entre las entradas, «Delete theme» → «Eliminar tema». Si ves «Eliminar plantilla» o «AND» → «aleatorio», estás sirviendo el catálogo oficial.

3. **Interfaz.** Inicio, SQL Lab y el editor de gráficos en castellano; «Dashboards» aparece como «Paneles de control».

4. **Correos e informes.** Envía un informe de prueba y revisa asunto y cuerpo.

## Problemas conocidos y soluciones

| Síntoma | Causa | Solución |
| --- | --- | --- |
| La interfaz sigue en inglés tras reiniciar | La sesión guarda `locale = en` | Cerrar sesión y volver a entrar, o borrar las cookies del sitio |
| Se ven traducciones antiguas | El paquete de idioma se sirve con `Cache-Control: max-age=31536000` | Recarga forzada (Ctrl+Shift+R) |
| El login sigue en inglés | Falta `AUTH_ROLE_PUBLIC` o el permiso en Public | Ver [Pantalla de login](#pantalla-de-login) |
| Alguna cadena sigue en inglés | No existe en el catálogo de upstream o no pasa por `t()` | Añadirla al `.po` y recompilar; si no usa `t()`, requiere parchear el código |
| `pybabel compile` muestra 3 avisos | Tres entradas de upstream con `python-format` (`% of total` y similares) | Sin efecto en el `.mo` |

Cadenas detectadas sin traducir o mejorables: «Select schema» no existe en el catálogo de upstream, y «hace un día modificado» (inicio) tiene un orden poco natural.

## Reversión

Instalación `pip`: copia de vuelta los ficheros de `~/superset-i18n-backup/` a `$T` y a la ruta del `superset_config.py`, y reinicia el servicio.

Docker: elimina el `compose.override.yml` (o los volúmenes `i18n`), quita las variables añadidas a `superset_config.py` y ejecuta `docker compose up -d --force-recreate`.

## Actualizaciones

- **Actualizar Superset con `pip`** sobrescribe los ficheros de `site-packages`; hay que repetir el paso 3 de la Opción A.
- **Otra versión de Superset:** no reutilices los ficheros de 6.1.0. Ejecuta `scripts/migrar.py` con el `.po` de upstream de la nueva versión, valida con `scripts/validar.py`, compila con `scripts/compilar.sh <versión>` y revisa las cadenas nuevas. El procedimiento está en el `README.md`.

## Referencias

- [Guía de traducción de Superset](https://superset.apache.org/developer-docs/contributing/translation-guide/)
- [Docker Compose: combinar ficheros](https://docs.docker.com/compose/how-tos/multiple-compose-files/merge/)
- Código de Superset 6.1.0: `superset/translations/utils.py`, `superset/views/core.py` (`language_pack`), `superset-frontend/src/preamble.ts`.
