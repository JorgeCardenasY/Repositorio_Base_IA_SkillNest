# verificar_readme.py

**Ubicación:** [`verificar_readme.py`](../../verificar_readme.py)

## Qué hace

Comprueba que el README sea completo y que no mienta: cruza el texto con el código, con `.env.example`, con `compose.yaml` y con el `Dockerfile`, y en la última regla ejecuta la suite de pruebas. Ocho reglas, una línea por regla, y código 0 solo si se cumplen las ocho. No usa Docker y no necesita clave.

## Uso

```bash
python verificar_readme.py
```

Salida real con el README de la entrega:

```
PASA  README-1 secciones -> 10 secciones presentes
PASA  README-2 variables -> 8 variables, todas documentadas
PASA  README-3 comandos -> 74 comandos apuntan a archivos que existen
PASA  README-4 rutas -> 55 rutas citadas, todas existen, 9 por nombre
      unico
PASA  README-5 puertos -> puertos del README: 8000, 8080
PASA  README-6 secretos -> ninguna clave ni valor de secreto
PASA  README-7 version de Python -> los requisitos y la imagen
      coinciden: Python 3.11
PASA  README-8 pruebas -> el comando de pruebas del README termina
      bien: 252 passed, 3 skipped

8 de 8 comprobaciones cumplidas
```

La primera corrida, sobre el README sin completar, dio 3 de 8 y nombró los cinco defectos; están en la bitácora del README con lo que se corrigió.

## Qué hace por dentro

| Id | Qué comprueba |
| --- | --- |
| README-1 | Están las diez secciones que pide el diario: requisitos, instalación, configuración, arranque, comprobación, pruebas, decisiones, limitaciones, estructura y problemas frecuentes |
| README-2 | Cada variable que el código lee (`servicio/`, `interfaz/` y `src/`) está en `.env.example` y en la tabla de configuración, con su tipo: secreto o configuración |
| README-3 | Cada `python ...`, `cp` y `pip install -r` del README apunta a un fichero que existe o a un módulo conocido |
| README-4 | Cada ruta o fichero que el README cita entre comillas invertidas existe |
| README-5 | Los puertos que el README publica son los de `compose.yaml`, en los dos sentidos |
| README-6 | El texto no trae ninguna clave de Google ni ningún valor de secreto, con los patrones de `buscar_secretos.py` |
| README-7 | La versión de Python que piden los requisitos es la de la imagen: `FROM python:...` del `Dockerfile` |
| README-8 | El comando de pruebas del README se ejecuta de verdad y termina bien |

`normal()` pasa el título a minúsculas y le quita las tildes, así que «Cómo arrancar», «COMO ARRANCAR» y «Como Arrancar» encuentran la misma sección. `secciones()` devuelve título normalizado y cuerpo, y es lo que usan las reglas 1, 2, 7 y la que deja fuera la bitácora.

Las reglas 3 y 4 no pasan en vacío: un README sin comandos o sin rutas las falla, en vez de aprobarlas por no haber nada que contradecir. Es el error más común al escribir un verificador, y por eso tiene prueba propia.

## Qué recibe y qué devuelve

No recibe argumentos. Trabaja sobre `README.md`, `.env.example`, `compose.yaml`, `Dockerfile`, las carpetas de código y la suite de pruebas, siempre desde la raíz del repositorio. Imprime una línea por regla, ajustada a 70 columnas, y devuelve 0 solo si se cumplen las ocho; con una sola que falle, 1. La evidencia de cada fallo nombra el fichero, la variable, el puerto o la sección, no dice «algo está mal».

## Ojo con

- **README-8 cuesta unos segundos**: ejecuta `python -m pytest` de verdad. Es el único precio de la comprobación, y no gasta cuota.
- **Los fallos que provoca son de copia**: para ver que una regla falla cuando debe, se cambia una copia del proyecto y se corre sobre ella. Sobre el repositorio se cambia el README, no el verificador.
- **La bitácora queda fuera de README-4**: es el registro de lo que se corrigió y cita a propósito ficheros que ya se retiraron. El resto del README sí se revisa.
- **Un nombre suelto se resuelve, un nombre ambiguo no**: `esquemas.py` se acepta porque solo existe en `servicio/`; `main.py` se rechaza porque está en `servicio/` y en `interfaz/`, y quien lee necesita saber cuál.
- **Desviaciones de la lección 25340**: `normal()` y `secciones()` viven aquí porque `contar_friccion.py` (U3.6-02) todavía no existe; cuando llegue, lo importará de este módulo. README-7 mira la sección de requisitos y no el texto entero, porque buscar «Python 3.11» en cualquier línea aprobaba un README que en los requisitos pedía 3.10.

Atte.-</br>
_Jorge Cárdenas Yañez_
