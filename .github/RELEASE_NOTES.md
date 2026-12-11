Preview 12 provides official, verifiable provenance for the Linux amd64 package.

GitHub Actions builds and tests the reviewed source, compares the entire rebuilt archive's SHA256 with the pin in that checkout, and retains the exact package and a build record. The tag-triggered Release workflow signs the package and build record with a GitHub/Sigstore provenance attestation and publishes those same bytes. It verifies the downloaded release before making it public. A mismatch stops publication.

The release includes the archive, its checksum, a Sigstore bundle and `build-record.json`. Verify the archive with:

```bash
gh attestation verify omarchy-automations-0.1.0-dev-linux-amd64.tar.gz \
  --repo PuroDelphi/omarchy-automations \
  --signer-workflow PuroDelphi/omarchy-automations/.github/workflows/release.yml \
  --source-ref refs/tags/v0.1.0-preview.12 \
  --source-digest COMMIT_FROM_THIS_RELEASE \
  --deny-self-hosted-runners
```

Replace `COMMIT_FROM_THIS_RELEASE` with the full commit listed below. The checkout SHA256 pin is still required during installation, including offline updates and staging. The prior clipboard containment and Qt compatibility fixes remain unchanged. Immediate Google authorization cancellation now closes the loopback listener before reporting completion, even when the HTTP server has not started serving yet.

This is a development prerelease, runtime 0.1.0-dev, with unchanged compatibility contracts. Manual runtime setup is still required; the administrative broker is optional. Physical session transitions and real Google OAuth acceptance remain deferred. Marketplace approval requires a separate maintainer review.

### Español

Preview 12 incorpora una prueba oficial de procedencia del paquete. GitHub Actions compila y prueba el commit revisado, compara el SHA256 del archivo completo con el hash fijado en ese código y publica exactamente esos bytes con una atestación firmada y un registro de compilación. También vuelve a descargar y verificar los archivos antes de hacer pública la release.

La firma permite comprobar el repositorio, el workflow, el tag y el commit de origen con el comando anterior. Se conservan la verificación sin conexión, el aislamiento del editor y la compatibilidad con Qt. La cancelación inmediata de Google cierra el puerto local antes de notificar que ha terminado. Continúa siendo una versión preliminar pendiente de la revisión independiente del Marketplace.
