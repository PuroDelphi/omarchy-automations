# Preparing an attested preview release

Finish every packaged file (README, roadmap, docs, QML, runtime support) before
calculating the pin. `scripts/setup.py`, the CI/release workflows and build record
helper are not inside the archive, avoiding a self-referential checksum.

Use the toolchain declared in CI (Go 1.26.8, Linux amd64, GOAMD64=v1,
CGO_ENABLED=1, GOFLAGS=-mod=readonly). GitHub's Ubuntu 24.04 build and Python 3.13
packager are the publication reference; local compiler/compressor differences may
produce different bytes and must not be waived.

```bash
make build
python3 scripts/package-release.py
python3 scripts/sync-release-pin.py --write --tag v0.1.0-preview.12
python3 scripts/package-release.py
python3 scripts/sync-release-pin.py --check --tag v0.1.0-preview.12
```

Commit and open a PR. CI rebuilds all binaries and the complete archive, then
runs `sync-release-pin.py --check` against the committed pin. It fails on a
mismatch. Its immutable Actions artifact retains the candidate package even when
that final comparison fails, to permit inspection. If necessary, inspect that
exact run's archive, set the pin in the PR to its calculated digest and rerun CI;
never remove the comparison or sign a failed candidate. Changes to packaged
inputs require a fresh candidate and pin.

After PR and exact-main CI pass, create a new annotated tag at that exact main
commit and push it. Update `.github/RELEASE_NOTES.md` before tagging. The tag must
equal `TAG` in setup. Do not create/upload the release from a workstation.

`release.yml` calls the same complete CI workflow with read-only permissions.
Only a successful build reaches publication. The publisher downloads that run's
artifact by immutable ID, rechecks the checkout pin and commit/run record, and
creates GitHub/Sigstore provenance for the actual archive and build record.
It verifies the attestation's repository, workflow, source ref and full commit;
checks that the remote tag still points to that commit; creates a draft with the
archive, checksum, record and Sigstore bundle; downloads and byte-compares those
assets; and publishes only after another provenance verification.

The publisher never overwrites an existing release or asset. A failed attempt
may leave a draft; inspect it before explicit recovery. A workflow rerun must not
silently replace published bytes. Previous tags remain immutable.

After release success, independently download and verify provenance and checksum,
test HTTPS/offline staging installation, and update the existing Marketplace
request to the exact main/tag SHA. Include the Release run, attestation URL,
archive digest and verification command. Marketplace approval remains manual.

## Español

Termina los archivos incluidos en el paquete antes de calcular el hash. CI compila
el commit y exige que el SHA256 del archivo completo coincida con el fijado en
`setup.py`. Si difiere, inspecciona el artefacto de esa ejecución y corrige el hash
en el PR; nunca omitas la comparación. La referencia de publicación es GitHub
Ubuntu 24.04, Go 1.26.8 y Python 3.13, con los parámetros indicados arriba.

Tras aprobar CI del PR y del commit final de main, crea y sube una etiqueta nueva
que coincida con `TAG`. El workflow Release repite las pruebas, descarga el
artefacto de esa misma ejecución, verifica su hash y procedencia, lo firma y
publica exactamente esos bytes. Adjunta registro de compilación y firma Sigstore;
verifica los archivos descargados antes de publicar. No subas paquetes locales
manualmente ni reemplaces archivos de releases existentes.

Una ejecución fallida puede dejar un borrador: inspecciónalo antes de recuperarlo.
Verifica la descarga pública y la instalación temporal, y actualiza el issue del
Marketplace con el SHA exacto, el run oficial y la atestación.
