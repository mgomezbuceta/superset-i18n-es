# Registro de cambios de la traducción al castellano

## Cadenas `fuzzy` restantes y guía de Docker — 2026-12-17
- Traducidas las 9 cadenas `fuzzy` que quedaban (`Blanks`, `Deckgl`, `Dttm`, `Last queried at`, `Pivot Mode`,
  `Pivots`, `Warehouse`, `pivoted_xlsx`, `to`) con las propuestas validadas por el mantenedor. Estado final de
  6.1.0: 4 597 firmes, 0 `fuzzy`, 0 sin traducir. `dist/` regenerado.
- Nueva guía `docs/docker-imagen-oficial-y-actualizaciones.md`: Docker con la imagen oficial fijada a 6.1.0 y
  procedimiento de actualizaciones (correcciones y nuevas versiones de Superset).
- `compose/superset_config_i18n.py` declara también `en` en `LANGUAGES`, igual que la guía.

## Revisión automática — 2026-12-17
Sobre el catálogo de 6.1.0:
- Nuevas capas automáticas (`scripts/revisar.py`): estructura, glosario, restos en inglés y ortografía (Hunspell).
  Se ejecutan antes de compilar y en CI. Detalle y tasas de detección medidas en el `README.md`.
- 16 correcciones detectadas por esas capas (`review/correcciones_revision_auto.json`). Las más graves:
  - «is linked to %s charts…» (borrar base de datos y conjunto de datos): la traducción repetía el nombre
    («La base de datos %s…») cuando Superset ya lo antepone, de modo que los `%s` se rellenaban con los
    números equivocados; además omitía el aviso sobre las pestañas de SQL Lab. Contenía «linkeado» y «segurode».
  - «Select dashboards»: «panales de control» (palabra existente, pero errónea).
  - «Report contents»: «Denunciar un contenido» en lugar de «Contenido del informe».
  - «dashboards» sin traducir en dos cadenas y tres marcadores de posición (`[Missing Dataset]`, etc.) sin traducir.
  - Términos del glosario: «Sparkline», «Save dataset», «Time Grain», «metric».
- **Las entradas `fuzzy` ya no se compilan** (`pybabel compile` sin `--use-fuzzy`, `po2json` sin `--fuzzy`). Una
  cadena dudosa sale en inglés en lugar de mal traducida. `dist/` se ha regenerado: `messages.json` pasa de
  4 597 a 4 588 entradas.
- Vocabulario base de la capa de ortografía (`lint/vocabulario.txt`) y excepciones documentadas por motivo
  (`lint/excepciones_*.json`).

## 6.1.0 — 2026-12-16
Punto de partida (catálogo `es` del tag 6.1.0): 4 597 cadenas; 3 883 traducidas, 530 `fuzzy`, 184 sin traducir.

Resultado:
- 4 588 cadenas firmes, 9 `fuzzy` pendientes de decisión, 0 sin traducir.
- 184 cadenas nuevas traducidas y 530 `fuzzy` revisadas una a una. Los `fuzzy` de upstream eran poco fiables
  (p. ej. «AND» → «aleatorio», «Account» → «recuento», «Theme» → «Hora/fecha»).
- 12 correcciones sobre traducciones de upstream que no eran `fuzzy` (`review/correcciones_upstream.json`):
  `%(rows)d rows returned` perdía el número de filas; «copy link» y «dashboard tabs» tenían un texto ajeno;
  el resto eran espacios sobrantes.
- Errores de `pybabel compile` sobre el catálogo: de 14 (original) a 3. Los 3 restantes son entradas de upstream
  con el flag `python-format` (`% calculation`, `% of parent`, `% of total`); no impiden generar el `.mo`.
- Validación de todo el catálogo (`scripts/validar.py`): 0 problemas.

Pendiente de revisión humana (siguen `fuzzy`, ver `review/dudosas.json`): `Blanks`, `Deckgl`, `Dttm`,
`Last queried at`, `Pivot Mode`, `Pivots`, `Warehouse`, `pivoted_xlsx`, `to`.

La revisión la ha hecho un modelo, no un hablante nativo del dominio: conviene una pasada humana antes de
enviar el catálogo a upstream.
