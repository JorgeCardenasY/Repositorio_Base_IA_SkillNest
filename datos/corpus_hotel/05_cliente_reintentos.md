---
titulo: Reintentos y clasificación de errores del cliente
fuente: src/cliente.py (código del repositorio)
seccion: cliente
---

# Reintentos y clasificación de errores del cliente

El cliente de Gemini del proyecto vive en src/cliente.py y clasifica cada fallo
antes de decidir si vale la pena reintentar.

## Errores que no se reintentan

Un 401 o un 403 se traducen a ValueError con el mensaje "Credencial inválida o
sin permiso. Revisa tu GEMINI_API_KEY." Reintentar una credencial inválida no
cambia el resultado, así que el error sube de inmediato.

## Errores transitorios

Un 429 y cualquier código 5xx se traducen a TimeoutError, igual que un timeout
de red o un ConnectionError. Sólo TimeoutError se reintenta.

## Política de reintentos

con_reintento hace tres intentos por defecto, con espera exponencial
min(espera_base * 2 ** (intento - 1), espera_maxima) y un jitter aleatorio de
hasta un 10 por ciento, para no sincronizar los reintentos de varios clientes.
Si se agotan los intentos, se propaga la última TimeoutError original, y
consultar_modelo la traduce a RuntimeError: el único error transitorio que ve
quien consume el módulo.
