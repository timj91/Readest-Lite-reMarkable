# Changes

## 0.1.8

Built from Readest at [`7263d489b`](https://github.com/readest/readest/commit/7263d489b), for AppLoad 0.6.0.

- The library shows pages of whole covers instead of a scrolling list, while E-Ink Mode is on. A swipe or a button turns one page. A bar shows the page and the number of books. Paging comes from Readest ([#9361](https://github.com/readest/readest/pull/9361), [#9464](https://github.com/readest/readest/pull/9464)).
- Covers in the library stand closer together. With automatic columns, a page of books has 12 on the Move and 24 on the Paper Pro.
- Compact, a new display mode of the library for E-Ink Mode, shows covers without titles, with the reading progress in a bar below each: 16 books on a page on the Move, 42 on the Paper Pro.
- Lists stop when the finger lifts. A large library could go back to its top after a flick.
- The screen is cleared when the app closes, and when AppLoad's bar is pulled down. Covers stayed visible on the tablet's own screens. Closing takes about 1.6 seconds longer.
- A highlight that is dragged past the end of a page goes on into the next page. The book could jump back by many pages, and the change was lost.
- On the Paper Pro, a new selection that is dragged into the bottom corner turns the page.
- When a selection is closed, the letter "f" keeps its top rows of pixels.
- With Override Book Layout on, a book that marks most of its text as quotations is centered. Its text stood too far to the right.
- The drop-down lists in Settings open, and a second tap closes them.
- The font lists show only fonts that are on the tablet, each in its own look. Libron, Sourcerer, Roboto, Open Sans, and Noto Sans Mono are added. Before, most fonts in the lists were drawn in one serif font. Books set to Readest's default sans-serif font now show in Roboto instead of Noto Sans.
- Closing the color picker of a highlight color no longer ends in the error page. Dragging in the color picker works.
- The error page fits the Move's screen, and Try Again returns to the open book.
- The contents list of a book has less space between its rows.
- The reading progress bar is gray.
- The controls for audio and Read Aloud are hidden. The app plays no sound.
- The sidebar of a book takes less processor time to draw.
- Tested in an emulator, for the Paper Pro and the Move. An earlier test build of 0.1.8 was checked on a Move. 0.1.8 hasn't been confirmed on a Paper Pro yet. The build for the reMarkable 1 and 2 wasn't tested; 0.1.3 was the last version tested for them, in an emulator.

## 0.1.7

Built from Readest at [`7263d489b`](https://github.com/readest/readest/commit/7263d489b), for AppLoad 0.6.0.

- In justified text, a selection covers every line to its end. The end of some lines stayed white ([#4](https://github.com/timj91/Readest-Lite-reMarkable/issues/4)).
- Settings: the rows and sections stand closer together, so more fits on a page. The space inside each box is the same on all sides.
- Settings on the Move: notes that were cut off after one line go on in a second line.
- In a book's lists of annotations and bookmarks, the text has the size set in Settings > Font > Default Font Size, and a line spacing of 1. It had a fixed size.
- The selected area is no longer sent to the screen a second time, which 0.1.5 added.
- Tested in an emulator, for the Paper Pro and the Move. A test build of the same app was tried on both devices. The build for the reMarkable 1 and 2 wasn't tested; 0.1.3 was the last version tested for them, in an emulator.

## 0.1.6

Built from Readest at [`7263d489b`](https://github.com/readest/readest/commit/7263d489b), for AppLoad 0.6.0.

- The app no longer stops when something changes just past the right edge of the screen, such as on the next page. This crash is in 0.1.4 and earlier versions too. On a Paper Pro, it stopped 0.1.5 when a book was opened.
- Includes all changes from 0.1.5.
- Tested in an emulator, for the Paper Pro and the Move. On a Paper Pro, the book that stopped 0.1.5 opens with 0.1.6. The build for the reMarkable 1 and 2 wasn't tested; 0.1.3 was the last version tested for them, in an emulator.

## 0.1.5

Withdrawn on the day of its release, because it could stop when a book was opened. Use 0.1.6.

Built from Readest at [`7263d489b`](https://github.com/readest/readest/commit/7263d489b), for AppLoad 0.6.0.

- The library shows at once when a book is closed, as it looked when the book was opened. It is replaced when the new one is ready, and a tap in the meantime counts. A library that was scrolled down stays where it was.
- On color screens, every green highlight is drawn in one light green, the green of reMarkable's own highlighter. The default green was too dark. The colors saved and synced don't change.
- The color picker shows the colors as they look on the page.
- In a book's list of annotations, each highlight has a dot in its color. The dots were black.
- The selected area is sent to the screen once more after the finger lifts. This was meant to stop parts of a selection from staying white on the Paper Pro. It didn't ([#4](https://github.com/timj91/Readest-Lite-reMarkable/issues/4)).
- Tested for the Paper Pro and the Move. The build for the reMarkable 1 and 2 wasn't tested; 0.1.3 was the last version tested for them, in an emulator.

## 0.1.4

Built from Readest at [`7263d489b`](https://github.com/readest/readest/commit/7263d489b), for AppLoad 0.6.0.

- The library shows sooner after a book is closed, and the covers show with it instead of after it ([#1](https://github.com/timj91/Readest-Lite-reMarkable/issues/1)).
- The About window shows the Readest version and the version of Readest Lite for reMarkable ([#2](https://github.com/timj91/Readest-Lite-reMarkable/issues/2)).
- Tested for the Paper Pro and the Move. The build for the reMarkable 1 and 2 wasn't tested; 0.1.3 was the last version tested for them, in an emulator.

## 0.1.3

Built from Readest at [`7263d489b`](https://github.com/readest/readest/commit/7263d489b), for AppLoad 0.6.0.

- Settings uses nearly the full height of the screen on the Paper Pro and the reMarkable 1 and 2. On the Move, it already did.
- The library no longer stays blank after a quick flick through many books. It could happen in all earlier versions.
- Wi-Fi that is switched off by hand during a sync stays off. A sync that started a little later could switch it on again.

## 0.1.2

Built from Readest at [`7263d489b`](https://github.com/readest/readest/commit/7263d489b), for AppLoad 0.6.0. The program is the same as in 0.1.0.

- `install.sh` uses an SSH key when the tablet accepts one, and finds the connected tablet by its name in `~/.ssh/config`. It asks for a password only when no key works.
- `install.sh` works when AppLoad has no apps yet. It makes the folder for them.
- `library-to-tablet.py` is included again. It works only with standard Readest installations on macOS.

## 0.1.1

Built from Readest at [`7263d489b`](https://github.com/readest/readest/commit/7263d489b), for AppLoad 0.6.0. The program is the same as in 0.1.0.

- `install.sh` checks the tablet, including AppLoad and its version, then installs or updates the app.
- The app recognizes flight mode on OS 3.29 by itself. The separate Wi-Fi check is no longer needed there.
- The download for the Paper Pro and the Move is now named `readest-lite-paper-pro.tar.gz`. It works for both.

## 0.1.0

First release. Built from Readest at [`7263d489b`](https://github.com/readest/readest/commit/7263d489b), for AppLoad 0.6.0.

- Runs on the reMarkable Paper Pro Move. The Paper Pro and the reMarkable 1 and 2 are built and tested in an emulator only.
- Syncs books, reading position, highlights, and notes with Readest.
- Turns Wi-Fi on to sync and off again, never for a page turn, and never in flight mode.
- Draws highlights in stronger colors on color e-ink.
