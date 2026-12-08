# compose.yaml

**Ubicación:** [`compose.yaml`](../../compose.yaml)

## Qué hace

Describe los dos servicios del proyecto y cómo se relacionan: la API que responde con fuentes y la interfaz que la consulta. Un solo `docker compose up -d` levanta ambos, y el índice vectorial sobrevive a los reinicios porque vive en un volumen nombrado.

## Uso

```bash
cp .env.example .env      # y completa GEMINI_API_KEY
docker compose up -d --build
docker compose ps         # api e interfaz en healthy
curl http://127.0.0.1:8000/salud
docker compose down       # apaga; con -v borra también el índice
```

## Qué hace por dentro

| Servicio | Imagen | Puerto | Qué aporta |
| --- | --- | --- | --- |
| `api` | `hotel-amaru/api:0.1` | `8000:8000` | El servicio HTTP del hotel, con su corpus |
| `interfaz` | `hotel-amaru/interfaz:0.1` | `8080:8000` | El formulario que consulta la API |

Cuatro decisiones que importan:

1.- **Nombre del proyecto fijo** (`name: hotel-amaru`): los nombres de contenedor y de volumen no dependen de cómo se llame la carpeta, así que el volumen del índice se reutiliza aunque el repositorio se clone con otro nombre.</br>
2.- **El índice en un volumen** (`indice:/app/vectorstore`): los 42 embeddings se pagan la primera vez; el resto de arranques leen el índice ya construido.</br>
3.- **`depends_on` con `service_healthy`**: la interfaz no arranca hasta que el `HEALTHCHECK` de la API la da por sana. Sin eso, la primera petición llegaría antes de que la API pueda responder.</br>
4.- **Versión fija en `image:`**: `:0.1`, nunca `latest`, y `build:` indica desde qué carpeta se construye.

## Qué recibe y qué devuelve

Las variables salen del `.env` con valores por omisión: `GEMINI_API_KEY` (vacía), `ENTORNO` (`desarrollo`) y `MODELO` (`gemini-flash-latest`). La interfaz recibe `API_URL: http://api:8000`. `docker compose config` resuelve el archivo y es lo que consultan los verificadores.

## Ojo con

- **`localhost` no cruza contenedores**: entre servicios se usa el nombre del servicio (`http://api:8000`); `localhost` dentro de la interfaz es la interfaz.
- `docker compose down` **conserva** el volumen del índice; `docker compose down -v` lo borra y obliga a pagar los embeddings otra vez.
- Si cambia la clave en el `.env`, hay que recrear los contenedores (`docker compose up -d`) para que la variable llegue al servicio.
- Los puertos `8000` y `8080` se publican en el equipo: si están ocupados, Compose falla con "port is already allocated".
- Necesita el plugin `docker compose` (`docker compose version`), no el binario antiguo `docker-compose`.

Atte.-</br>
_Jorge Cárdenas Yañez_
