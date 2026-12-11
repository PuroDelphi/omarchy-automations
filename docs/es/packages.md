# Paquetes de ejecución y reproducibilidad

[English](../en/packages.md) · [Instalación](installation.md)

El empaquetador genera artefactos de desarrollo Linux amd64. Publicar una versión
preliminar no completa las pruebas aplazadas ni la convierte en estable. Solo se
anuncian arquitecturas verificadas. La instalación sin compilador está en la guía
de instalación; este capítulo explica cómo construir paquetes.

## Construir desde fuentes

```bash
make build
python3 scripts/package-release.py
python3 scripts/test-release-package.py
python3 scripts/test-reproducible-build.py
```

`make build` usa `-trimpath -buildvcs=false`: los binarios no incorporan rutas
locales ni el estado cambiante del repositorio. Usa la versión Go de `go.mod` y
las dependencias fijadas en `go.sum`; reproducir exige iguales herramienta,
fuentes, plataforma y opciones. Determinismo del archivo no demuestra por sí solo
reproducibilidad del compilador.

El resultado es `dist/omarchy-automations-<version>-linux-amd64.tar.gz` y su
`.sha256`. La versión procede de los binarios y debe coincidir con el contrato QML
y versión base del manifiesto. `release.json` registra versión, contratos,
plataforma y SHA256 por archivo. El broker opcional conserva protocolo separado.

El tar.gz normaliza orden, permisos, propietarios y fechas, incluida la cabecera
gzip. Rutas de entrada explícitas incluyen binarios, UI, el instalador del motor, plantillas,
ejemplos, esquemas y documentación. Excluye perfiles, metadatos Git, cachés y
credenciales; rechaza enlaces simbólicos. `scripts/setup.py` permanece en la copia
Git, donde fija el hash del archivo, y no se incluye dentro de ese archivo.

## Instalar un paquete descargado

Desde el repositorio de confianza que corresponde a la release, usa el instalador
sin conexión:

```bash
python3 scripts/setup.py --archive /absolute/path/omarchy-automations-0.1.0-dev-linux-amd64.tar.gz
```

Conserva el `.tar.gz.sha256` adyacente. Setup comprueba el hash fijado en el
repositorio antes de extraer o ejecutar binarios; el checksum que acompaña al
paquete no autentica un reemplazo. Usa `--update` para actualizar o
`--staging-root` para un HOME desechable; ambos exigen el mismo hash. Consulta
[instalación sin conexión](installation.md#instalación-sin-conexión-y-vista-previa).

No ejecutes `scripts/install.py` extraído de una descarga sin autenticar. Para
cambios no publicados usa el instalador del código fuente revisado, como explica
[desarrollo](development.md). El broker conserva su instalación opcional separada
y no se activa mediante el setup de usuario.

## Procedencia oficial de la compilación

Desde Preview 11, GitHub Actions compila y prueba el código del tag exacto y
compara el SHA256 de todo el paquete con el fijado en ese repositorio. Publica el
artefacto inmutable de la misma ejecución, sin sustituirlo por una compilación
local. Una diferencia impide publicar.

Cada release incluye `build-record.json` (commit, tag, ejecución, herramientas y
hashes) y `.tar.gz.sigstore.json`. La atestación GitHub/Sigstore vincula el hash del
paquete con el commit y el workflow Release. El registro JSON sirve para
inspección; comprueba la firma en lugar de confiar solo en ese archivo.

Con GitHub CLI, verifica el paquete descargado usando el SHA exacto de la release
y de la solicitud del Marketplace:

```bash
gh attestation verify omarchy-automations-0.1.0-dev-linux-amd64.tar.gz \
  --repo PuroDelphi/omarchy-automations \
  --signer-workflow PuroDelphi/omarchy-automations/.github/workflows/release.yml \
  --source-ref refs/tags/v0.1.0-preview.11 \
  --source-digest REVIEWED_COMMIT_SHA \
  --deny-self-hosted-runners
```

Sustituye `REVIEWED_COMMIT_SHA` por el commit completo revisado. La comprobación
rechaza bytes distintos o un commit de origen diferente. Para una firma guardada,
añade `--bundle omarchy-automations-0.1.0-dev-linux-amd64.tar.gz.sigstore.json`.
Consulta la [documentación de verificación](https://cli.github.com/manual/gh_attestation_verify).

El instalador sigue exigiendo el hash del repositorio de confianza; no ejecuta
GitHub CLI ni descarga otra fuente de confianza silenciosamente. La procedencia
certifica el origen registrado de la compilación, no la seguridad de cualquier
código ni de una cuenta del publicador comprometida.

## Qué se comprueba

`test-release-package.py` genera dos archivos idénticos, verifica hashes y ejecuta
instalación/actualización/retirada desde el contenido extraído en HOME temporal,
sin activar servicios del host. `test-setup.py` comprueba setup precompilado en
modo gestionado y panel Git, conserva archivos y rechaza paquetes corruptos o inseguros.

También se comprobó compilación independiente con Go 1.26.8 en Linux amd64: dos
árboles y cachés inicialmente vacías producen binarios idénticos. Comparten
herramienta y caché de módulos; `GOPROXY=off` evita descargas. No acredita otras
herramientas o plataformas.

El proyecto usa [MIT](../../LICENSE); conserva también los
[avisos de terceros](../third-party-notices.md). La aceptación de versión estable
continúa en el [roadmap](../../ROADMAP.md).
