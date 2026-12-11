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

## Official build provenance

Starting with Preview 12, GitHub Actions builds and tests the exact tagged source
and compares the entire rebuilt archive with the digest pinned in that checkout.
Publication consumes that same run's immutable artifact, without rebuilding or
substituting a workstation package. A mismatch prevents publication.

Each release includes `build-record.json` (commit, tag, run, toolchain and hashes)
and `.tar.gz.sigstore.json`. The GitHub/Sigstore provenance attestation binds the
archive's digest to the source commit and Release workflow. The record is useful
for inspection; verify the signature instead of trusting that JSON alone.

With GitHub CLI, verify the downloaded archive using the exact SHA shown on the
release and in the Marketplace request:

```bash
gh attestation verify omarchy-automations-0.1.0-dev-linux-amd64.tar.gz \
  --repo PuroDelphi/omarchy-automations \
  --signer-workflow PuroDelphi/omarchy-automations/.github/workflows/release.yml \
  --source-ref refs/tags/v0.1.0-preview.12 \
  --source-digest REVIEWED_COMMIT_SHA \
  --deny-self-hosted-runners
```

Replace `REVIEWED_COMMIT_SHA` with the full reviewed commit. GitHub CLI checks the
signature and expected build identity; different bytes or a different source
commit fail verification. For a saved attestation bundle, add
`--bundle omarchy-automations-0.1.0-dev-linux-amd64.tar.gz.sigstore.json`.
See [GitHub's verification documentation](https://cli.github.com/manual/gh_attestation_verify).

The normal installer still checks the trusted checkout pin; it does not invoke
GitHub CLI or silently fetch a new trust anchor. Provenance authenticates the
recorded build origin, not the safety of arbitrary source code or a compromised
publisher account.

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
