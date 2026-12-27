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

**Touch, pen, and buttons.** Touches are ignored while the pen is in use. Taps in the strip where AppLoad's bar is pulled down don't turn the page.

**Leaving.** Before the window closes, the app fills it with white and asks AppLoad for a full refresh. AppLoad's close button takes the window away first, so the app does the same when AppLoad's bar is pulled down. The page comes back when the bar is gone, or at a touch.

**Wi-Fi** (`wifi.rs`). The app asks NetworkManager, the tablet's own network service, to turn Wi-Fi on for a sync, and off again if it was off. A separate watcher turns it off if the app is killed. A change made by the user or the tablet in the meantime takes priority.

**Offline changes** (`unsentSync.ts`). Changes that couldn't be sent are recorded and go with the next sync, including those for books that have been closed.

**E-ink.** Highlights use stronger colors on color e-ink. Settings uses the full height of the screen, and its scrollbar stays visible. Messages wrap instead of being cut off. Lists don't glide after a flick, and the library is shown in pages.

**Audio.** The start script sets `READEST_LITE_NO_AUDIO`, and Readest then hides its controls for audio and Read Aloud. Their code is unchanged.

## Patches

The changes are in [`patches/`](../patches), on top of one fixed version of Readest.

| Patch | Contents |
| --- | --- |
| `01-tablet.patch` | AppLoad window, touch, pen, Wi-Fi, scrolling, drop-down lists, fonts, and the kept picture of the library (Rust, JavaScript) |
| `02-sync.patch` | Sync for a tablet that is mostly offline (TypeScript) |
| `03-eink.patch` | Colors, messages, scrollbars, spacing, font lists, the error page, and highlights across pages (TypeScript) |
| `04-library.patch` | The library in pages, Compact, a faster return to it, and the version in the About window (TypeScript) |
| `05-no-audio.patch` | Hides the controls for audio and Read Aloud (TypeScript) |

All other code is Readest's, unchanged.

## Startup

AppLoad runs [`run.sh`](../package/run.sh). It identifies the tablet, sets the screen size and scale, and starts the program. Before the first start, it writes these settings: e-ink mode, color if the screen supports it, page numbers by screen, and usage statistics off.
