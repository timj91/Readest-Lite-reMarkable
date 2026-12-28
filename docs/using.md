# Usage

## Adding books

**From a Readest account.** In the library, open the menu and tap **Sign In**. Sign in with email and password, or scan the QR code with a device that's already signed in. Synced books appear on the shelf. Tap one to download it.

**From a computer.** Copy EPUB files into the Import folder. Then tap **+**, **From Local File**, select the book, and tap **Import**.

```sh
scp -O "Book.epub" root@10.11.99.1:/home/root/readest-lite/Import/
```

**A whole library.** On a Mac with a standard Readest installation, see [Copy a library from a Mac](library.md).

## Library

While **E-Ink Mode** is on, the library shows pages. Swipe, or tap the buttons in the bar at the bottom, to turn a page. The bar shows the page and the number of books. With **E-Ink Mode** off (Settings, Behavior), the library scrolls.

The menu with the three dots has the display modes:

| Mode | Books on a page, with automatic columns |
| --- | --- |
| Grid | Move: 12. Paper Pro: 24 |
| Compact | Move: 16. Paper Pro: 42. No titles, and the reading progress is in a bar below each cover. Only with **E-Ink Mode** on |

## Reading

| Action | Gesture |
| --- | --- |
| Turn the page | Tap or swipe |
| Show the menus | Tap the middle of the page |
| Hide or show the reading progress | Tap it at the bottom edge |
| Highlight | Drag with the pen, or hold and drag with a finger, then tap a color |
| Carry a highlight on to the next page | Drag its handle into the bottom right corner, wait for the page to turn, and keep dragging. The top left corner goes back a page |
| Return to the library | Move: tap the X. Paper Pro: tap the library button at the top left |
| Clear ghosting | Touch the screen with five fingers |

**Two columns.** Set in Settings, Layout. Suggested values:

| | Left and right margins | Maximum column width |
| --- | --- | --- |
| Move | 20 | 220 |
| Paper Pro | 36 | 420 |

## Fonts

| Kind | Included |
| --- | --- |
| Serif | Noto Serif, EB Garamond, Libron, Sourcerer |
| Sans-serif | Noto Sans, Open Sans, Roboto |
| Monospace | Noto Sans Mono |

## Custom fonts

Copy `.ttf` or `.otf` files into the Import folder:

```sh
scp -O FontName-*.ttf root@10.11.99.1:/home/root/readest-lite/Import/
```

Then, in an open book:

1. Open Settings, scroll to **Manage Fonts**, and tap **Import Font**.
2. Select all the styles of the font together. They are added as one font.
3. Go back, tap **Serif Font** or **Sans-Serif Font**, and select it. Custom fonts are at the top of the list.
4. Turn on **Override Book Font** for books that set their own font.

When signed in, Readest also saves the font to the account.

## Sync and Wi-Fi

These turn Wi-Fi on, wait for a connection, sync, and turn Wi-Fi off again if it was off:

- opening the library
- opening or closing a book
- adding a highlight or note
- downloading a book
- signing in
- tapping Sync

**Page turns never turn Wi-Fi on.** The reading position is sent with the next sync, or right away if Wi-Fi is already on.

**Flight mode is never changed.** Changes are kept and sync after flight mode is turned off.

**To stop the app from controlling Wi-Fi,** add this line near the top of `run.sh`:

```sh
export READEST_LITE_NMCLI=
```

## Page numbers

| Mode | Behavior | Setting |
| --- | --- | --- |
| By screen (default) | Every page turn adds one. After opening a book in the middle, the number can jump at the next chapter, while Readest measures the book | |
| Stable | The same number for the same place on every device. A page is a fixed amount of text, so a turn doesn't always change the number | Settings, hand icon, **Stable Page Numbers** |
| Printed book | Page numbers of the print edition, if the EPUB contains them. Otherwise, estimated from a page count entered by hand | Settings, Layout, **Reading Progress Style**, **Reference Pages** |

## Privacy

Readest's anonymous usage statistics are off by default in this port. The setting is under Settings, hand icon, **Help improve Readest**.

The app contacts Readest's servers only when signed in. Optional features such as dictionaries and translation contact their own services when used.
