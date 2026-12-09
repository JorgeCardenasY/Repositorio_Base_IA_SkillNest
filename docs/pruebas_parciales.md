# Plan de pruebas parciales

Una fila por pieza con lógica propia de la solución del Hotel Amaru, con lo que
recibe, lo que promete devolver y qué se reemplaza para aislarla. Las dos
últimas columnas se llenaron ejecutando `verificar_defectos.py`, no por
confianza: debajo de la tabla está el comando de cada fila y lo que devolvió.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta (texto) | lista de {fuente, texto} | índice doble con distancias fijas | tests/parciales/test_recuperar.py | clave "texto" renombrada a "contenido" | sí |
| construir_prompt | pregunta y fragmentos | texto del prompt | fragmentos escritos a mano | tests/parciales/test_prompt.py | el prompt pierde el contexto | sí |
| generar (modelo) | texto del prompt | texto de la respuesta | ModeloSimulado y un espía | tests/parciales/test_modelo.py | el modelo devuelve un diccionario en lugar de un texto | sí |
| empaquetar | texto y fragmentos | pareja (texto, fuentes sin repetir) | fragmentos escritos a mano | tests/parciales/test_empaquetar.py | repite las fuentes | sí |
| configuración | variables de entorno | entorno, clave y si hay modelo | monkeypatch con valores falsos | tests/parciales/test_config.py | pedir la clave sin ella ya no falla | sí |
| catálogo | nombre del documento | sus datos o None | ninguno: lee el corpus del repositorio | tests/parciales/test_catalogo.py | un nombre inexistente devuelve el primer documento | sí |
| puntaje del Gate 3 | resultados por fuente | criterio y puntos | resultados escritos a mano | tests/parciales/test_gate3.py | el criterio ignora sus fuentes y vale el peso entero | sí |
| respaldo de la demo | documento y script | si está al día y por qué no | archivo temporal y `os.utime` | tests/parciales/test_ensayo_demo.py | el respaldo viejo ya no se detecta | sí |

`tests/parciales/test_cadena.py` no aparece en la tabla porque prueba los niveles
de par y de cadena, no un componente: su archivo es el de la lección U3.4-01 y su
función es avisar cuando un contrato entre dos componentes se rompe.
`tests/parciales/test_contratos.py` tampoco: prueba la guardia de las fronteras,
que es de la lección U3.4-02.

## Cómo se comprobó cada defecto

Cada comando se ejecuta desde la raíz del repositorio y trabaja sobre una copia
del proyecto, así que el código no se modifica.

```bash
python verificar_defectos.py servicio/cadena.py \
  '            "texto": str(documento.page_content),' \
  '            "contenido": str(documento.page_content),' \
  tests/parciales/test_recuperar.py

python verificar_defectos.py servicio/cadena.py \
  '    contexto, _ = formatear_contexto(_chunks(fragmentos))' \
  '    contexto, _ = formatear_contexto(_chunks([]))' \
  tests/parciales/test_prompt.py

python verificar_defectos.py servicio/cadena.py \
  '        return lineas[0] if lineas else SIN_INFORMACION' \
  '        return {"respuesta": lineas[0]} if lineas else SIN_INFORMACION' \
  tests/parciales/test_modelo.py

python verificar_defectos.py servicio/cadena.py \
  '    fuentes = sorted({fragmento["fuente"] for fragmento in fragmentos})' \
  '    fuentes = [fragmento["fuente"] for fragmento in fragmentos]' \
  tests/parciales/test_empaquetar.py

python verificar_defectos.py servicio/config.py \
  '    if not clave:' '    if False:' tests/parciales/test_config.py

python verificar_defectos.py servicio/logica.py \
  '    return None' '    return listar_documentos(corpus)[0]' \
  tests/parciales/test_catalogo.py

python verificar_defectos.py verificar_gate3.py \
  '        puntos = criterio["peso"] * sum(fracciones) / len(fracciones)' \
  '        puntos = criterio["peso"]' tests/parciales/test_gate3.py

python verificar_defectos.py ensayo_demo.py \
  '    if RESPALDO.stat().st_mtime < Path(__file__).stat().st_mtime:' \
  '    if False:' tests/parciales/test_ensayo_demo.py
```

Resultado de la corrida (los seis terminan con código 0):

