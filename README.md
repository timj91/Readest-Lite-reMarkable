# Readest Lite for reMarkable

A port of Readest Lite to reMarkable tablets. [Readest](https://github.com/readest/readest) is an open-source e-reader app. Readest Lite is its version for small e-readers, which runs without a web browser engine. This port runs from AppLoad and syncs with a Readest account.

> [!WARNING]
> **Disclaimer.** This software is provided as is, without warranty of any kind, express or implied. Installing it requires modifying the tablet, which can cause data loss, make the tablet unusable, or affect reMarkable's warranty and support. Use it at your own risk. The authors and contributors are not liable for any damage, data loss, or other claim arising from its use. Back up the tablet first. See sections 15 and 16 of the [license](LICENSE).
>
> This is an unofficial project. It is not made, endorsed, or supported by Readest, reMarkable, or the makers of AppLoad, Vellum, or reManager. Report problems [here](https://github.com/timj91/Readest-Lite-reMarkable/issues), not to them.

## Screenshots

Taken in an emulator at the Move's screen size. Colors are softer on the device.

| Library | Menus | Contents | Text size and spacing |
| :---: | :---: | :---: | :---: |
| <img src="docs/images/library.png" alt="Library"> | <img src="docs/images/menus.png" alt="Menus"> | <img src="docs/images/contents.png" alt="Contents"> | <img src="docs/images/font.png" alt="Text size and spacing"> |

| Text selection | Highlights | Two columns | Settings |
| :---: | :---: | :---: | :---: |
| <img src="docs/images/selection.png" alt="Text selection"> | <img src="docs/images/highlights.png" alt="Highlights"> | <img src="docs/images/two-columns.png" alt="Two columns"> | <img src="docs/images/settings.png" alt="Settings"> |

## Features

- Reads EPUB files, with adjustable fonts and margins, in one or two columns.
- Syncs books, reading position, highlights, and notes with Readest, in both directions.
- Highlights in five colors with a finger or the pen. Black and white on the reMarkable 1 and 2.
- Turns Wi-Fi on to sync and off again afterwards. Page turns never turn it on. Flight mode is respected.
- Changes no system files.

PDF files and handwriting are not supported. See [known gaps](docs/known-gaps.md).

## Device support

| Tablet | Status |
| --- | --- |
| reMarkable Paper Pro Move ("Move" below) | Tested on the device, OS 3.29. |
| reMarkable Paper Pro | Built and tested in an emulator only. |
| reMarkable 2 | Built and tested in an emulator only. |
| reMarkable 1 | Built and tested in an emulator only. |

## Readest version

Based on Readest 0.12.26 (November 26, 2026) plus the 640 changes that followed it, up to commit [`7263d489b`](https://github.com/readest/readest/commit/7263d489bb65f05876dd38b158a29e2236e398c3) (December 22, 2026). Readest Lite was added to Readest after 0.12.26 and isn't in a numbered Readest release yet.

This port will follow Readest as it gains features. [`READEST_VERSION`](READEST_VERSION) holds the exact commit, and the [changes](CHANGELOG.md) list it for each release. See [updating to a newer Readest](docs/building.md#updating-to-a-newer-readest).

## Requirements

1. **Developer mode**, on the Paper Pro and the Move. **Turning it on erases the tablet.** See [reMarkable's instructions](https://developer.remarkable.com/documentation/developer-mode). The reMarkable 1 and 2 don't need it.
2. **AppLoad 0.6.0**, installed with [reManager](https://github.com/rmitchellscott/reManager) (Mac, Windows, Linux, Android) or [Vellum](https://github.com/vellum-dev/vellum-cli) (command line).
3. **A USB connection.** The tablet's SSH password is under Settings, General, Help, Copyrights and licenses.

## Install

1. Download the file for the tablet from [Releases](https://github.com/timj91/Readest-Lite-reMarkable/releases).
2. Open a terminal in the download folder and run one of these:

   ```sh
   # Paper Pro and Move
   ssh root@10.11.99.1 'tar -xz -C /home/root/xovi/exthome/appload' < readest-lite-move.tar.gz
   ```

   ```sh
   # reMarkable 1 and 2
   ssh root@10.11.99.1 'tar -xz -C /home/root/xovi/exthome/appload' < readest-lite-rm1-rm2.tar.gz
   ```

3. Run the Wi-Fi check. It records how the tablet reports flight mode, which the app needs before it can turn Wi-Fi on by itself:

   ```sh
   ssh -t root@10.11.99.1 sh /home/root/xovi/exthome/appload/readest-lite/wifi-check.sh
   ```

4. In AppLoad, tap **Reload**, then **Readest Lite**.

The [install guide](docs/install.md) covers Windows, verifying the files, updating, removing, and troubleshooting.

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
