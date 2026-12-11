# Notas de versión de desarrollo — 0.1.0-dev

[English](../en/release-notes.md) · [Documentación](README.md)

Preview 12 añade procedencia oficial: CI compara el paquete compilado con el hash
del repositorio; el workflow del tag publica esos mismos bytes con una atestación
GitHub/Sigstore y un registro. Consulta [verificación del paquete](packages.md#procedencia-oficial-de-la-compilación).

Preview 12 también cierra el puerto local OAuth antes de notificar una cancelación
inmediata, incluso si el servidor HTTP aún no había empezado a atender.

Preview 10 usa `Commons.Color.accent` en las dos referencias del widget para evitar
la colisión de tipos de Qt 6.12 detectada por el verificador del Marketplace.
Conserva la autenticación sin conexión de Preview 9 y el aislamiento de Preview 8.

Preview 9 corrige la autenticación sin conexión: `--archive` exige el SHA256 fijado
en el repositorio de confianza para instalar, actualizar y probar en staging,
antes de extraer o ejecutar. Checksums manipulados no autorizan otro archivo.
Las copias temporales privadas y acotadas impiden sustituir el original entre la
verificación y extracción. Usa el repositorio que corresponde a la release;
las anteriores conservan sus hashes. Se mantiene la contención del portapapeles.

Preview 8 contiene el problema de disponibilidad del portapapeles señalado en
Marketplace #12619 separando el editor completo de la shell compartida. El lanzador
inicia un único servicio de usuario y verifica sus límites efectivos antes de
cargar controles Qt. Conserva la edición nativa, los hooks y las 38 plantillas.
Guarda los cambios antes de actualizar; un portapapeles malicioso todavía puede
interrumpir el editor separado. Consulta [editor y portapapeles](security.md#editor-y-portapapeles).

Versión preliminar publicada para Linux amd64; no es la versión estable 1.0.
Preview 7 añade creación visual de los seis hooks de Omarchy, un panel para
conectar eventos, campos sugeridos y operadores traducidos para condiciones,
edición de acciones dentro del flujo y 38 plantillas en inglés/español con búsqueda.
Las plantillas crean identificadores nuevos y entran deshabilitadas al borrador.
La gestión de hooks conserva archivos ajenos o modificados y rechaza enlaces
simbólicos. Commons.Color corrige una colisión con un tipo Qt que afectaba la paleta.

El paquete reproducible incluye estos cambios y su SHA256 está fijado en el
instalador. La etiqueta identifica el commit exacto de código. Se conservan la
herramienta de publicación de Preview 6 y los contratos de compatibilidad.

## Incluido

- Webhooks autenticados de entrada, entregas HTTPS, condiciones y permisos revisados por flujo.
- Notificaciones, servicios de usuario, comandos/scripts aislados, adaptadores locales, monitores y programación.
- Excepciones explícitas de red privada, implementación Google OAuth y broker administrativo instalado por separado.
- Controles/icono nativos, inglés por defecto, español persistente, diseño adaptable y etiquetas accesibles.
- Guías equivalentes, referencia de opciones, ejemplos completos, capturas, instalador y recuperación.

## Compatibilidad y actualización

Motor/CLI 0.1.0-dev, protocolo local 2, contrato de operaciones 1, contrato UI 1;
esquema SQLite 5. El broker opcional conserva protocolo 1. Los identificadores
quatrroctl, quatrrod.service y quatrro.automations conservan compatibilidad.
Instala juntos los componentes correspondientes y detén el motor antes de
actualizar. El instalador verifica archivos propios y registra respaldos; las
bases restauradas empiezan pausadas y sin permisos. Consulta la [guía](user-guide.md).

## Verificación y requisitos pendientes

Los binarios actuales Linux amd64 se reprodujeron idénticos con Go 1.26.8 en
árboles separados y cachés de compilación inicialmente vacías. Pasaron determinismo
del paquete, hashes e instalación/actualización/retirada del archivo extraído.
Las revisiones funcional, seguridad, UI nativa y documentación bilingüe constan
en el roadmap y registro de validación.

Quedan pendientes consentimiento/renovación/keyring con cuenta Google real y
pruebas de suspensión física/cierre completo de sesión. Fixtures de proveedor
y congelación de cgroup/reinicio de target no las sustituyen. El proyecto usa la [licencia MIT](../../LICENSE); los
[avisos de dependencias](../third-party-notices.md) conservan sus términos originales. Estos requisitos impiden declarar completada la versión 1.0.
