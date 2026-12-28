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

scripts/build-app.sh arm64    # Paper Pro and Move
scripts/package.sh arm64

scripts/build-app.sh arm32    # reMarkable 1 and 2
scripts/package.sh arm32
```

A test build says so in **About Readest** when it is built with its number: `READEST_LITE_TEST=test1 scripts/build-app.sh arm64`. A release is built without it.

The first build for each processor takes 15 to 30 minutes. The packages are written to `dist/`.

## Repository contents

| Folder | Contents |
| --- | --- |
| `patches/` | The changes to Readest |
| `package/` | The start script, icon, fonts, and Wi-Fi check that go in the download |
| `scripts/` | The install script, the library copy script, and what fetches, builds, and packages |
| `tests/` | The test suite, its latest results, and the planted faults |
| `docs/` | Documentation |

`READEST_VERSION` holds the exact Readest version. Each release includes the complete source with the patches applied.

## Changing the code

Edit the files in `readest/`, build, and run [the tests](testing.md#running-the-suite) that the change touches (`-k`). To save the edits as a patch:

```sh
cd readest && git diff > my-change.patch
```

`packages/foliate-js` is a repository of its own, so `git diff` leaves it out. Its patch comes from:

```sh
cd readest/packages/foliate-js && git diff --src-prefix=a/packages/foliate-js/ --dst-prefix=b/packages/foliate-js/
```

The line in the tablet's own menu is in `package/menu`. After changing `icon.svg`, build `readest-menu.rcc` with Qt's `rcc --binary`, from a `.qrc` file that names it `/readest-menu/icon`. The numbers in `readest-menu.qmd` stand for names in the tablet's software, and come from AppLoad's file of the same version.

## Updating to a newer Readest

1. Put the new commit in `READEST_VERSION`, remove `readest/`, and run `scripts/fetch.sh`. It stops at a patch that no longer applies.
2. Resolve the conflicts in `readest/`, and write the patches again with `git diff`.
3. Build both versions, and run [the suite](testing.md#running-the-suite) for the Paper Pro and the Move.
4. Update the Readest version in the README and the changelog.

## Publishing a release

1. Set `VERSION` in `scripts/install.sh`. Build and package both versions, and run `scripts/source-archive.sh`.
2. Run the full suite once for the Paper Pro and once for the Move. Run it for the reMarkable 1 and 2 only when a problem was reported on one of them since their last run. `docs/testing.md`, `docs/test-results.md`, and the release notes say which version was last tested for them. After a small fix, run only the tests it touches (`-k`, or `--again` for those that failed). `docs/testing.md` says what was run again.
3. `scripts/stage-release.sh VERSION NOTES.md` checks that the program in each download says it is that version, with no test number, and puts the files on a temporary branch, `release-files-VERSION`.
4. `scripts/publish-release.sh VERSION` creates the release from that branch, downloads it again, compares the checksums, and deletes the branch. It needs a GitHub login that may write to the repository, and runs on a Mac or Linux.
