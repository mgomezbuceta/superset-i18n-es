# Docker con la imagen oficial y actualizaciones de la traducción

Complementa la [guía de instalación](instalar-traduccion-es-superset-6.1.0.md). Explica cómo desplegar el catálogo `es` sobre la imagen oficial `apache/superset` con `docker compose` y cómo se mantendrá en el tiempo.

> **Estado de verificación:** el despliegue con Docker **no se ha probado en un contenedor real**. Las rutas están contrastadas con el código de Superset 6.1.0 y con `docker compose config`. La instalación `pip` + `systemd` sí está probada en una instancia real.

## 1. Qué imagen usar

El 2026-12-16, el tag `latest` de `apache/superset` en Docker Hub apuntaba al mismo digest que `6.1.0` (`sha256:16b50bbe…`, publicado el 2026-09-07). Es decir, `latest` equivalía a 6.1.0. Compruébalo con `docker pull` antes de desplegar, porque puede haber cambiado.

**Fija la versión (`apache/superset:6.1.0`) y no uses `latest`.** El catálogo está atado a la versión de Superset: si un `pull` cambia `latest` a otra versión, las cadenas nuevas o modificadas saldrían en inglés sin ningún error visible. Para fijarla del todo se puede usar el digest (`apache/superset@sha256:…`).

## 2. Despliegue

El catálogo compilado se monta como volumen de solo lectura sobre la ruta que Superset ya lee; no se construye ninguna imagen.

```yaml
# compose.override.yml
x-i18n-es: &i18n-es
  - ${SUPERSET_I18N_ES_DIR:?Define SUPERSET_I18N_ES_DIR con la ruta absoluta de superset-i18n-es}/dist/6.1.0/es/LC_MESSAGES:/app/superset/translations/es/LC_MESSAGES:ro

services:
  superset:
    image: apache/superset:6.1.0
    volumes: *i18n-es
  superset-worker:
    image: apache/superset:6.1.0
    volumes: *i18n-es
  superset-worker-beat:
    image: apache/superset:6.1.0
    volumes: *i18n-es
```

Los tres servicios llevan el volumen porque el *worker* genera los textos de informes y alertas por correo. Ajusta los nombres de servicio a los de tu compose.

Configuración: añade a tu `superset_config.py` (el que ya usa el contenedor) el contenido de `compose/superset_config_i18n.py`: `BABEL_DEFAULT_LOCALE` y `LANGUAGES`. Montar ese fichero con otro nombre no basta: Superset solo importa `superset_config`, así que tendría que importarlo tu configuración.

Pasos:

```bash
export SUPERSET_I18N_ES_DIR=/ruta/absoluta/a/superset-i18n-es
docker compose -f docker-compose.yml -f compose.override.yml config      # revisar el resultado combinado
docker compose -f docker-compose.yml -f compose.override.yml up -d --force-recreate
docker compose exec superset ls -l /app/superset/translations/es/LC_MESSAGES   # deben verse messages.mo y messages.json
```

Después, cierra sesión y vuelve a entrar y recarga con Ctrl+Shift+R: el paquete de idioma se cachea un año en el navegador y las sesiones abiertas conservan su idioma.

**Pantalla de login.** Para traducirla hace falta `AUTH_ROLE_PUBLIC = "Public"` y el permiso `can language pack on Superset` en ese rol. Es un cambio de seguridad que debe decidirse de forma explícita; ver la guía de instalación.

**Sin verificar:** si la imagen trae ya compilado el `es` de upstream (en la instalación `pip` sí lo traía y se sobrescribe), y los formatos de fecha con `BUILD_TRANSLATIONS=false`.

## 3. Actualizaciones futuras

### A. Corregir una traducción (misma versión de Superset)

1. Rama `fix/*` desde `develop`.
2. Editar `versiones/6.1.0/es/LC_MESSAGES/messages.po`; ejecutar `scripts/revisar.py` y `scripts/compilar.sh 6.1.0`.
3. Pull request a `develop`. El CI repite la revisión y exige que `dist/` coincida con el `.po`.
4. Tras fusionar, en el servidor: `git pull` en el repositorio del catálogo y `docker compose up -d --force-recreate`. Hace falta reiniciar porque Superset carga el catálogo al arrancar.

Se recomienda etiquetar versiones del catálogo (por ejemplo `6.1.0-es.1`) y que el servidor siga la etiqueta, no la rama. Hoy no hay etiquetas.

### B. Nueva versión de Superset (por ejemplo 6.2.0)

1. Obtener el `es/LC_MESSAGES/messages.po` del tag nuevo de upstream.
2. Fusionar con lo traducido:

   ```bash
   python3 -I scripts/migrar.py \
     --previo versiones/6.1.0/es/LC_MESSAGES/messages.po \
     --upstream <po-nuevo> \
     --salida versiones/6.2.0/es/LC_MESSAGES/messages.po
   ```

3. Traducir las cadenas nuevas y revisar las `fuzzy`. Una cadena cuyo texto cambió en upstream cuenta como nueva.
4. Ejecutar `scripts/revisar.py` y `scripts/compilar.sh 6.2.0`. Pasar `scripts/cobertura_ui.py` contra una instancia 6.2.0 de pruebas.
5. Pull request. Al desplegar, cambiar **a la vez** la etiqueta de la imagen y la ruta `dist/6.2.0` del override. No se sube la imagen sin su catálogo.

Si se despliega una imagen nueva con el catálogo antiguo, no hay errores: las cadenas nuevas salen en inglés y las que cambiaron también.

### Límites

- `scripts/migrar.py` solo se ha usado con 6.1.0; no se ha probado entre dos versiones reales. La primera migración habrá que revisarla con cuidado.
- Las cadenas nuevas las traducirá un modelo. La revisión automática no detecta errores de sentido ni de naturalidad; solo una muestra revisada por una persona lo hace.
- No hay automatización que avise de una versión nueva de Superset. Un workflow programado que compare los tags de `apache/superset` con `versiones/` sería la forma de hacerlo; no está implementado.
