# Test results

Every test, with its result for each screen, in an emulator. For 0.1.6, only the tests that its fix touches were run. The version is beside the screen. See [Testing](testing.md) for the method and its limits.

| Screen | Passed | Failed | Skipped |
| --- | --- | --- | --- |
| Move, 0.1.6 | 15 of 116 | 0 | 0 |
| Paper Pro, 0.1.6 | 15 of 116 | 0 | 0 |
| Move, 0.1.5 | 115 of 116 | 0 | 0 |
| Paper Pro, 0.1.5 | 115 of 116 | 0 | 0 |
| reMarkable 1 and 2, 0.1.3 | 107 of 116 | 0 | 0 |

"Passed, second run" means that it failed in the full run and passed when it was run again. [What happened](testing.md#automated-suite).

This page is written by [`scripts/test-report.py`](../scripts/test-report.py) from the suite's own output in [`tests/results`](../tests/results).

## First start and importing

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| The first start shows an empty library. Color matches the screen, page numbers count every turn, and usage statistics are off | Not run | Not run | Passed | Passed | Passed |
| A book imports and opens | Not run | Not run | Passed | Passed | Passed |
| The sample libraries for the other tests are whole (1, 16, and 461 books) | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_0_import.py`](../tests/test_0_import.py)

## The screen

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| The picture in AppLoad is the same, pixel for pixel, as in a normal window | Passed | Passed | Passed | Passed | Passed |
| No pixel is see-through | Passed | Passed | Passed | Passed | Passed |
| An open page at rest refreshes nothing | Passed | Passed | Passed | Passed | Passed |
| A page turn takes few e-ink refreshes | Passed | Passed | Passed | Passed | Passed |
| Something that changes out of sight, past any of the four edges of the screen, does no harm | Passed | Passed | Not run | Not run | Not run |
| A tablet held sideways still gets a picture | Passed | Passed | Passed | Passed | Passed |
| The refresh mode can be chosen, and a wrong name for it is ignored | Passed | Passed | Passed | Passed | Passed |

Source: [`tests/test_1_screen.py`](../tests/test_1_screen.py)

## Touch, pen, and buttons

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| Taps turn one page forward and back | Not run | Not run | Passed | Passed | Passed |
| Swipes turn one page each way | Not run | Not run | Passed | Passed | Passed |
| Page and arrow keys turn pages | Not run | Not run | Passed | Passed | Passed |
| Quick taps in a row all count | Not run | Not run | Passed | Passed | Passed |
| Hold and drag with a finger selects text | Passed | Passed | Passed | Passed | Passed |
| After a slow drag over several lines, the selected area is sent to the screen once more, and only once | Passed | Passed | Passed | Passed | Not run |
| Hold and drag with the pen selects text | Passed | Passed | Passed | Passed | Passed |
| A palm on the glass while using the pen changes nothing | Passed | Passed | Passed | Passed | Passed |
| The toolbar at the top edge takes taps | Not run | Not run | Passed | Passed | Passed |
| Pulling down AppLoad's bar leaves the page alone | Not run | Not run | Passed | Passed | Passed |
| A finger that slides off the window doesn't tap a corner | Not run | Not run | Passed | Passed | Passed |
| A finger that AppLoad never reports as lifted doesn't lock the screen | Not run | Not run | Passed | Passed | Passed |
| A resting finger that AppLoad reports twice turns one page, not two | Not run | Not run | Passed | Passed | Passed |
| A flood of touch events leaves it answering | Not run | Not run | Passed | Passed | Passed |
| Messages it doesn't know are ignored | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_2_input.py`](../tests/test_2_input.py)

## The page, measured on the picture

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| The page fills the screen, and no text runs off it | Not run | Not run | Passed | Passed | Passed |
| Taps and swipes turn one page | Not run | Not run | Passed | Passed | Passed |
| The finger selects the words it touches, near the top and near the bottom | Not run | Not run | Passed | Passed | Passed |
| The pen selects the words it touches, near the top and near the bottom | Not run | Not run | Passed | Passed | Passed |
| Two columns have a clear gap between them | Not run | Not run | Passed | Passed | Passed |
| A highlight is kept and synced | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_9_size.py`](../tests/test_9_size.py)

## Reading and highlights

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| All five highlight colors show at full strength, the text under them stays black, and they survive a close and a restart | Passed | Passed | Passed | Passed | Passed |
| A darker green from another device shows in the light green, and the saved color stays | Passed | Passed | Passed | Passed | Not run |
| Each highlight in the list of annotations has a dot in its color | Passed | Passed | Passed | Passed | Not run |
| With color off, highlights are black and white | Passed | Passed | Passed | Passed | Passed |
| The reading position is kept after a close and a restart | Not run | Not run | Passed | Passed | Passed |
| Two columns with wider margins | Not run | Not run | Passed | Passed | Passed |
| The contents panel jumps to a chapter | Not run | Not run | Passed | Passed | Passed |
| 150 page turns in a row, and memory doesn't grow | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_3_reader.py`](../tests/test_3_reader.py)

