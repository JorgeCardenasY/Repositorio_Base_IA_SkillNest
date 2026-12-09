# indexar_corpus.py

**Ubicación:** [`src/indexar_corpus.py`](../../src/indexar_corpus.py)

## Qué hace

Convierte los documentos de `datos/corpus_hotel/` en un índice vectorial persistido en `vectorstore/`: lee el front-matter, trocea, verifica que el troceado no perdió texto, calcula los embeddings con Gemini y guarda el resultado en disco para que las consultas no vuelvan a calcular nada.

## Uso

```bash
python src/indexar_corpus.py              # incremental: sólo indexa lo que falta
python src/indexar_corpus.py --reconstruir # vacía la colección y reindexa todo
```

Salida esperada cuando el índice ya está completo (0 llamadas a la API):

```
Documentos leídos: 10
Chunks generados: 42
Chunks nuevos enviados a la API: 0
Chunks ya indexados (sin costo): 42
Total en la colección: 42
Índice persistido en: /…/vectorstore
El índice ya estaba completo: no se gastó ninguna llamada de embeddings.
```

## Qué hace por dentro

| Función | Entrada | Salida | Qué hace |
|---|---|---|---|
| `leer_front_matter(texto)` | `str` | `(dict, str)` | Separa el bloque `---` del cuerpo, sin depender de YAML. |
| `cargar_documentos(carpeta)` | `Path` | `list[dict]` | Lee los `.md` en orden alfabético; falla si la carpeta no existe o está vacía. |
| `trocear(documentos)` | `list[dict]` | `list[dict]` | `RecursiveCharacterTextSplitter` con 320 caracteres y 40 de solape; cada chunk conserva `fuente`, `titulo`, `seccion` y `procedencia`. |
| `verificar_integridad(chunks, documentos)` | `list[dict]` | `dict` | Detecta chunks vacíos, duplicados y pérdida de texto **antes** de gastar API. |
| `id_de_chunk(fuente, texto)` | `str, str` | `str` | SHA-256 de `fuente\|texto`, recortado a 24 caracteres: id estable y reproducible. |
| `indexar(...)` | rutas y parámetros | `dict` | Orquesta todo, escribe las cuatro claves de la cita en la metadata del índice y devuelve el resumen (`nuevos`, `reutilizados`, `total_en_indice`). |
| `abrir_indice(persist)` | `Path` | `Chroma` | Abre la colección persistida; **no** calcula embeddings. |

El id es la pieza que hace posible el índice incremental: si el texto no cambió, el id no cambia, y el chunk se omite sin llamar a la API. No hay tabla de estado aparte.

## Ojo con

- **`vectorstore/` está en `.gitignore`**: es contenido regenerable. Se reconstruye corriendo el script, no se versiona.
- **`--reconstruir` borra la colección, no la carpeta.** Borrar el directorio con el cliente de Chroma vivo en el proceso deja una colección en memoria que responde con los ids viejos: el índice quedaría vacío por fuera y completo por dentro.
- **Cambiar `chunk_size` o `chunk_overlap` no invalida lo ya indexado** si el texto de un chunk casualmente no cambia; para medir otro troceado de verdad, usa `--reconstruir`.
- **La metadata viaja con el chunk, no con el documento.** Un mismo `.md` produce varios chunks y cada uno guarda su título, su sección y su procedencia: la cita de una respuesta no depende de qué otros chunks del mismo fichero se recuperaron.
- `crear_embeddings` se importa dentro de la función a propósito: así las pruebas pueden usar `trocear` e `id_de_chunk` sin construir ningún cliente de red.

Atte.-</br>
_Jorge Cárdenas Yañez_
