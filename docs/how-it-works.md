# How it works

Readest is a web app in a native shell. On a phone or computer, the shell uses a browser engine to draw the interface. reMarkable tablets don't have one.

Readest Lite is Readest's version for small e-readers, first made for the Kindle. It runs the same app code on QuickJS, a small JavaScript engine, and draws the interface with [Blitz](https://github.com/DioxusLabs/blitz). This port adds what a reMarkable needs.

```
Readest's interface and sync code
        │
Readest Lite: QuickJS runs it, Blitz lays it out, cairo paints it
        │
This port: AppLoad window, touch and pen, Wi-Fi
        │
AppLoad: the tablet's screen
```

The app is one self-contained program. It installs no libraries and changes no system files.

## What the port adds

**AppLoad window** (`qtfb.rs`). The app connects to AppLoad's `qtfb` socket and draws into shared memory. It reports the exact area that changed, which keeps e-ink refreshes small. An open page at rest refreshes nothing.

**Touch, pen, and buttons.** Touches are ignored while the pen is in use and for a second after it, since they come from the hand that holds it. A touch with three fingers or more is no tap. Taps in the strip where AppLoad's bar is pulled down don't turn the page. `READEST_LITE_PEN_SELECTS` makes a stroke of the pen in a book select text at once, and never turn the page. A pen that moves less than about 2 mm is a tap, which does what a finger's tap does. `READEST_LITE_NO_EDGE_BARS` keeps the top and bottom edges of a book from opening the toolbar, so the reading progress takes its taps.

**Leaving.** Before the window closes, the app fills it with white and asks AppLoad for a full refresh. AppLoad's own close button takes the window away before the app hears of it, so a shadow of the page may stay then. A touch with five fingers clears it.

**Wi-Fi** (`wifi.rs`). The app asks NetworkManager, the tablet's own network service, to turn Wi-Fi on for a sync, and off again if it was off. A separate watcher turns it off if the app is killed. A change made by the user or the tablet in the meantime takes priority.

**Offline changes** (`unsentSync.ts`). Changes that couldn't be sent are recorded and go with the next sync, including those for books that have been closed.

**E-ink.** Highlights use stronger colors on color e-ink. Settings uses the full height of the screen, and its scrollbar stays visible. Messages wrap instead of being cut off. Lists don't glide after a flick, and the library is shown in pages.

**Audio.** The start script sets `READEST_LITE_NO_AUDIO`, and Readest then hides its controls for audio and Read Aloud. Their code is unchanged.

**Drawing.** `READEST_LITE_NO_DRAWING` hides Instant Draw in the same way: the app can't show ink on a page. Drawings made on other devices are kept and synced.

## Patches

The changes are in [`patches/`](../patches), on top of one fixed version of Readest.

| Patch | Contents |
| --- | --- |
| `01-tablet.patch` | AppLoad window, touch, pen, Wi-Fi, scrolling, drop-down lists, fonts, and the kept picture of the library (Rust, JavaScript) |
| `02-sync.patch` | Sync for a tablet that is mostly offline (TypeScript) |
| `03-eink.patch` | Colors, messages, scrollbars, spacing, font lists, the error page, and highlights across pages (TypeScript) |
| `04-library.patch` | The library in pages, Compact, a faster return to it, and the version in the About window (TypeScript) |
| `05-no-audio.patch` | Hides the controls for audio, Read Aloud, and Instant Draw (TypeScript) |
| `06-book-pages.patch` | The width of a chapter that loads while the sidebar is closed, selecting where two chapters share a page, and drawing many highlights at once (JavaScript) |

All other code is Readest's, unchanged.

## The line in the tablet's menu

XOVI loads qt-resource-rebuilder into the tablet's interface, which can add to its screens while they load. AppLoad adds its own menu line this way. [`package/menu/readest-menu.qmd`](../package/menu/readest-menu.qmd) adds a second one below it, and asks AppLoad to start Readest Lite when it is tapped. It is made from AppLoad's file and is under AppLoad's license, GPL-3.0. `readest-menu.rcc` holds the icon, built from `icon.svg` with Qt's `rcc`.

The installer writes the tablet's OS version into the first line of the file. qt-resource-rebuilder skips the file on any other version, so an update can't meet a line made for an older menu. [`try.sh`](../package/menu/try.sh) runs on the tablet: it puts the two files in place, restarts the interface, reads its log for 40 seconds, and takes the files out again if the interface stops, turns the line down, or reports a fault.

## Startup

AppLoad runs [`run.sh`](../package/run.sh). It identifies the tablet, sets the screen size and scale, and starts the program. Before the first start, it writes these settings: e-ink mode, color if the screen supports it, page numbers by screen, and usage statistics off.
