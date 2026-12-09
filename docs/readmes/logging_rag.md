# logging_rag.py

**Ubicación:** [`src/logging_rag.py`](../../src/logging_rag.py)

## Qué hace

Instrumenta el flujo RAG con tres piezas: logging estructurado en JSON con un `trace_id` por consulta guardado en un `ContextVar`, registro del consumo real de la llamada al modelo (`usage_metadata`) y filtro de inyección sobre el contexto recuperado, aplicado antes de que los documentos lleguen al prompt.

La decisión que define el módulo es qué **no** se registra: ni la pregunta del huésped ni el contenido de los documentos. Se guardan su longitud y su huella SHA-256, que bastan para auditar la traza y no exponen la conversación ni el corpus.

## Uso

```bash
python src/logging_rag.py
```

Salida real (cuatro líneas JSON y el recuento; el consumo se registra con un `AIMessage` armado a mano, sin llamar a la API):

```
{"ts": "...", "level": "INFO", "msg": "consulta recibida", "trace_id": "trace-1bfeb94f", "evento": "consulta_recibida", "pregunta_len": 52, "pregunta_huella": "bc9ccbe521f0"}
{"ts": "...", "level": "WARNING", "msg": "documento descartado por inyeccion", "trace_id": "trace-1bfeb94f", "evento": "documento_descartado_por_inyeccion", "fuente": "ticket-881", "huella": "001a17444186", "n_patrones": 3}
{"ts": "...", "level": "INFO", "msg": "contexto filtrado", "trace_id": "trace-1bfeb94f", "evento": "contexto_filtrado", "n_limpios": 1, "n_descartados": 1}
documentos que llegan al prompt: 1
{"ts": "...", "level": "INFO", "msg": "consumo registrado", "trace_id": "trace-prueba-001", "evento": "consumo_llm", "input_tokens": 412, "output_tokens": 9, "total_tokens": 421}
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `trace_id_var` | El `ContextVar` con el identificador de la consulta en curso; dos consultas concurrentes no comparten valor |
| `JsonFormatter` | Una línea JSON por evento, con el `trace_id` del contexto y los campos de `extra_data` |
| `detectar_inyeccion()` | Devuelve los patrones sospechosos que coinciden; lista vacía si el texto está limpio |
| `filtrar_documentos_sospechosos()` | Separa `(limpios, descartados)` y registra cada descarte con sus patrones y su huella |
| `registrar_consumo()` | Lee `usage_metadata` con `.get`, para que un modelo que no lo devuelve no rompa el flujo |
| `procesar_consulta()` | Abre el `trace_id`, registra, filtra, opcionalmente responde y cierra el contexto en `finally` |

## Ojo con

- **Sin el `reset` del `ContextVar` en `finally`, la siguiente consulta heredaría el `trace_id`** de la anterior y las trazas se mezclarían. Es la razón del `try/finally`.
- **El filtro es una primera línea de defensa, no una garantía:** una lista negra solo reconoce las frases previstas. No reemplaza la separación de roles ni la delimitación explícita del contexto, que están en el prompt de `servicio/cadena.py`.
- **Los patrones se buscan sobre `texto.lower()`**, no sobre el texto normalizado sin tildes: un ataque escrito con tildes raras puede escapar de este filtro aunque no del de `servicio/seguridad.py`.
- **La huella es de 12 caracteres de SHA-256**, suficiente para correlacionar y no para reconstruir el contenido; no se debe tratar como anonimización criptográfica de un texto corto.
- **`responder` es una función `(pregunta, documentos) -> respuesta`:** si no se pasa, el flujo solo filtra, que es lo que usan las pruebas para no gastar cuota.

Atte.-</br>
_Jorge Cárdenas Yañez_
