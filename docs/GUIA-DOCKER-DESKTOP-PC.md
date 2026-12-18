# OpenMU con Docker Desktop en tu PC + cliente que corresponde

Verificado el 2026-12-17 contra la documentación oficial del repo OpenMU
(`docs-website/docs/getting-started/`: requirements, docker, game-client).

## La verdad primero

- **OpenMU no trae cliente.** Es solo el servidor. La documentación oficial dice
  textual: «OpenMU is a server — it does not ship a game client».
- El cliente que **corresponde** a OpenMU, según su propia documentación, es el
  cliente open source **MuMain** (https://github.com/sven-n/MuMain), que se
  conecta por el puerto **44406**. Es el mismo que estamos modificando.
- La otra vía oficial es el **cliente original Season 6** por el puerto
  **44405**, lanzado con el launcher de OpenMU. Ese cliente no lo distribuye
  OpenMU: su documentación manda a buscarlo en el FAQ de su Discord
  (https://discord.gg/2u5Agkd).

## 1. Servidor con Docker Desktop (en tu PC)

Requisitos: Docker Desktop con compose, y git.

```bash
git clone https://github.com/MUnique/OpenMU.git
cd OpenMU/deploy/all-in-one
docker compose up -d --no-build
```

Eso levanta todo en contenedores: connect server, game servers, chat, login,
panel admin, PostgreSQL y nginx. El servidor se inicializa solo en Season 6.

Panel de administración: http://localhost/
(primera vez entra sin login y te pide crear tu usuario; hazlo altiro).

Puertos que deben estar libres: 80 (panel), 44405 (cliente original),
44406 (MuMain), 45901–45906 (game servers), 45980 (chat).

## 2. Cliente MuMain (el que corresponde, puerto 44406)

- Releases listas para Windows x64, Linux x64 y macOS:
  https://github.com/sven-n/MuMain/releases
  (el fork que clonamos es https://github.com/Mutizens/MuMain)
- Ojo: cada release **excluye `Data/` y `fonts/`**. En la misma página de la
  release hay un enlace «Compatible game data» que apunta a la release de
  datos separada (etiqueta `data-<id>`). Hay que bajar ambas y juntarlas
  siguiendo las instrucciones de `docs/build/README.md` del repo MuMain.
- Para conectar: IP `127.127.127.127`, puerto `44406`.
  **No uses `127.0.0.1`**: el cliente lo bloquea. La documentación oficial
  recomienda cualquier `127.x.x.x` excepto ese.

## 3. Alternativa: cliente original + launcher oficial (puerto 44405)

- Launcher oficial de OpenMU:
  https://github.com/MUnique/OpenMU/releases/download/v0.9.0/MUnique.OpenMU.ClientLauncher_0.9.6.zip
- Requiere .NET 10 runtime: https://dotnet.microsoft.com/download/dotnet/10.0
- Se abre el launcher, se pone host/IP y puerto `44405`, y se elige el
  `main.exe` del cliente original Season 6 que ya tengas instalado.
- OpenMU no distribuye ese cliente; dónde conseguirlo está en el FAQ de su
  Discord: https://discord.gg/2u5Agkd

## Si te desconecta al elegir servidor

Es el resolvedor de IP: el servidor responde con una dirección que tu cliente
no alcanza. En el panel: **Configuration → System** y elige el resolver
`Loopback` (reporta `127.127.127.127`) para jugar en la misma máquina.

## Relación con nuestro proyecto

Este es exactamente el cliente que estamos compilando y modificando en la
Fase 0 (MuMain), y el servidor que levantamos por vía directa porque en esta
VM los contenedores Docker no pueden correr. En tu PC con Docker Desktop el
servidor sí parte con un solo comando, como dice la guía oficial.
