# Testing

The app was tested in two ways: an automated suite on a computer, and manual checks on the tablet.

## Automated suite

The suite runs the released program on a Linux computer, in an emulator of the tablet's processor and at the tablet's screen size. Stand-ins replace what the tablet and the network provide:

- **AppLoad.** Follows the source code of AppLoad 0.6.0. It sends touch, pen, and button events. A test fails if the app breaks AppLoad's protocol, or changes a pixel without reporting it.
- **Readest's server.** A local server that runs Readest's own sync code. No test uses a real account.
- **Wi-Fi.** Off, asleep, slow, dropping, out of range, or in flight mode.
- **The tablet's own interface**, for the install script and the menu line: it restarts well, doesn't start, stops, turns the line down, or reports a fault. The real menu isn't in the suite. The line was checked in it on both tablets.

Each test operates the app through its interface, then checks the picture on the screen, the saved files, and what reached the server.

There are 194 tests. **[Results for each test](test-results.md)**

The last full run for the Paper Pro and the Move was on version 0.1.9, before the release. All 194 tests passed for both, two of them for the Paper Pro in a second run. For the reMarkable 1 and 2, the last full run was on version 0.1.3. The 0.1.9 build for those two wasn't tested.

Version 0.1.5 passed 115 tests in the emulator, and then stopped on a Paper Pro when a book was opened. No test changed anything out of sight, past an edge of the screen. The new test does, and 0.1.4 and 0.1.5 fail it.

Some tests failed at first and passed when run again:

- **0.1.0, Paper Pro:** a book download that is cut off and retried failed once while the computer was under heavy load. It then passed 16 times in a row, and passed in the 0.1.1 run. The cause was not found.
- **0.1.0, reMarkable 1 and 2:** three tests assumed the Move's screen: selecting with the finger, selecting with the pen, and a full disk. The tests were corrected, and the app wasn't changed.
- **0.1.1, Move:** the new flight mode test failed because another test running at the same time stopped its app. The suite was corrected, and the test then passed three times out of three.
- **0.1.3, all tablets:** two faults in the app were found and corrected. The library could stay blank after a quick flick, and Wi-Fi that was switched off by hand during a sync could come back on. The app's own unit tests now cover both.
- **0.1.3, Paper Pro:** the first sign-in with a library of 461 books was slow while other tests ran, and the app then took longer than 5 seconds to close. Alone, it passed, and took as long as in 0.1.2.
- **0.1.4, Move:** highlights that go both ways between two devices failed once, at the step that picks a color, while other work loaded the computer. It then passed 10 times out of 10.
- **0.1.5, both tablets:** six tests stopped at once because of the computer: it lacked a program that the tests of the install and library scripts need, and the suite was in a folder that one Wi-Fi test covers up. With both corrected, they passed.
- **0.1.5, Move:** a new test took the look of the pressed close button for the first picture after closing a book. Another new test sometimes started before the library had scrolled. The tests were corrected, and the app wasn't changed.
- **0.1.6, Paper Pro:** two tests with a library of 461 books failed, and failed again when they were repeated: the library scrolled and then went back to its top. Repeated one at a time, they passed in most runs. Versions 0.1.4 and 0.1.5 do the same. It also happens on a Paper Pro.
- **0.1.7, Paper Pro:** the same two tests failed in the full run, in the same way, and passed when they were run again. The cause was found after the release: the movement after a flick turns around when the app takes longer than a third of a second to draw one picture.
- **0.1.8, Move:** in a full run on an earlier test build, two tests of selecting failed. After a selection was closed, the top row of pixels of tall letters stayed white until the next page turn. Earlier versions did this to the letter "f" only. The app was corrected before the last full run.
- **0.1.9, Paper Pro:** two tests failed on a test build because of the tests themselves. One dragged a finger over an empty part of the page, which turns the page. The other expected one certain length of a made-up chapter to go back and forth between two layouts; which lengths do so changes with the speed of the computer. Both were corrected, and the app wasn't changed.
- **0.1.9, both tablets:** a test of drawings from another device failed on a test build. While the app looked up missing page numbers, it wrote an old list of annotations back, and a highlight made in that time could be lost. The app was corrected before the last full run, and a new test makes highlights during that search.
- **0.1.9, Move:** a test that takes a highlight back to the page before failed because of the test itself. The start of the highlight goes to the start of a word, and with another font that word starts farther to the left than the test allowed. The test was corrected, and the app wasn't changed.
- **0.1.9, Paper Pro:** the test of the page number in two columns failed on a test build. The number stayed the same after some turns. A change in the app, which keeps the page on whole pixels, had moved the offset that the pages are counted from. The app was corrected, and the full run was started again.
- **0.1.9, Paper Pro:** in the last full run, two tests of the library failed because they waited too briefly while other tests ran. In one, a display mode was picked while the one before still loaded, and it showed a few seconds later. The tests now wait longer, the app wasn't changed, and both passed when they were run again.

