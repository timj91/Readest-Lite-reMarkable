# Readest Lite for reMarkable

A port of Readest Lite to reMarkable tablets. [Readest](https://github.com/readest/readest) is an open-source e-reader app. Readest Lite is its version for small e-readers, which runs without a web browser engine. This port runs from AppLoad and syncs with a Readest account.

> [!WARNING]
> **Disclaimer.** This software is provided as is, without warranty of any kind, express or implied. Installing it requires modifying the tablet, which can cause data loss, make the tablet unusable, or affect reMarkable's warranty and support. Use it at your own risk. The authors and contributors are not liable for any damage, data loss, or other claim arising from its use. Back up the tablet first. See sections 15 and 16 of the [license](LICENSE).
>
> This is an unofficial project. It is not made, endorsed, or supported by Readest, reMarkable, or the makers of AppLoad, Vellum, or reManager. Report problems [here](https://github.com/timj91/Readest-Lite-reMarkable/issues), not to them.

## Screenshots

Taken in an emulator at the Move's screen size. Colors are softer on the device.

| Library | Library, Compact | Menus | Contents |
| :---: | :---: | :---: | :---: |
| <img src="docs/images/library.png" alt="Library"> | <img src="docs/images/compact.png" alt="Library, Compact"> | <img src="docs/images/menus.png" alt="Menus"> | <img src="docs/images/contents.png" alt="Contents"> |

| Text selection | Highlights | Two columns | Fonts |
| :---: | :---: | :---: | :---: |
| <img src="docs/images/selection.png" alt="Text selection"> | <img src="docs/images/highlights.png" alt="Highlights"> | <img src="docs/images/two-columns.png" alt="Two columns"> | <img src="docs/images/settings.png" alt="Fonts"> |

## Features

- Reads EPUB files, with adjustable fonts and margins, in one or two columns.
- Shows the library in pages of whole covers.
- Syncs books, reading position, highlights, and notes with Readest, in both directions.
- Highlights in five colors with a finger or the pen. Black and white on the reMarkable 1 and 2.
- Turns Wi-Fi on to sync and off again afterwards. Page turns never turn it on. Flight mode is respected.
- Starts from AppLoad, and on the Paper Pro and the Move also from the tablet's own menu.
- Changes no system files.

PDF files and handwriting are not supported. See [known gaps](docs/known-gaps.md).

## Device support

| Tablet | Status |
| --- | --- |
| reMarkable Paper Pro Move ("Move" below) | Version 0.1.3 was tested on the device, OS 3.29. Test builds of 0.1.9 were used on the device. |
| reMarkable Paper Pro | Version 0.1.3 was tested on the device, OS 3.29. 0.1.8 and test builds of 0.1.9 were used on the device. |
| reMarkable 2 | Not tested on a device. Version 0.1.3 was tested in an emulator. Later versions are built, but not tested. |
| reMarkable 1 | Not tested on a device. Version 0.1.3 was tested in an emulator. Later versions are built, but not tested. |

## Readest version

Based on Readest 0.12.26 (November 26, 2026) plus the 640 changes that followed it, up to commit [`7263d489b`](https://github.com/readest/readest/commit/7263d489bb65f05876dd38b158a29e2236e398c3) (December 22, 2026). Readest Lite was added to Readest after 0.12.26 and isn't in a numbered Readest release yet.

This port will follow Readest as it gains features. [`READEST_VERSION`](READEST_VERSION) holds the exact commit, and the [changes](CHANGELOG.md) list it for each release. See [updating to a newer Readest](docs/building.md#updating-to-a-newer-readest).

## Requirements

1. **Developer mode**, on the Paper Pro and the Move. **Turning it on erases the tablet.** See [reMarkable's instructions](https://developer.remarkable.com/documentation/developer-mode). The reMarkable 1 and 2 don't need it.
2. **AppLoad 0.6.0**, installed with [reManager](https://github.com/rmitchellscott/reManager) (Mac, Windows, Linux, Android) or [Vellum](https://github.com/vellum-dev/vellum-cli) (command line).
3. **A USB connection.** The tablet's SSH password is under Settings, General, Help, Copyrights and licenses.

## Install

On a Mac or Linux computer, with the tablet connected over USB, open a terminal and run:

```sh
curl -fLO https://github.com/timj91/Readest-Lite-reMarkable/releases/latest/download/install.sh
sh install.sh
```

The script first checks the tablet: model, OS version, AppLoad and its version, and free space. It stops if something is missing or too old, and says how to fix it. Then it asks, downloads the right file, installs it, and verifies it. To run only the checks, use `sh install.sh --check`.

On a Paper Pro or a Move with OS 3.29, the script then asks whether to put **Readest** in the tablet's own menu, under AppLoad. This is optional. It restarts the tablet's screens once, and the script takes the menu line out again if something goes wrong. See [the menu line](docs/install.md#readest-in-the-tablets-menu).

To start the app from AppLoad, open AppLoad, tap **Reload**, then **Readest Lite**.

To remove everything, use `sh install.sh --remove`.

To install by hand, or from Windows, use the files on the [Releases](https://github.com/timj91/Readest-Lite-reMarkable/releases) page: `readest-lite-paper-pro.tar.gz` works for both the Paper Pro and the Move, and `readest-lite-rm1-rm2.tar.gz` is for the reMarkable 1 and 2. The [install guide](docs/install.md) has the steps, and covers updating, removing, and troubleshooting.

**Copy a library from a Mac (optional).** `library-to-tablet.py` copies a whole Readest library to the tablet: books, covers, highlights, notes, and reading positions. After signing in, only changes are synced. It works only with standard Readest installations on macOS. See [Copy a library from a Mac](docs/library.md).

## Documentation

- [Install, update, and remove](docs/install.md)
- [Usage](docs/using.md)
- [Copy a library from a Mac](docs/library.md)
- [Known gaps](docs/known-gaps.md)
- [How it works](docs/how-it-works.md)
- [Building](docs/building.md)
- [Testing](docs/testing.md) and [test results](docs/test-results.md)
- [Changes](CHANGELOG.md)

## AI notice

The code, tests, and documentation were written by Claude, Anthropic's AI. The app was tested on the device by the repository owner. The [source](patches), [tests](docs/testing.md), and [results](docs/test-results.md) are all in this repository.

## Credits

- [Readest](https://github.com/readest/readest): the app and Readest Lite
- [AppLoad](https://github.com/asivery/rm-appload) and [XOVI](https://github.com/asivery/xovi), by asivery: running apps on reMarkable tablets
- [Vellum](https://github.com/vellum-dev/vellum) and [reManager](https://github.com/rmitchellscott/reManager), by [Mitchell Scott](https://github.com/rmitchellscott): installing AppLoad

[Full credits](CREDITS.md) list the libraries and fonts.

## License

[AGPL-3.0](LICENSE), the same as Readest.
