# Credits

## The app

| Project | What it does here | License |
| --- | --- | --- |
| [Readest](https://github.com/readest/readest) | The app, and Readest Lite, which this port is built from | AGPL-3.0 |
| [foliate-js](https://github.com/readest/foliate-js) | Opens and pages the books | MIT |

## On the tablet

| Project | What it does here | License |
| --- | --- | --- |
| [AppLoad](https://github.com/asivery/rm-appload), by asivery | Runs the app in a window. Not included, except for one file: the line in the tablet's menu ([`package/menu/readest-menu.qmd`](package/menu/readest-menu.qmd)) is made from AppLoad's own | GPL-3.0 |
| [XOVI](https://github.com/asivery/xovi), by asivery | What AppLoad is built on. Not included | LGPL-3.0 |
| [Vellum](https://github.com/vellum-dev/vellum), by [Mitchell Scott](https://github.com/rmitchellscott) | Installs AppLoad. Not included | MIT |
| [reManager](https://github.com/rmitchellscott/reManager), by [Mitchell Scott](https://github.com/rmitchellscott) | Installs AppLoad through a graphical app. Not included | GPL-3.0 |

## Inside the program

| Project | What it does here | License |
| --- | --- | --- |
| [Tauri](https://github.com/tauri-apps/tauri) | The native shell | MIT or Apache-2.0 |
| [Blitz](https://github.com/DioxusLabs/blitz) | Lays out and draws the page | MIT or Apache-2.0 |
| [Stylo](https://github.com/servo/stylo) | Styles, from Firefox | MPL-2.0 |
| [Taffy](https://github.com/DioxusLabs/taffy) | Layout | MIT |
| [QuickJS-NG](https://github.com/quickjs-ng/quickjs) | Runs the JavaScript | MIT |
| [cairo](https://www.cairographics.org) | Painting | LGPL-2.1 or MPL-1.1 |
| [pixman](https://www.pixman.org) | Painting | MIT |
| [FreeType](https://freetype.org) | Text | FreeType License |
| [musl](https://musl.libc.org) | The C library | MIT |
| [mimalloc](https://github.com/microsoft/mimalloc) | Memory | MIT |
| [Turso](https://github.com/tursodatabase/turso) | The database | MIT |

The program also contains hundreds of smaller Rust and JavaScript packages. [`THIRD_PARTY_LICENSES.txt`](THIRD_PARTY_LICENSES.txt) lists each one with its license.

Portions of this software are copyright The FreeType Project. All rights reserved.

## Fonts

Noto Sans, Noto Sans Mono, Noto Serif, EB Garamond, Libron, Sourcerer, Roboto, Open Sans, and Inter, under the SIL Open Font License 1.1. Their copyright notices and the license are in [`package/fonts/LICENSES.txt`](package/fonts/LICENSES.txt).

## Books in the screenshots and tests

Screenshots: public domain books from [Standard Ebooks](https://standardebooks.org), with their covers. Standard Ebooks dedicates its work to the public domain ([CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)).

Tests: *Moby-Dick* by Herman Melville, in the [EPUB 3 samples](https://github.com/IDPF/epub3-samples) edition marked up by Dave Cramer, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

reMarkable is a trademark of reMarkable AS. This project is not affiliated with reMarkable or Readest.
