---
titulo: Cálculo de costo y consumo de tokens
fuente: src/cliente.py y src/comparativa_pricing_hotel.py (código del repositorio)
seccion: costo
---

# Cálculo de costo y consumo de tokens

El costo de cada llamada al modelo se calcula a partir del consumo que informa
la propia API, no de una estimación por número de palabras.

## De dónde salen los tokens

registrar_costo lee usageMetadata.totalTokenCount de la respuesta. Si la
respuesta no trae esa metadata, asume 0 tokens en vez de fallar, para no romper
la corrida por un campo ausente.

## Tarifa usada

cliente.py multiplica los tokens por COSTO_POR_1000_TOKENS, una tarifa
referencial de 0.002 dólares por cada 1000 tokens, y acumula el resultado en la
variable de sesión costo_total_sesion. comparativa_pricing_hotel.py usa en
cambio precios explícitos por token de entrada y de salida, para comparar
proveedores con la misma fórmula.

## Qué se registra por operación

Cada operación imprime su número de tokens, su costo estimado y el acumulado de
la sesión. Ese registro es el que permite responder cuánto costó una corrida
completa del flujo RAG.
