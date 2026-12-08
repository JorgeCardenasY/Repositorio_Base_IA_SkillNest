---
titulo: Qué cubren las pruebas del proyecto
fuente: src/test_*.py y pytest.ini (código del repositorio)
seccion: pruebas
---

# Qué cubren las pruebas del proyecto

Las suites viven junto al código, en src/, y pytest.ini las declara una por una
en testpaths para que la corrida completa no dependa de un descubrimiento
implícito de directorios.

## Pruebas sin red

Las pruebas del cliente reemplazan requests.post y time.sleep con patch, de
forma que la suite completa corre sin tocar la API y en menos de un segundo. La
misma regla vale para el resto: ninguna prueba del repositorio consume cuota ni
requiere una clave real.

## Qué se prueba de cada pieza

test_cliente.py cubre la clasificación de errores y la política de reintentos.
test_orquestacion.py cubre el flujo de varias llamadas. test_logging_rag.py
cubre el trace_id, el filtro de inyección y que el log no guarde el contenido de
los documentos. test_grafo_supervision.py cubre que el nodo aplicar no se
ejecute sin aprobación. test_registro_prompts.py cubre la huella SHA-256 de
cada versión del prompt.

## Correr la suite

python -m pytest -q ejecuta todos los ficheros listados en testpaths y devuelve
un resumen con el número de pruebas pasadas.
