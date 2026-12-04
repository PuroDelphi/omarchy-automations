# Límites de seguridad y verificación

[English](../en/security.md) · [Guía de usuario](user-guide.md) · [Permisos y opciones](options.md)

Los datos remotos no conceden permisos. Activar vincula permisos con recursos y
revisiones revisados; ejecutar vuelve a comprobarlos. Conserva privadas las
credenciales de entrada y revisa qué puede hacer cada flujo habilitado. Un emisor
autenticado puede desencadenar los efectos autorizados para sus flujos coincidentes.

El socket de control local se restringe al mismo usuario Linux. No protege frente
a malware que ya se ejecuta como ese usuario, un administrador, kernel comprometido
o código malicioso que apruebes explícitamente. Scripts y comandos usan aislamiento
comprobado en el host; los permisos de directorios exponen todo el árbol elegido,
incluidos los sockets que contenga.

| Límite | Evidencia verificada |
|---|---|
| Firmas y replay | HMAC vincula cuerpo/timestamp/entrega; vectores GitHub y Slack, manipulación, cabeceras duplicadas, timestamps vencidos donde corresponda y deduplicación persistida. La identidad GitHub deriva de bytes firmados, no de su cabecera de entrega sin firmar. |
| Direcciones de salida | Restricciones IPv4/IPv6, rechazo de DNS mixto público/privado, excepciones exactas host:puerto, conexión directa a dirección validada, revalidación de respuestas cambiantes, sin seguir redirecciones ni usar proxies del entorno. |
| Inyección | Plantillas sin evaluación de código; escape JSON/form, argumentos literales tipados, separación de opciones y markup escapado en avisos; rechazo de configuración ambigua/no admitida. |
| Revocación | Cambiar revisión exige revisar. Revocar acciones, monitores, temporizadores y destinos privados bloquea su trabajo futuro, incluidos casos de cola/reintento comprobados. |
| Archivos y socket | Directorios privados, socket y credenciales con modo 0600, comprobación UID del peer; rechazo de symlinks, archivos especiales, modos inseguros y valores excesivos. FIFO se abre sin bloqueo antes de validar tipo. |
| Aislamiento efectivo | Pruebas reales systemd/Bubblewrap de límites cgroup CPU, memoria y procesos; restricciones de archivos/red/entorno; timeout y cancelación de descendientes. |
| Divulgación | Valores de credenciales excluidos de exportación de configuración, diagnóstico y vistas operativas; fallos OAuth controlados ocultan detalles del proveedor/transporte; scripts no heredan secretos fixture del entorno. |
| Broker administrativo opcional | Política exacta unidad/operación/UID, identidad del kernel, Polkit y autorización repetida; sin interfaz de comandos root arbitrarios. Pruebas separadas de systemd/Polkit aislados en el registro de validación. |

Familias representativas: `ingress_test.go`, `providers_test.go`, `egress_test.go`,
`lan_test.go`, `config_test.go`, `events_test.go`, `secrets_test.go`,
`diagnostics_test.go`, `scripts_test.go`, `isolation_host_test.go`,
`internal/local` e `internal/broker`. El [registro de validación](../validation.md)
recoge comandos, resultados y alcance de las integraciones.

## Autenticidad de paquetes sin conexión

Preview 9 corrige la [revisión del Marketplace #12619](https://github.com/omacom/omarchy-plugin-marketplace/issues/12619#issuecomment-7331286409):
`--archive` exige ahora el mismo SHA256 fijado en el repositorio que las descargas
HTTPS. Se aplica a instalación, actualización y staging antes de extraer, ejecutar
binarios, cambiar destinos o controlar servicios. Que los checksums adjuntos y por
archivo coincidan no autoriza otros bytes. Las entradas locales se copian como
archivos regulares con tamaño limitado a un directorio temporal privado; se
verifican y extraen esas mismas copias.

La fuente de confianza es el instalador del repositorio revisado. No autentica
un repositorio malicioso que un atacante pueda modificar. Los desarrolladores
prueban paquetes no publicados con una copia temporal cuyo hash fijan por separado;
producción no ofrece un argumento ni variable para omitir la comprobación.

## Editor y portapapeles

Qt 6.12 `TextInput` lee el contenido del portapapeles al recibir `dataChanged`
para actualizar `canPaste`, aunque el usuario no pegue nada. Limitar la longitud
del campo, ocultar el diálogo o filtrar teclas no limita esa lectura previa.
La revisión del Marketplace
[12619](https://github.com/omacom/omarchy-plugin-marketplace/issues/12619#issuecomment-6345792704)
identificó esta ruta en Preview 7.

Preview 8 ejecuta todos los controles editables en el servicio separado descrito
en [arquitectura](architecture.md). En la shell solo quedan el widget y un lanzador
sin entradas de texto. Se verifican los límites efectivos de memoria, swap, CPU y
tareas antes de iniciar Qt; si faltan, no se inicia. El contenido del portapapeles
no se devuelve al lanzador. Clics repetidos reutilizan el mismo editor.

Es una contención del fallo, no una corrección de Qt. Una oferta maliciosa todavía
puede bloquear o terminar el editor y perder cambios sin guardar. El lanzador
ofrece Reintentar y Reiniciar editor con una advertencia de esa pérdida. Teclado,
IME y pegado normal conservan el comportamiento nativo. Otros plugins y campos
propios de la shell necesitan su propia mitigación; esto cubre este plugin.

Las pruebas ofrecen texto acotado en un portapapeles offscreen: el campo Qt lee
20 de 20 ofertas y los componentes reales del widget y lanzador leen cero. Otra
prueba verifica los límites del kernel, agota intencionadamente la memoria del
editor, comprueba que la shell de prueba y el motor responden y recupera el editor.
No se altera el portapapeles real. Demuestran la ruta local de Qt y la separación
de procesos, no un productor Wayland malicioso contra el escritorio en uso.

## Límites prácticos

- Una firma GitHub no aporta timestamp confiable del evento. La deduplicación
  tiene retención; no garantiza frescura indefinida ni efectos externos exactamente
  una vez. El receptor debe implementar idempotencia cuando se necesite.
- Las excepciones HTTPS privadas autorizan un host y puerto, con validación de
  direcciones actuales. Un hostname permitido no garantiza que su aplicación
  remota u operador DNS sean confiables.
- El almacén explícito en archivo guarda texto plano protegido por permisos.
  El keyring puede fallar si no está disponible o está bloqueado; no debe pasar
  silenciosamente a texto plano. La integración real de cuenta Google OAuth/keyring
  sigue siendo una validación separada. No incrustes secretos en código o payloads.
- La configuración exportada incluye texto ordinario y código aprobado aunque
  excluya valores del almacén de credenciales. Revisa antes de compartir.
- Revocar y cancelar no deshace efectos ya aceptados fuera del motor. Investiga
  resultados inciertos antes de repetir trabajo.

## Reproducir desde el código fuente

```bash
go test -race ./...
QUATRRO_HOST_TEST=1 go test ./internal/core -run '^TestHostIsolation' -count=1 -v
```

El segundo comando crea unidades de usuario temporales y ejercita límites reales;
requiere el entorno systemd/Bubblewrap admitido. Las pruebas ordinarias omiten
integraciones que requieren activación explícita. La prueba de DNS cambiante usa
resolver controlado y receptor TLS local, no un servicio DNS público.
Son pruebas del proyecto y revisión de código, no una auditoría de intrusión
independiente ni garantía de haber eliminado toda vulnerabilidad posible.
