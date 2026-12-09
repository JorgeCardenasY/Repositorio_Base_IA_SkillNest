# registro_prompts.py

**Ubicación:** [`src/registro_prompts.py`](../../src/registro_prompts.py)

## Qué hace

Guarda cada versión del prompt de sistema con su huella SHA-256, quién la cambió, cuándo y por qué, y permite ver el cambio exacto entre dos versiones con `difflib`. Resuelve una pregunta que un string suelto en el código no puede responder: **¿qué prompt exacto generó esta respuesta problemática?**

Las dos versiones registradas son reales: la primera es el prompt que hoy está en `prompts/banco.py` para el Hotel Amaru; la segunda agrega la delimitación del contexto y la instrucción anti-inyección del Bloque 31, que ya corre en `src/logging_rag.py`.

## Uso

```bash
python src/registro_prompts.py
```

Salida real (las dos huellas, la vigente y el diff palabra por palabra, recortado):

```
638058878df6 - version original, tal como esta en prompts/banco.py
907d6f695e74 - delimita el contexto y agrega instruccion anti-inyeccion (Bloque 31)
ultima version activa: 907d6f695e74
huellas distintas? True
--- version_anterior
+++ version_nueva
@@ -6,3 +6,51 @@
 Amaru
 de
 Arica.
+Responde
+solo
+con
+datos
+del
+contexto
+entregado;
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `huella_prompt()` | 12 caracteres de SHA-256: el mismo patrón de huella que el Bloque 31 |
| `RegistroDePrompts.registrar()` | Agrega una versión con nombre, huella, texto, autor, fecha, nota, modelo y parámetros |
| `RegistroDePrompts.ultima()` | La última registrada es la vigente: el orden de alta es el historial |
| `diff_prompts()` | `unified_diff` sobre las dos versiones, separadas en palabras |
| `construir_registro()` | Devuelve el registro con las dos versiones reales del prompt del hotel |

## Ojo con

- **`modelo` y `parametros` son opcionales en la firma, pero registrarlos importa:** un prompt afinado para un modelo no se comporta igual en otro, y sin ese dato el registro no dice contra qué se validó.
- **El diff parte por palabras, no por líneas:** así se ve el cambio en un prompt que es un párrafo. La contrapartida es que una línea del diff no es una frase completa.
- **La huella identifica, no protege:** 12 caracteres de SHA-256 bastan para correlacionar versiones y no para reconstruir el texto, que se guarda completo en el registro.
- **El registro vive en memoria:** `construir_registro()` recrea las dos versiones en cada ejecución. Lo que persiste es `docs/registro_supervision.jsonl`, que anota las decisiones de activación, no las versiones.

Atte.-</br>
_Jorge Cárdenas Yañez_
