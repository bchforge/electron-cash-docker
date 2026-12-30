<p align="center"><sub><a href="README.md">English</a> · <strong>Español</strong> · <a href="README-ZH-CN.md">简体中文</a> · <a href="README-DE.md">Deutsch</a> · <a href="README-FR.md">Français</a> · <a href="README-JA.md">日本語</a> · <a href="README-PT-BR.md">Português (Brasil)</a> · <a href="README-ZH-TW.md">繁體中文</a></sub></p>

<p align="center">
  <img src="docs/assets/electron-cash-docker-banner.png" alt="Electron Cash Docker — BCH Forge">
</p>

[![Release checks](docs/badges/release-checks.svg)](SECURITY.md#automated-validation)
[![Tests](docs/badges/tests.svg)](SECURITY.md#automated-validation)
[![Bandit](docs/badges/bandit.svg)](SECURITY.md#automated-validation)
[![Trivy](docs/badges/trivy.svg)](SECURITY.md#automated-validation)

# Electron Cash Docker

<!-- English source SHA-256: 531db4618794a016d22136081d634461af88aca3ae68d9f8cc40dc1c7fb21cd0 -->

Electron Cash Docker empaqueta [Electron Cash](https://github.com/Electron-Cash/Electron-Cash), la cartera SPV de Bitcoin Cash, en Docker. Puedes usarla mediante noVNC en el navegador, en una ventana nativa de Linux/X11 o macOS/XQuartz, o en modo headless con JSON-RPC opcional. Los datos persisten en volúmenes Docker, el tráfico de cartera usa Tor y CashFusion está disponible para uso manual.

## Características

- Electron Cash 4.4.7 con datos persistentes de cartera y configuración.
- Interfaz de navegador con noVNC y escritorios Linux X11 y macOS XQuartz.
- Compatibilidad con `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet` y `regtest`.
- Contenedor auxiliar Tor para el tráfico de Electron Cash y CashFusion configurado para usarlo.
- CashFusion activado por defecto; fusión automática desactivada por defecto.
- Modo headless y JSON-RPC opcional protegido por contraseña.
- Copias de seguridad cifradas y restauración de la cartera.
- Contenedor de cartera sin root y plugin Flipstarter Helper incluido y verificado.
- Todos los idiomas oficiales de Electron Cash y acceso web ECD localizado.
- Tema nativo de inicio mediante `DARK_MODE=false|true`.
- Sistemas de archivos raíz de los contenedores de solo lectura, capacidades limitadas, no-new-privileges, recursos y registros limitados y RFB directo solo por loopback.

## Demostración

La demostración muestra el inicio de sesión en el navegador, las conexiones de red y la configuración de Tor y CashFusion con una cartera vacía y desechable. No se utilizan fondos reales ni se realizan transacciones.

![Demostración de Electron Cash Docker](docs/assets/electron-cash-docker-demo.gif)

Prueba la interfaz sin fondos reales con una cartera desechable de `chipnet`. La [guía de usuario](docs/USER-GUIDE-ES.md#probar-sin-fondos) explica cómo preparar un entorno local aislado y eliminar únicamente los recursos desechables.

## Inicio rápido

> [!NOTE]
> Usa una cartera desechable de `chipnet` para explorar la interfaz sin fondos reales.

### Requisitos

- Docker Engine 20.10 o posterior.
- La configuración de compilación requiere Docker Compose 2.27 o posterior. La validación con Compose 2.27.0 cubre la compilación de Caddy y el arranque con imágenes ya construidas. Compose 5.3.1 también resolvió la configuración.
- La memoria y el espacio dependen de la plataforma y la carga; compilar desde cero requiere recursos adicionales respecto a ejecutar las imágenes.

### Preparar

```bash
git clone https://github.com/bchforge/electron-cash-docker
cd electron-cash-docker
if [ ! -e .env ]; then cp .env.example .env; fi
```

> [!IMPORTANT]
> Conserva el `.env` existente al actualizar y compáralo con `.env.example`.
> Define una contraseña real en `BASIC_AUTH_PASSWORD` antes de crear contenedores.
> Escribe `$$` por cada `$` literal de la contraseña.

### Compilar

```bash
docker compose build --pull --no-cache
```

### Arrancar

```bash
docker compose up -d
```

Abre <http://127.0.0.1/> e introduce la contraseña. El primer inicio abre el asistente de cartera de Electron Cash. Docker Compose crea el volumen `bchforge-electron-cash-data`, montado en `/home/electroncash/.electron-cash`. Persiste tras reinicios y operaciones normales de `docker compose down`. El contenedor de cartera se ejecuta con UID/GID `10001:10001`.

### Detener

```bash
docker compose down
```

## Modalidades de acceso y plataformas

| Modalidad | Acceso y límites |
|---|---|
| Navegador | noVNC funciona con Docker en Windows. El modo de escritorio nativo de Windows no está disponible. |
| Escritorio Linux | X11 o XWayland con pantalla autenticada |
| Escritorio macOS | XQuartz y Docker Desktop; consulta las instrucciones de plataforma |
| Headless | Daemon; JSON-RPC es independiente y opcional |
| Ledger | Docker Engine nativo en Linux con X11 y Ledger compatible; no admite macOS, Windows Docker Desktop ni otras carteras de hardware |

Consulta la [guía de usuario](docs/USER-GUIDE-ES.md) para instalación y límites de plataforma.

- **Headless:** Inicia el daemon sin interfaz gráfica:

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml up -d --wait
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    exec --user 10001:10001 electron-cash \
    /opt/electroncash-venv/bin/electron-cash daemon status
  ```

- **JSON-RPC:** Opcional, desactivado por defecto y protegido por contraseña cuando se activa. Usa los archivos adicionales headless y RPC con credenciales JSON-RPC no vacías en `.env`; el puerto del host se vincula a `127.0.0.1`:

  ```bash
  docker compose -f docker-compose.yml -f docker-compose.headless.yml \
    -f docker-compose.rpc.yml up -d
  ```

  La configuración base de Docker Compose sigue requiriendo `BASIC_AUTH_PASSWORD` para interpolar las variables en modo headless. JSON-RPC usa credenciales independientes.

- **Ledger:** Compatible solo mediante el procedimiento documentado de Docker Engine nativo en Linux, X11 y un Ledger compatible. No se admite en macOS, Windows Docker Desktop ni otras carteras de hardware. Consulta la [validación de plataformas](docs/platform-validation.md) para el comando Compose normal, el grupo USB y los límites probados.

### Escritorio Linux X11

Ejecuta desde una sesión gráfica local Linux con pantalla X11/XWayland autenticada. Mantén Xauthority en su ubicación habitual; Compose valida la cookie activa y la copia a un volumen privado de solo lectura para el contenedor. No hace falta convertir la cookie, cambiar propietarios ni ejecutar `xhost`.

```bash
test -n "$DISPLAY"
docker compose -f docker-compose.yml -f docker-compose.gui.yml up -d
```

La cookie y el socket X11 del host se montan en modo de solo lectura; la cookie nunca se reescribe ni cambia de propietario. Detén la GUI antes de volver al navegador:

```bash
docker compose -f docker-compose.yml -f docker-compose.gui.yml down
docker compose up -d
```

Para una pantalla reenviada por SSH, usa el ejecutor de mantenimiento documentado en la sección de [validación de plataformas](docs/platform-validation.md); una pantalla `localhost` reenviada no se monta directamente en el contenedor.

### Escritorio macOS XQuartz

Consulta las [instrucciones de instalación en macOS](docs/USER-GUIDE-ES.md#gui-nativa-y-ledger) para configurar Docker Desktop y XQuartz, comprobar los requisitos del lanzador y seleccionar la plataforma en Apple Silicon. En Macs Intel, después de compilar la imagen, ejecuta el lanzador de escritorio. Gestiona el acceso temporal a XQuartz necesario para Docker Desktop y restaura la configuración anterior al salir:

```bash
bash scripts/mac-gui.sh
```

## Redes

Las redes admitidas son `mainnet`, `testnet`, `testnet4`, `scalenet`, `chipnet` y `regtest`. `mainnet` es la predeterminada. Define `NETWORK` para seleccionar la cadena, por ejemplo:

```bash
NETWORK=chipnet docker compose up -d
```

Los datos de cartera y configuración están aislados por red en el volumen persistente. Conserva copias por separado y selecciona la misma red al restaurar. Los archivos adicionales de Compose seleccionan modalidad, no red; no existen archivos adicionales específicos de red.

No se garantiza la disponibilidad de servidores de redes de prueba ni rondas CashFusion. La red `regtest` requiere un servidor compatible y accesible.

## Copia y restauración de cartera

> [!IMPORTANT]
> Conserva la semilla sin conexión e independiente de Docker. Crea copias cifradas y verifica la recuperación antes de depender de ellas.

En Linux, usa los scripts de copia de seguridad y restauración.

```bash
./scripts/backup.sh backup wallet-copy
./scripts/backup.sh restore wallet-copy
```

En Windows, usa PowerShell:

```powershell
.\scripts\backup.ps1 backup wallet-copy
.\scripts\backup.ps1 restore wallet-copy
```

La copia solicita una contraseña de cifrado. La restauración valida el archivo y la red, avisa antes de sustituir la cartera activa y conserva un volumen temporal Docker para revertir si falla. Restaura con la misma `NETWORK`; los datos de otras redes se conservan. El lanzador POSIX está documentado para Linux; en Windows usa PowerShell.

## Tor y CashFusion

Electron Cash y CashFusion usan por defecto el punto SOCKS interno `tor-proxy:9050`. No es una puerta de enlace transparente: no dirige el navegador, el host ni otras aplicaciones a través de Tor.

CashFusion está activado por defecto para uso manual y la fusión automática desactivada (`CASHFUSION_AUTO_FUSE=false`). Para desactivar todo el plugin, define `CASHFUSION_ENABLED=false` en `.env`. Los ajustes iniciales solo rellenan preferencias ausentes; se conservan los cambios hechos en Electron Cash. Las carteras cifradas siguen requiriendo su contraseña antes de iniciar CashFusion.

CashFusion combina monedas con otros participantes para mejorar la privacidad; no garantiza anonimato. Configura la instalación en `.env` y las preferencias de cartera en Electron Cash. Consulta los [controles de CashFusion](docs/USER-GUIDE-ES.md#controles-de-cashfusion) para conocer todos los ajustes y límites.

El plugin Flipstarter Helper incluido utiliza Qt. Los plugins se verifican durante la compilación de la imagen y no se descargan durante la ejecución.

## Configuración y actualizaciones

### Idioma

Electron Cash se inicia en inglés (`EC_LANGUAGE=en_US`). Las configuraciones nuevas aceptan los 38 códigos oficiales de Electron Cash 4.4.7; `EC_LANGUAGE=` selecciona Sistema. Las configuraciones existentes conservan la elección guardada en Preferencias tras reiniciar. El acceso ECD sigue el idioma efectivo al recargar la página. El README y la guía de usuario están disponibles en ocho idiomas. Consulta la [guía de idioma](docs/USER-GUIDE-ES.md#idioma-y-apariencia) para los criterios de respaldo y la entrada del navegador.

### Tema

`DARK_MODE=true` selecciona el tema oscuro nativo. Si falta, está vacío o es `false`, selecciona el claro, incluso si había una preferencia oscura guardada. Otros valores fallan al iniciar. Se aplica una vez antes de Qt en cada arranque; los cambios en la GUI pueden durar esa sesión. Vuelve a crear los contenedores después de modificar `.env`. El tema no cambia el formulario de contraseña, el estilo de noVNC ni el idioma global.

### Sesión web y acceso remoto

Las sesiones temporales caducan tras 30 minutos de inactividad, con un límite absoluto de 24 horas. Si activas **Recordar esta sesión**, la sesión caduca a los 30 días. Consulta la [referencia de sesiones](docs/USER-GUIDE-ES.md#referencia-de-sesiones-web).

> [!WARNING]
> El acceso público expone la puerta de enlace a internet. Usa una contraseña segura, configura HTTPS y revisa la [guía de acceso remoto](docs/USER-GUIDE-ES.md#acceso-local-y-remoto-protegido).

La puerta de enlace escucha en localhost por defecto. Para una instalación pública, define tu dominio en `CADDY_SITE_ADDRESS` y `CADDY_EDGE_BIND=0.0.0.0`, configura DNS y permite los puertos TCP entrantes 80 y 443. Caddy obtiene un certificado TLS público mediante ACME. La configuración local `localhost` está disponible por HTTP; HTTPS local usa la autoridad de certificación interna de Caddy.

### Configuración

| Variable | Valor predeterminado | Función |
|---|---|---|
| `BASIC_AUTH_PASSWORD` | vacío; obligatorio | Contraseña de la puerta de enlace web |
| `NETWORK` | `mainnet` | Seleccionar la red BCH |
| `EC_LANGUAGE` | `en_US` | Idioma inicial de configuraciones nuevas |
| `DARK_MODE` | `false` | Seleccionar el tema oscuro nativo |
| `CASHFUSION_ENABLED` | `true` | Activar el plugin CashFusion |
| `CASHFUSION_AUTO_FUSE` | `false` | Activar la fusión automática |
| `CADDY_SITE_ADDRESS` | `localhost` | Dirección del sitio de la puerta de enlace |
| `CADDY_EDGE_BIND` | `127.0.0.1` | Dirección del host para la puerta de enlace |

Consulta la [guía de configuración](docs/USER-GUIDE-ES.md#opciones-técnicas-y-límites) para ajustes adicionales, valores predeterminados y restricciones.

### Actualizaciones

Al actualizar, compara `.env` con el nuevo `.env.example`. Git no actualiza `.env`, así que conserva tus ajustes mientras actualizas las referencias de versión e integridad. Comprueba las imágenes resueltas antes de arrancar:

```bash
docker compose --env-file .env config --images
docker compose build --pull --no-cache
docker compose up -d
```

## Notas de seguridad

- Define una contraseña de cartera en Electron Cash antes de usar fondos significativos. Conserva la semilla sin conexión y nunca la pongas en `.env`.
- Un host Docker comprometido puede leer el volumen de cartera gestionado por Docker.
- La puerta de enlace requiere `BASIC_AUTH_PASSWORD`; noVNC no se publica directamente en el host. Mantén la vinculación a localhost salvo que configures intencionadamente acceso público.
- Tor solo cubre el tráfico de Electron Cash y CashFusion configurado para el SOCKS interno; no protege navegador, host ni volumen de cartera.
- La persistencia no es una copia de seguridad. Conserva recuperación independiente y copias cifradas.
- JSON-RPC está desactivado por defecto. Al activarlo, usa credenciales no vacías y conserva la vinculación del host solo a localhost.

## Validación

La validación de mantenimiento incluye una vía rápida estática/Compose y un gate completo de publicación independiente del proveedor:

```bash
./scripts/ci.sh fast
./scripts/ci.sh gate
```

El gate incluye un primer arranque limpio de Compose, ciclo de vida multirred y validación de copia/restauración, GUI Linux autenticada con Xauthority en Xvfb, contratos del lanzador macOS y backend Ledger sintético. Son comprobaciones automáticas, no certificación de equipos físicos. Consulta la [validación de plataformas](docs/platform-validation.md) para procedimientos Compose del usuario y comprobaciones físicas opcionales. El gate se ejecuta localmente mediante los scripts y no requiere CI alojado.

## Hitos completados del proyecto

Los hitos siguientes resumen las etapas completadas hasta v1.0. Las actualizaciones posteriores de mantenimiento se documentan en el [registro de cambios](CHANGELOG.md).

- [x] `v0.1`: navegador, datos persistentes de cartera, Tor, CashFusion con fusión automática opcional y selección histórica de `testnet4`.
- [x] `v0.2`: distribución segura de plugins, Flipstarter Helper, headless y JSON-RPC opcional con contraseña, desactivado por defecto.
- [x] `v0.3`: HTTPS, autenticación por formulario/sesión, fail2ban, perfil inicial fijo de CashFusion que conserva preferencias, copias cifradas y restauración probada.
- [x] `v0.4`: escritorio nativo Linux X11 y macOS XQuartz, estado aislado para cada red admitida por la versión fijada de Electron Cash y Ledger opcional en Docker Engine nativo de Linux. Consulta las [modalidades de acceso y plataformas](#modalidades-de-acceso-y-plataformas).
- [x] `v1.0`: endurecimiento de ejecución y RFB interno, idiomas oficiales EC, acceso ECD localizado y guías en inglés/español, temas claros/oscuros nativos, controles de presupuesto de comisiones y UTXO mínimo de CashFusion, sesiones web persistentes y cierre limpio de múltiples carteras con recuperación en navegador. Consulta las [notas de la versión v1.0](CHANGELOG.md#v10) y la [validación de plataformas](docs/platform-validation.md) para los detalles y límites admitidos.

## Enlaces del proyecto

- [Repositorio del proyecto](https://github.com/bchforge/electron-cash-docker)
- [Guía de usuario](docs/USER-GUIDE-ES.md) — instalación, sesiones, recuperación, teclado del navegador y configuración completa de CashFusion.
- [Probar sin fondos](docs/USER-GUIDE-ES.md#probar-sin-fondos)
- [Registro de cambios](CHANGELOG.md)
- [Validación de plataformas](docs/platform-validation.md)
- [Política de seguridad](SECURITY.md)
- [Cadena de suministro de Tor](docs/tor-supply-chain.md)

## Licencia

MIT. Consulta la [licencia](LICENSE). Tor se distribuye bajo la licencia BSD de tres cláusulas del Proyecto Tor, con los avisos incluidos.
