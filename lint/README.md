# lint/

Configuración de la revisión automática (`scripts/revision.py`).

| Fichero | Contenido |
| --- | --- |
| `glosario_config.json` | Términos que solo se exigen cuando el `msgid` es exactamente el término (`solo_exacto`), filas del glosario sin equivalente en cadenas (`ignorar`) y formas cortas válidas (`alias_aceptados`, p. ej. «panel» para Dashboard) |
| `excepciones_glosario.json` | `msgid` que incumplen el glosario a propósito, agrupados por motivo |
| `excepciones_ingles.json` | `msgid` cuya traducción coincide con el original o contiene inglés a propósito, agrupados por motivo |
| `vocabulario.txt` | Palabras válidas que el diccionario Hunspell `es` no conoce (nombres propios, términos técnicos, anglicismos de uso habitual) |

Añade una entrada solo después de comprobar que no es un error de traducción y escribe su motivo.
