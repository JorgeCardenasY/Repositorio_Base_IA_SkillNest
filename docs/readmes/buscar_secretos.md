# buscar_secretos.py

**Ubicación:** [`buscar_secretos.py`](../../buscar_secretos.py)

## Qué hace

Busca secretos en el repositorio y, si se le indica una imagen, también en su configuración. Cinco comprobaciones: valores con forma de secreto en los archivos, `.env.example` sin valores, `.env` fuera de git, variables de la imagen y claves de Google escritas a mano.

## Uso

```bash
python buscar_secretos.py                       # solo el repositorio
python buscar_secretos.py hotel-amaru/api:0.1   # repositorio e imagen
```

Salida esperada (con la imagen construida):

```
PASA  SEC-1 archivos sin valores sospechosos -> ningun archivo guarda valores con forma de secreto
PASA  SEC-2 .env.example sin valores -> el .env.example no trae valores secretos
PASA  SEC-3 .env fuera de git -> el .env esta excluido por git
PASA  SEC-4 imagen sin valores secretos -> hotel-amaru/api:0.1 no añade valores con forma de secreto respecto de python:3.11-slim
PASA  SEC-5 sin claves de Google escritas -> ninguna clave de Google en el repositorio

5 de 5 comprobaciones cumplidas
```

## Qué hace por dentro

| Id | Qué comprueba |
| --- | --- |
| SEC-1 | Ningún archivo versionado tiene `NOMBRE=valor` con pinta de secreto |
| SEC-2 | `.env.example` declara los nombres y deja vacíos los secretos |
| SEC-3 | `git check-ignore` confirma que `.env` no se sube |
| SEC-4 | `docker image inspect` no añade valores secretos respecto de la imagen base del `FROM` |
| SEC-5 | No aparece el patrón `AIza` + 35 caracteres de una clave de Gemini |

El valor se valida con `parece_secreto()` antes de darlo por hallazgo: un literal de letras, dígitos, guiones y puntos cuenta; una expresión como `os.environ[...]`, una llamada o un número suelto no. Sin esa guarda, `max_tokens=0.0` en una ficha habría entrado como hallazgo y el verificador habría perdido credibilidad. Los valores que sí son sospechosos se imprimen con `ocultar()`, que deja ver solo las primeras letras.

SEC-4 compara la imagen con la base que declara el primer `FROM`: descuenta los pares `NOMBRE=valor` que ya venían de ella y solo informa lo que añade la imagen propia. Sin esa resta, el `GPG_KEY` (la clave pública con la que Python firma sus imágenes oficiales) haría fallar cualquier imagen derivada; lo que sí añade el proyecto se sigue informando como fallo, y se comprueba con una imagen de prueba que declara su propia clave.

## Qué recibe y qué devuelve

Acepta la referencia de una imagen como único argumento opcional. Cada función devuelve `(ok, evidencia)`; `ejecutar()` recorre `COMPROBACIONES`, imprime una línea por comprobación y termina con código 0 si todas se cumplen y 1 si alguna falla.

## Ojo con

- **SEC-4 necesita la imagen en el equipo**: sin `docker build`, la comprobación falla con "no existe la imagen" y el total baja a 4 de 5. No es un secreto encontrado, es una comprobación que no se pudo hacer.
- **Los valores heredados no cuentan**: `GPG_KEY`, `PYTHON_VERSION` y `PYTHON_SHA256` llegan con la imagen base de Python; ninguno es una credencial y por eso se descuentan.
- El `.env` es el lugar legítimo de un secreto: se excluye del recorrido y lo que se comprueba es que git no lo siga.
- Las carpetas generadas (`venv`, `vectorstore`, `.git`) quedan fuera del recorrido; un secreto escrito ahí no se detecta, pero tampoco se publica.
- La lista de nombres sospechosos (`API_KEY`, `TOKEN`, `SECRET`, `PASSWORD`…) es la que decide qué líneas se miran: un secreto con otro nombre pasa sin aviso.

Atte.-</br>
_Jorge Cárdenas Yañez_