| Componente | Pruebas que fallaron |
| --- | --- |
| recuperar | `test_el_checkin_trae_su_fragmento`, `test_el_umbral_deja_fuera_lo_que_no_se_parece`, `test_contrato_cada_fragmento_tiene_fuente_y_texto` |
| construir_prompt | `test_el_prompt_incluye_la_pregunta_y_el_contexto`, `test_varios_fragmentos_van_uno_por_bloque_numerado` |
| generar | `test_el_modelo_simulado_responde_con_el_contexto` |
| empaquetar | `test_no_repite_una_fuente_con_dos_fragmentos` |
| configuración | `test_sin_clave_pedirla_falla_nombrando_la_variable`, `test_contrato_la_clave_es_un_texto_y_no_se_filtra_al_error` |
| catálogo | `test_un_documento_inexistente_devuelve_none`, `test_no_inventa_un_documento_con_nombre_de_formato_valido` |
| puntaje del Gate 3 | `test_bajar_una_evidencia_baja_su_criterio_y_el_total` |
| respaldo de la demo | `test_un_respaldo_mas_viejo_que_el_script_no_sirve` |

Dos observaciones que valen tanto como la tabla:

- el defecto de `empaquetar` solo lo ve una prueba, la que usa dos fragmentos del
  mismo documento; un caso con una sola fuente no lo detecta, como pasaba en la
  cadena del ejemplo de la lección;
- el defecto de `generar` lo ve la prueba de comportamiento y no la de contrato,
  porque la de contrato recorre tres dobles que sí devuelven texto. Es el
  reparto esperado: el caso límite protege el comportamiento puntual.

## Cómo se verifica el conjunto

```bash
python verificar_parciales.py
```

```
PASA  PAR-1 plan con sus componentes y archivos -> 8 componentes con sus archivos
PASA  PAR-2 3+ pruebas y una de contrato -> 8 archivos con 3+ pruebas y contrato
PASA  PAR-3 pruebas aisladas -> sin red, sin Docker, sin entorno real
PASA  PAR-4 las pruebas pasan -> pasan 58 pruebas
PASA  PAR-5 cada defecto fue detectado -> 8 defectos detectados

5 de 5 comprobaciones cumplidas
```

Las pruebas parciales no leen el entorno real: `test_config.py` fija cada
variable con `monkeypatch`, de modo que la suite pasa igual con la clave de
Gemini definida y sin ella. Comprobado: `python -m pytest tests/parciales -q`
da 159 pruebas en verde en los dos casos, y `env -u GEMINI_API_KEY` no cambia
ninguna línea del resultado.

Un defecto distinto de los anotados también se detecta: invertir el umbral
(`if distancia <= umbral` por `if distancia >= umbral`) hace fallar cuatro
pruebas de `test_recuperar.py`, entre ellas la de contrato.



## El hueco del inventario: `mirar.py`

La lección `U3.5-03` pide ejecutar los cuatro escenarios de la matriz y dejar
constancia de lo que se vio. El inventario del programa nombra un `mirar.py` para
eso, y en este repositorio **no existe como archivo**: la decisión es declararlo
cubierto por tres scripts que ya hacen ese trabajo, en vez de añadir un cuarto
que los duplique. Un script nuevo que imprime lo mismo que los otros tres suma
superficie sin producir evidencia nueva.

| Lo que `mirar.py` haría | Quién lo hace aquí | Qué deja |
| --- | --- | --- |
| Ejecutar los escenarios y decir cuáles cumplen | `ejecutar_escenarios.py` | Salida por escenario y código 0 solo si todos cumplen; `--dos-veces` comprueba que la segunda corrida da lo mismo |
| Ejecutar la Matriz de Pruebas con su resultado | `ejecutar_matriz.py` | Sin `--url`, en memoria y sin red; con `--url`, contra el servicio levantado; con `--escribir`, el registro |
| Comprobar que la matriz y su registro están vivos | `verificar_matriz.py` | 6 de 6: forma, tipos, registro y vigencia |

Los tres comandos, desde la raíz y con la composición levantada:

```bash
python ejecutar_escenarios.py --destino interfaz
python ejecutar_matriz.py --url http://127.0.0.1:8000
python verificar_matriz.py
```

La constancia de lo que se vio no es una captura: está en
`docs/registro_ejecucion.md`, que anota commit, escenarios cumplidos y lo que no
se probó, y en `docs/matriz_pruebas.md`, con una fila por escenario y su
resultado. Si el programa exige el archivo `mirar.py` con ese nombre, lo que falta
es un envoltorio de tres líneas sobre estos comandos, no una comprobación nueva.

