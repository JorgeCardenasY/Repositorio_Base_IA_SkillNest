# registrar_pruebas.py

**Ubicación:** [`registrar_pruebas.py`](../../registrar_pruebas.py)

## Qué hace

Genera el registro de pruebas en `docs/registro_pruebas.md`. Hace tres cosas, en este orden: comprueba que la tabla de `casos.py` cumple los mínimos de cobertura, ejecuta los casos contra el servicio en marcha con el cliente HTTP real y escribe el Markdown con fecha, servicio probado, resultado y una fila por caso.

## Uso

```bash
# Servicio en otra terminal
uvicorn servicio.main:app --reload

python registrar_pruebas.py
# Registro escrito en docs/registro_pruebas.md: 15 de 15 casos

# Con otro puerto
python registrar_pruebas.py http://127.0.0.1:8001
```

## Qué hace por dentro

1.- `verificar_cobertura(CASOS)` devuelve una lista de errores: menos de 3 casos `V-`, menos de 5 `I-` o falta de los estados 404, 405 y 422. Si hay alguno, los imprime y termina con 1 **sin escribir** el registro.</br>
2.- `describir(caso)` resume la petición en una celda: método, ruta y cuerpo recortado a 40 caracteres; los `|` se cambian por `/` para no romper la tabla.</br>
3.- `registrar(base_url)` ejecuta la tabla con httpx2 y arma el Markdown con las columnas Caso, Descripción, Petición, Esperado, Obtenido y Resultado.</br>
4.- Escribe `docs/registro_pruebas.md` (crea la carpeta si falta) y devuelve `(cumplidos, total)`.</br>
5.- El `__main__` traduce todo a código de salida: 1 por cobertura insuficiente, 1 por caso fallido y un mensaje claro si el servicio no está arrancado.</br>

## Qué recibe y qué devuelve

`verificar_cobertura` devuelve `list[str]`; `registrar` devuelve la tupla `(cumplidos, total)`; `describir` devuelve una cadena de una celda. El archivo se **reescribe** entero en cada corrida: el registro es la última ejecución, no un histórico.

## Ojo con

- El registro debe corresponder a una corrida real: si el servicio estaba apagado no hay archivo, y si se edita a mano deja de ser evidencia.
- `V-01` gasta una generación de Gemini; `V-02` solo un embedding (el umbral corta antes de generar). El resto de los casos no toca el modelo.
- Cambiar `COLUMNAS` obliga a ajustar el bucle que arma las filas: van en el mismo orden.
- La fecha es la del equipo (`date.today()`), sin hora: dos corridas del mismo día producen el mismo encabezado.
- Si `docs/registro_pruebas.md` está versionado, cada corrida deja un cambio que conviene commitear o descartar a conciencia.

Atte.-</br>
_Jorge Cárdenas Yañez_
