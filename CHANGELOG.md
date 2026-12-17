# Registro de cambios de la traducción al castellano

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
