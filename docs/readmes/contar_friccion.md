# contar_friccion.py

**Ubicación:** [`contar_friccion.py`](../../contar_friccion.py)

## Qué hace

Cuenta las filas numeradas de [`docs/diario_de_friccion.md`](../diario_de_friccion.md) y las agrupa por la última columna, que es la sección del README donde habría estado la respuesta. Con `--readme` da la vuelta al ejercicio: comprueba que ese README tenga cada sección que el diario pide y termina con código 1 si falta alguna.

Es la herramienta de los dos lados del mismo trabajo. Contra el caso modelo dice todo lo que un README de seis líneas no dice; contra el README de este repositorio dice que están las diez secciones y cierra con 0.

## Uso

```bash
python contar_friccion.py
python contar_friccion.py --readme /tmp/caso_ajeno/README.md
python contar_friccion.py --readme README.md
```

Se ejecuta desde la raíz del repositorio, donde está `docs/`, y tarda menos de un segundo. Salida real, sin argumentos:

```
El servicio HTTP      2
Instalación           2
Problemas frecuentes  2
Configuración         1
Cómo arrancar         1
Cómo comprobar        1
Decisiones            1
Estructura            1
Limitaciones          1
Requisitos            1

13 fricciones en 10 secciones
```

Y con `--readme` sobre los dos README:

```
$ python contar_friccion.py --readme /tmp/caso_ajeno/README.md
[... las diez líneas de cuentas ...]
FALTA la seccion Estructura
FALTA la seccion Requisitos
FALTA la seccion Instalación
FALTA la seccion Cómo arrancar
FALTA la seccion Cómo comprobar
FALTA la seccion Configuración
FALTA la seccion El servicio HTTP
FALTA la seccion Problemas frecuentes
FALTA la seccion Limitaciones
FALTA la seccion Decisiones
$ echo $?
1

$ python contar_friccion.py --readme README.md
README.md tiene las 10 secciones del diario
$ echo $?
0
```

## Qué hace por dentro

| Función | Qué hace |
| --- | --- |
| `leer_diario()` | Se queda con la última celda de las filas que tienen exactamente cuatro y empiezan con un número |
| `falta_en()` | Decide si el README tiene esa sección; «Descripción» se mide por líneas, no por título |
| `main()` | Imprime las cuentas, ordena por cantidad y nombre, y con `--readme` termina con 0, 1 o 2 |

`normal()` y `secciones()` no se escriben otra vez: se importan de [`verificar_readme.py`](verificar_readme.md), que las definió en U3.6-03. Así el diario y el verificador no pueden discrepar sobre qué es una sección.

## Qué recibe y qué devuelve

No recibe argumentos obligatorios. `--readme RUTA` es opcional. Devuelve 0 si todo cuadra, 1 si al README le falta alguna sección del diario y 2 si no encuentra el diario o si `--readme` viene sin ruta. Solo lee ficheros: no usa red, ni Docker, ni clave.

## Ojo con

- **Una fila con cinco celdas se ignora en silencio.** Una tubería dentro de «qué pasó» parte la celda y la fricción desaparece del recuento. La suma de las cuentas tiene que dar el número de filas escritas.
- **La comparación es por nombre contenido en el título**, así que «Decisiones» encuentra «Decisiones técnicas» y «Cómo comprobar» encuentra «Cómo comprobar que funciona». Un título inventado —«Decisiones de diseño»— también pasaría: la regla comprueba que la sección exista, no que su contenido sirva.
- **«Descripción» pide tres líneas** bajo el primer título de nivel dos, porque el caso modelo no le pone encabezado propio a la descripción. En este repositorio el diario usa «Qué hace», que sí es un título.
- **El diario se copia con el texto de la lección en lo que respecta a las columnas**, pero las secciones son las de este README: es lo que permite que `--readme README.md` cierre en 0.

Atte.-</br>
_Jorge Cárdenas Yañez_
