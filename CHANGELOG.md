# Changes

## 0.1.9

Built from Readest at [`7263d489b`](https://github.com/readest/readest/commit/7263d489b), for AppLoad 0.6.0.

- The installer can put Readest in the tablet's own menu, under AppLoad, on a Paper Pro or a Move with OS 3.29. It asks first, watches the restart this needs, and takes the line out again if something goes wrong.
- The installer can remove what it installed: the menu line alone (`--remove-menu`), or everything (`--remove`).
- A book opens with two refreshes of the screen: a frame around the tapped cover, then the finished page. Until then the library stays on the screen. In an emulator it was 9 on the Paper Pro and 7 on the Move.
- A chapter that loads while the sidebar is being closed gets columns of the right width. Its lines were cut off at the right edge of the page.
- With two columns, selecting text no longer turns the page where a new chapter starts in the right column. The page went back as the finger lifted.
- A stroke of the pen in a book selects text at once and never turns the page. The pen had to rest for half a second first, or the stroke counted as a swipe. On a blank page, a stroke of the pen does nothing; it no longer adds a bookmark or shows the toolbar. Taps of the pen still turn pages, and so do taps and swipes of a finger.
- The menu of a selection stays open when the hand that holds the pen touches the page. It closed as the pen was lifted, most often in the left column.
- The page stays on the screen when AppLoad's bar is pulled down. The screen turned white, so that no shadow of the page would stay after closing from the bar. A touch with five fingers clears such a shadow, and no longer turns the page in a book.
- A tap on the sync line in the menu of a book shows that the book is syncing, then when it was synced, or that it failed. It turned Wi-Fi on and synced before, but showed nothing. It now brings highlights from other devices too. The menu keeps its size meanwhile.
- A book tapped soon after the start opens sooner. While the library synced, it drew every cover again up to eight times, two pages out of sight included, and the tap waited. Covers are now drawn again only when they change, and the pages out of sight are made row by row. In an emulator, with 499 books, the longest wait for the first page went from 4.5 to 3 seconds.
- The app gives its window back a moment before it ends, and not while a finger is on the screen. AppLoad 0.6.0 takes a window down in two steps that can get in each other's way, inside the tablet's own interface. Closing takes about 1 second longer.
- On the Paper Pro, the sidebar of a book opens sooner. It stays ready while it is out of sight. A pinned sidebar moves the page over at once: the page shows as it was, without a column that doesn't fit, and is laid out for its new width right after. In an emulator, the sidebar went from 1.6 to 0.4 seconds, and with 381 annotations from 6.5 to 0.8 seconds.
- A book with hundreds of annotations opens and lays out sooner. The page comes first, and the list in the sidebar follows. Highlights are measured together and drawn once; before, every one made the app lay out the page again. In an emulator, with 381 annotations, the first page went from 5.4 to 2.4 seconds.
- Annotations without a page number get one. The app looked for it in the background after every opening, failed for each annotation, and started over the next time. Highlights made during the search are kept.
- A book that has one style for upright pages and another for wide ones no longer stops the screen. In two columns the app could go back and forth between the two styles and draw nothing more. If a page doesn't settle for another reason, it is now drawn as it is.
- The lists of annotations and bookmarks in the sidebar show four lines of each instead of three, in text two pixels smaller.
- The page no longer moves by half a pixel when the chapter before it loads. It took a refresh of the whole screen.
- The library's menu with the three dots opens sooner. In an emulator, it went from 1.3 to 0.5 seconds.
- In the table of contents, a part whose title page holds only a few words shows the right page number.
- The top and bottom edges of a book no longer open the toolbar. A tap in the middle of the page does, also on a picture that fills the page. On the Paper Pro, a tap on the reading progress now hides it, and a second tap shows it again, as on the Move.
- Instant Draw is hidden: its button in a book, its entry in the Quick Action menu, and its setting. The app saved what was drawn but couldn't show it. Highlights with the pen work as before. Drawings made on other devices are kept and synced.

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
