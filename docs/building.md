# Building

Requires a 64-bit Linux computer with about 40 GB free, and:

- Git, curl, rsync, and make
- Rust, from [rustup](https://rustup.rs)
- Node 22 or newer, and pnpm 11
- Python 3
- clang, lld, llvm, meson, and ninja

From the root of the repository:

```sh
scripts/fetch.sh              # downloads Readest and applies the patches
scripts/build-frontend.sh     # builds the interface

scripts/build-app.sh arm64    # Move
scripts/package.sh arm64

scripts/build-app.sh arm32    # reMarkable 1 and 2
scripts/package.sh arm32
```

The first build for each processor takes 15 to 30 minutes. The packages are written to `dist/`.

## Repository contents

| Folder | Contents |
| --- | --- |
| `patches/` | The changes to Readest |
| `package/` | The start script, Wi-Fi check, icon, and fonts that go in the download |
| `scripts/` | Fetching, building, packaging, and the library copy script |
| `tests/` | The test suite, its latest results, and the planted faults |
| `docs/` | Documentation |

`READEST_VERSION` holds the exact Readest version. Each release includes the complete source with the patches applied.

## Changing the code

Edit the files in `readest/`, build, and run [the tests](testing.md#running-the-suite). To save the edits as a patch:

```sh
cd readest && git diff > my-change.patch
```