The results mark a test "second run" when its latest result came from a second run.

## Checking the suite

Twelve faults were put into the app on purpose, one at a time, to confirm that the suite detects them. Eleven were detected at first. The twelfth led to a new test, which detects it.

| Fault | Detected |
| --- | --- |
| Red and blue swapped in the picture | Yes |
| Refreshed area one pixel column too narrow | Yes |
| Resting finger counted as a second press | Yes |
| AppLoad's strip at the top edge not guarded | Yes |
| Finger that never lifts not timed out | Yes |
| Wi-Fi never switched off again | Yes |
| Flight mode not checked | Yes |
| Page turns keep Wi-Fi on | Yes |
| Wi-Fi not switched off if the app is killed | Yes |
| Sync doesn't wait for a real connection | Yes |
| Page turns switch Wi-Fi on | Yes |
| Closing a book doesn't send the reading position | Yes |

The scripts are in [`tests/faults`](../tests/faults).

## On the device

Checked by hand on a reMarkable Paper Pro Move with OS 3.29:

| Check | Result |
| --- | --- |
| Start, menu, and close | Passed. Starts in 2 to 3 seconds |
| Page turns, finger and pen selection, palm rejection | Passed |
| Five distinguishable highlight colors | Passed |
| Two columns, sleep and wake, close and reopen | Passed |
| Sync in both directions, with a test account | Passed |
| Flight mode respected, changes kept | Passed |
| Whole library copied from a Mac, then signed in | Passed |
| Reading position synced to an iPhone | Passed |
| Wi-Fi off, asleep, and out of range | Passed |
| Battery use over a week | Not yet checked |

A test build of 0.1.7, the same app under another version number, was tried on both devices. Selections in justified text reach the end of every line. The new sizes in Settings and in the lists of annotations look as intended.

An earlier test build of 0.1.8 was checked on a Move: highlights across pages, closing without covers left on the screen, the library in pages, the contents list, the font and drop-down lists, Roboto and Open Sans, the hidden audio controls, and the progress bar. The parts that were added or changed after that build were tested in the emulator only: Compact, Libron, Sourcerer, the closer covers, a second tap that closes a font list, the centered text, the final shade of the progress bar, the color picker, and the error page. 0.1.8 was used on a Paper Pro after its release.

Test builds of 0.1.9 were used on both devices. The line in the tablet's menu works on both. On the Paper Pro, a library of 499 books showed after about 4 seconds, a first book after about 3, and a book with 381 annotations after about 4. An unpinned sidebar lies over the page there, as Readest made it, and a pinned one moves the page over. On an earlier test build, the Paper Pro's own interface restarted once as the app was closed with a menu open. Closing was changed after that, and the change hasn't been confirmed on a device.

On a reMarkable Paper Pro with OS 3.29, 0.1.3 was installed with `install.sh` and used. It works. The checks above were not repeated one by one.

Up to 0.1.7, use on the devices found seven problems that the suite had missed. All are fixed. Each now has a test, except the highlight colors, which were chosen on the device:

- The flight mode message was cut off.
- The end of some lines in a selection stayed white.
- On a Paper Pro, 0.1.5 stopped when a book was opened. With 0.1.6, the same book opens on the same tablet.
- The page number sometimes stayed the same after a page turn.
- An open library didn't sync after flight mode ended.
- The scrollbar in Settings disappeared.
- Highlight colors were too pale on the screen.

## Not tested

- The reMarkable 1 and 2 on a device. They were last tested in an emulator, each at its own screen size, with version 0.1.3. Later builds for them are untested until someone reports a problem on one.
- Battery use.

## Running the suite

Requires Linux, root (each test gets its own network and `/tmp`), QEMU, Node, Xvfb, ImageMagick, and Python with NumPy and Pillow.

```sh
git clone https://github.com/asivery/rm-appload
cd tests
sudo APPLOAD_SRC=../rm-appload python3 run.py --app ../dist/paper-pro/readest-lite --out ~/lite-tests
```

One run takes about 20 minutes. For the Paper Pro, add `--model 'Paper Pro'`. For the reMarkable 1 and 2, add `--model 'reMarkable 2'`, use `../dist/rm1-rm2/readest-lite`, and install `g++-arm-linux-gnueabihf`. `-k sync` runs only the tests with "sync" in their name.
