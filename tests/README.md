# Tests for Readest Lite on reMarkable

    APPLOAD_SRC=path/to/rm-appload python3 run.py --out ~/lite-tests

It runs as root on a Linux PC, never on the tablet. `run.py` lists what it needs. Each test has its
own network and `/tmp`, so nothing reaches Readest's servers. Expect about 20 minutes for one model. `--model` takes `'Paper Pro Move'` (the default), `'Paper Pro'`, `'reMarkable 2'`, and `'reMarkable 1'`.

- `standin.py`: plays AppLoad 0.6.0, its faults included. It sends touch, pen and buttons, and fails a test if the app breaks AppLoad's protocol or changes a pixel without announcing it. It has every model's screen, processor and message layout.
- `cloud.py`, `sync-server.mjs`: a local Readest server that runs Readest's own sync code (`server-src`) over a database in memory.
- `wifi.py`, `nmcli-on`: a stand-in for the tablet's Wi-Fi. It answers the app's `nmcli` calls and holds or cuts the link to the server, so Wi-Fi can be off, asleep, slow, dropping or in flight mode.
- `fixtures.py`: the sample books and the 461-book library.

| File | What it covers |
| --- | --- |
| `test_0_import` | First start, importing and opening a book |
| `test_1_screen` | The same pixels as Lite's own window, refreshes per page turn, nothing drawn at rest |
| `test_2_input` | Taps, swipes, buttons, finger and pen selection, palm, AppLoad's faults |
| `test_3_reader` | Highlights in five colors, one green for all, the dots in the list, the place kept, two columns, contents, 150 page turns |
| `test_4_lifecycle` | Failed starts, closing, being killed, full disk, damaged files, sleep |
| `test_5_library` | 461 books, odd names, broken books, a long book |
| `test_6_package` | The folders that go on the tablet, for both processors |
| `test_7_sync` | Place, highlights and deletions both ways, offline, conflicts, failing server, 461-book account |
| `test_8_by_hand` | Import and sign-in by touch, a wrong password |
| `test_9_closing` | The library shown at once after a book closes, taps before it is ready, a scrolled shelf, a save that fails |
| `test_9_install` | `install.sh`: every check, and that it installs only when all is well |
| `test_9_sideload` | `library-to-tablet.py`: a whole library copied over, then signing in |
| `test_9_pages` | The page number changes with every turn |
| `test_9_settings` | The scrollbar in Settings stays |
| `test_9_size` | The page, touch, pen and columns measured on the picture, the same on every screen |
| `test_9_wifi` | Every sync with Wi-Fi off, asleep, slow, dropping, without a network, in flight mode; page turns never turn it on; `wifi-check.sh` |

It can't show the e-ink panel, real touch and pen hardware, AppLoad itself, speed, battery, or how the tablet's own Wi-Fi behaves.

`results` holds the last full run on each screen. `faults/run.sh` breaks the app on purpose, one fault at a time, to check that the tests notice.
