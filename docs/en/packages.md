# Runtime packages and reproducibility

[Español](../es/packages.md) · [Installation](installation.md)

The packager produces development artifacts for Linux amd64. Publishing a preview
does not complete the deferred roadmap checks or make it a stable release.
Only verified architectures are advertised. The no-compiler setup is described
in the installation guide; this chapter explains how maintainers build packages.

## Build from source

```bash
make build
python3 scripts/package-release.py
python3 scripts/test-release-package.py
python3 scripts/test-reproducible-build.py
```

`make build` uses `-trimpath -buildvcs=false`: binaries omit local build paths and
changing repository state. Use the Go version declared in `go.mod` and dependencies
pinned by `go.sum`; reproducing a build requires the same toolchain, source,
platform and flags. Archive determinism alone does not prove compiler reproducibility.

The output is `dist/omarchy-automations-<version>-linux-amd64.tar.gz` and its
`.sha256` file. Version comes from the binaries and must match the QML contract
and manifest base version. `release.json` records version, contracts, platform
and each file's SHA256. The optional broker retains its separate protocol.

The tar.gz normalizes ordering, permissions, ownership and timestamps, including
the gzip header. Explicit input roots include binaries, UI, the runtime installer, templates,
examples, schemas and documentation. Profiles, Git metadata, caches and credentials
are excluded; symlink inputs are rejected. `scripts/setup.py` stays in the Git
checkout, where it pins the archive digest, and is not bundled into that archive.

## Install a downloaded package

From the trusted checkout matching the release, use the offline setup path:

```bash
python3 scripts/setup.py --archive /absolute/path/omarchy-automations-0.1.0-dev-linux-amd64.tar.gz
```

Keep the adjacent `.tar.gz.sha256` file. Setup checks the checkout-pinned digest
before extracting or executing any packaged binary; the checksum shipped beside
the archive cannot authenticate a replacement. Use `--update` for an existing
installation or `--staging-root` for a disposable HOME; both enforce the same pin.
See [offline installation](installation.md#offline-installation-and-preview).

Do not execute `scripts/install.py` extracted from an unauthenticated download.
For unpublished source builds, use the installer in your reviewed source checkout
as described in [development](development.md). The broker remains a separate
optional installation and is not activated by user setup.

## What is verified

`test-release-package.py` builds two byte-identical archives, validates hashes and
runs install/update/uninstall from extracted content in a staging HOME, without
activating host services. `test-setup.py` checks prebuilt setup in managed and
Git-panel modes, preserves checkout files, and rejects corrupt or unsafe archives.

Independent compilation was also checked with Go 1.26.8 on Linux amd64: two source
trees with initially empty build caches produce identical binaries. They share
the toolchain and module cache; `GOPROXY=off` prevents downloads. This evidence does
not establish reproducibility on other toolchains or platforms.

The project uses [MIT](../../LICENSE); preserve the
[third-party notices](../third-party-notices.md) as well. Final stable-release
acceptance remains tracked in the [roadmap](../../ROADMAP.md).