## Page numbers

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| Every one of 20 turns changes the page number | Not run | Not run | Passed | Passed | Passed |
| The same, in two columns | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_9_pages.py`](../tests/test_9_pages.py)

## Settings

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| The scrollbar stays on the screen and follows the page | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_9_settings.py`](../tests/test_9_settings.py)

## Libraries and odd files

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| A library of 461 books opens, scrolls, and opens a book | Not run | Not run | Passed | Passed | Passed |
| A very long book opens and closes | Not run | Not run | Passed | Passed | Passed |
| File names with accents, spaces, and Chinese characters work | Not run | Not run | Passed | Passed | Passed |
| Broken files are turned away, and the library stays whole | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_5_library.py`](../tests/test_5_library.py)

## Closing a book

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| The library shows at once, and is then replaced by the new one | Not run | Not run | Passed, second run | Passed | Not run |
| A tap on a book before the new library is ready opens that book | Not run | Not run | Passed | Passed | Not run |
| A tap where the new library has another book opens nothing | Not run | Not run | Passed | Passed | Not run |
| A library that was scrolled down stays where it was | Not run | Not run | Passed | Passed | Not run |
| When the book can't be saved, the question about it shows | Not run | Not run | Passed | Passed | Not run |

Source: [`tests/test_9_closing.py`](../tests/test_9_closing.py)

## Setting up by touch alone

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| Importing a book with the + button | Not run | Not run | Passed | Passed | Passed |
| Signing in on the on-screen keyboard, and getting the library | Not run | Not run | Passed | Passed | Passed |
| A wrong password says so | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_8_by_hand.py`](../tests/test_8_by_hand.py)

