# Known gaps

## Not supported

- PDF files.
- Read Aloud.
- Handwriting. The pen only selects and highlights.
- Page rotation.
- Typing on a Type Folio. Its page and arrow keys turn pages.
- Word suggestions on the on-screen keyboards for Chinese and Japanese.

## Known behavior

- On OS versions other than 3.29, the app may ask before it turns Wi-Fi on. See [troubleshooting](install.md#troubleshooting).
- Nothing syncs while the tablet sleeps. Sync resumes on wake.
- After the app is closed from AppLoad's bar, it can keep running for up to a minute to send the last changes.
- reMarkable's own sync may start when Wi-Fi comes on, and be interrupted when it goes off.
- The tablet's Wi-Fi switch may show the wrong state while the app has Wi-Fi on.
- A quick flick can be ignored while the app is busy. The next one works.
- On the Move, two long page titles in Settings, such as "Behavior > Customize Toolbar", are cut off.
- After a flick, a large library sometimes goes back to its top. This was seen on a Paper Pro. The cause is known: the movement after a flick turns around when the app takes longer than a third of a second to draw one picture. A fix is being tested.
- After a selection is closed, one or two rows of pixels at the top of an "f" can be missing until the next page turn.
- If the tablet's storage is full, changes made since the last successful save are lost when the app closes, without a message. Earlier data is kept.
- If the battery runs out during a sync, Wi-Fi may stay on.

## Not tested

- The reMarkable 1 and 2, on a device. In an emulator, version 0.1.3 was the last one tested for them.
- Battery use over time.
- OS versions other than 3.29.
