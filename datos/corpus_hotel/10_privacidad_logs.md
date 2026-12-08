---
titulo: Logs, datos personales y defensa ante inyección
fuente: src/logging_rag.py (código del repositorio)
seccion: privacidad
---

# Logs, datos personales y defensa ante inyección

El flujo RAG del Hotel Amaru registra una traza por consulta, pero elige con
cuidado qué escribe en ella.

## Qué no se guarda

La pregunta del huésped y el contenido de los documentos recuperados no se
escriben en el log. En su lugar se registran su longitud y su huella SHA-256,
que bastan para auditar la traza y no exponen datos de la conversación ni del
corpus.

## Correlación con trace_id

Cada consulta recibe un trace_id que se guarda en un ContextVar: todas las
líneas de esa misma consulta quedan correlacionadas sin tener que pasar el
identificador a mano por cada función.

## Filtro de inyección de prompt

Sobre el contexto recuperado se aplica un filtro de patrones antes de que los
documentos lleguen al prompt final. El propio módulo advierte su límite: una
lista negra sólo reconoce las frases previstas, así que es una primera línea de
defensa y no reemplaza la delimitación explícita del contexto ni la separación
de roles.