## Sync, against a local copy of Readest's own sync code

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| The reading position goes both ways | Not run | Not run | Passed | Passed | Passed |
| Highlights go both ways | Not run | Not run | Passed | Passed | Passed |
| A deleted highlight is deleted everywhere | Not run | Not run | Passed | Passed | Passed |
| The same highlight recolored on two devices settles on one color | Not run | Not run | Passed | Passed | Passed |
| Changes made offline on two devices both survive | Not run | Not run | Passed | Passed | Passed |
| Offline changes are sent once the tablet is back online | Not run | Not run | Passed | Passed | Passed |
| A server that fails or never answers never stops the reading | Not run | Not run | Passed | Passed | Passed |
| A book added on another device downloads and opens | Not run | Not run | Passed | Passed | Passed |
| Signing in on an empty tablet leaves a 461-book library whole | Not run | Not run | Passed | Passed | Passed |
| Closing the app while the library is still loading loses no books | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_7_sync.py`](../tests/test_7_sync.py)

## The install script

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| It recognizes the tablet, the OS, AppLoad and its version, and an open app, and stops without a change when something is wrong | Not run | Not run | Passed, second run | Passed, second run | Passed |
| It uses an SSH key, finds the connected tablet by its name in the SSH settings, and asks for a password only when no key works | Not run | Not run | Passed, second run | Passed, second run | Passed |
| It installs and updates, refuses a damaged download, and leaves the library and other apps alone | Not run | Not run | Passed, second run | Passed, second run | Passed |

Source: [`tests/test_9_install.py`](../tests/test_9_install.py)

## Copying a whole library from a Mac

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| 462 books and a highlight arrive whole, nothing changes on the Mac, and signing in downloads nothing and leaves the account as it was | Not run | Not run | Passed, second run | Passed, second run | Passed |
| It stops, and leaves the tablet as it was, when the tablet can't be reached, the connection breaks, a file arrives damaged, the app isn't installed or is open, or there is no library | Not run | Not run | Passed, second run | Passed, second run | Passed |

Source: [`tests/test_9_sideload.py`](../tests/test_9_sideload.py)

## Wi-Fi

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| Opening a book turns Wi-Fi on, syncs, and turns it off | Not run | Not run | Passed | Passed | Passed |
| Page turns never turn it on, and closing the book sends the place | Not run | Not run | Passed | Passed | Passed |
| Reading on after a sync doesn't keep it on | Not run | Not run | Passed | Passed | Passed |
| Going back to the library sends the place | Not run | Not run | Passed | Passed | Passed |
| A highlight turns it on, and it goes off again | Not run | Not run | Passed | Passed | Passed |
| Opening the library updates it, and a book downloads | Not run | Not run | Passed | Passed | Passed |
| Signing in turns it on | Not run | Not run | Passed | Passed | Passed |
| Starting again while the last page is still being sent | Not run | Not run | Passed | Passed | Passed |
| Wi-Fi switched off by hand during a sync stays off | Not run | Not run | Passed | Passed | Passed |
| If the app is killed during a sync, Wi-Fi still goes off | Not run | Not run | Passed | Passed | Passed |
| With Wi-Fi already on, page turns send the place | Not run | Not run | Passed | Passed | Passed |
| A closed book's changes go out with another book's sync | Not run | Not run | Passed | Passed | Passed |
| A sleeping connection is woken, and left on | Not run | Not run | Passed | Passed | Passed |
| A network that takes 14 seconds to join | Not run | Not run | Passed | Passed | Passed |
| The tablet goes to sleep in the middle of a sync | Not run | Not run | Passed | Passed | Passed |
| The tablet sleeps and wakes with the app open | Not run | Not run | Passed | Passed | Passed |
| The connection drops in the middle of sending | Not run | Not run | Passed | Passed | Passed |
| The connection drops during a download | Not run | Not run | Passed | Passed | Passed |
| With no network in reach, it says so in full and gives up | Not run | Not run | Passed | Passed | Passed |
| Flight mode is never touched, and the message about it shows in full | Not run | Not run | Passed | Passed | Passed |
| When flight mode ends, an open library syncs by itself | Not run | Not run | Passed | Passed | Passed |
| When flight mode ends, an open book syncs by itself | Not run | Not run | Passed | Passed | Passed |
| The tablet's own flight mode setting is recognized without the flight mode check | Not run | Not run | Passed, second run | Passed, second run | Passed |
| If it can't tell flight mode from Wi-Fi off, it asks first | Not run | Not run | Passed | Passed | Passed |
| Being offline for long doesn't sign the user out | Not run | Not run | Passed | Passed | Passed |
| The flight mode check finds the setting that tells them apart | Not run | Not run | Passed | Passed | Passed |
| The flight mode check finds a blocked radio | Not run | Not run | Passed | Passed | Passed |
| The flight mode check says when it can't tell | Not run | Not run | Passed | Passed | Passed |
| Steps done wrong in the flight mode check save nothing | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_9_wifi.py`](../tests/test_9_wifi.py)

## Starting, closing, and trouble

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| Ten starts in a row leave nothing behind | Not run | Not run | Passed | Passed | Passed |
| The X closes the app | Not run | Not run | Passed | Passed | Passed |
| Killed in the middle of things, it loses nothing that was saved | Not run | Not run | Passed | Passed | Passed |
| The tablet's own interface restarts under it | Not run | Not run | Passed | Passed | Passed |
| The tablet sleeps and wakes | Not run | Not run | Passed | Passed | Passed |
| A full disk | Not run | Not run | Passed | Passed | Passed |
| Damaged settings and library files | Not run | Not run | Passed | Passed | Passed |
| Started without AppLoad, it says so and quits | Not run | Not run | Passed | Passed | Passed |
| AppLoad is gone | Not run | Not run | Passed | Passed | Passed |
| AppLoad refuses the window | Not run | Not run | Passed | Passed | Passed |
| AppLoad gives it too little memory | Not run | Not run | Passed | Passed | Passed |
| AppLoad gives it a bad window number | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_4_lifecycle.py`](../tests/test_4_lifecycle.py)

## The download

| Test | Move, 0.1.6 | Paper Pro, 0.1.6 | Move, 0.1.5 | Paper Pro, 0.1.5 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- | --- | --- |
| The program runs on this processor and needs no libraries | Not run | Not run | Passed | Passed | Passed |
| The start script is sound | Not run | Not run | Passed | Passed | Passed |
| The start script knows every model | Not run | Not run | Passed | Passed | Passed |
| A second start keeps the settings | Not run | Not run | Passed | Passed | Passed |
| The manifest has what AppLoad reads | Not run | Not run | Passed | Passed | Passed |
| The app's messages match AppLoad's own source code | Not run | Not run | Passed | Passed | Passed |

Source: [`tests/test_6_package.py`](../tests/test_6_package.py)
