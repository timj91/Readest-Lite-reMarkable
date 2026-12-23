# Changes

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
