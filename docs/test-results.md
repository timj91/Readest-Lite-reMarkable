# Test results

Every test, with its result in the last full run for each screen, in an emulator. The version it was run on is beside the screen. See [Testing](testing.md) for the method and its limits.

| Screen | Passed | Failed | Skipped |
| --- | --- | --- | --- |
| Move, 0.1.9 | 194 of 194 | 0 | 0 |
| Paper Pro, 0.1.9 | 194 of 194 | 0 | 0 |
| reMarkable 1 and 2, 0.1.3 | 107 of 194 | 0 | 0 |

"Second run" means that the test failed in the full run, and this is its result when it was run again. [What happened](testing.md#automated-suite).

This page is written by [`scripts/test-report.py`](../scripts/test-report.py) from the suite's own output in [`tests/results`](../tests/results).

## First start and importing

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| The first start shows an empty library. Color matches the screen, page numbers count every turn, and usage statistics are off | Passed | Passed | Passed |
| A book imports and opens | Passed | Passed | Passed |
| The sample libraries for the other tests are whole (1, 16, and 461 books) | Passed | Passed | Passed |

Source: [`tests/test_0_import.py`](../tests/test_0_import.py)

## The screen

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| The picture in AppLoad is the same, pixel for pixel, as in a normal window | Passed | Passed | Passed |
| No pixel is see-through | Passed | Passed | Passed |
| An open page at rest refreshes nothing | Passed | Passed | Passed |
| A page turn takes few e-ink refreshes | Passed | Passed | Passed |
| Something that changes out of sight, past any of the four edges of the screen, does no harm | Passed | Passed | Not run |
| A tablet held sideways still gets a picture | Passed | Passed | Passed |
| The refresh mode can be chosen, and a wrong name for it is ignored | Passed | Passed | Passed |

Source: [`tests/test_1_screen.py`](../tests/test_1_screen.py)

## Touch, pen, and buttons

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| Taps turn one page forward and back | Passed | Passed | Passed |
| Swipes turn one page each way | Passed | Passed | Passed |
| Page and arrow keys turn pages | Passed | Passed | Passed |
| Quick taps in a row all count | Passed | Passed | Passed |
| Hold and drag with a finger selects text | Passed | Passed | Passed |
| In justified text, a selection reaches the end of every line | Passed | Passed | Not run |
| Hold and drag with the pen selects text | Passed | Passed | Passed |
| A palm on the glass while using the pen changes nothing | Passed | Passed | Passed |
| The toolbar at the top edge takes taps | Passed | Passed | Passed |
| Pulling down AppLoad's bar leaves the page on the screen as it is | Passed | Passed | Passed |
| A touch with five fingers, which has AppLoad refresh the screen, doesn't turn the page | Passed | Passed | Not run |
| A finger that slides off the window doesn't tap a corner | Passed | Passed | Passed |
| A finger that AppLoad never reports as lifted doesn't lock the screen | Passed | Passed | Passed |
| A resting finger that AppLoad reports twice turns one page, not two | Passed | Passed | Passed |
| A flood of touch events leaves it answering | Passed | Passed | Passed |
| Messages it doesn't know are ignored | Passed | Passed | Passed |

Source: [`tests/test_2_input.py`](../tests/test_2_input.py)

## The page, measured on the picture

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| The page fills the screen, and no text runs off it | Passed | Passed | Passed |
| Taps and swipes turn one page | Passed | Passed | Passed |
| The finger selects the words it touches, near the top and near the bottom | Passed | Passed | Passed |
| The pen selects the words it touches, near the top and near the bottom | Passed | Passed | Passed |
| Two columns have a clear gap between them | Passed | Passed | Passed |
| A highlight is kept and synced | Passed | Passed | Passed |

Source: [`tests/test_9_size.py`](../tests/test_9_size.py)

## Reading and highlights

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| In two columns, 30 page turns in a book with one style for upright pages and another for wide ones all show | Passed | Passed | Not run |
| A page whose layout goes back and forth between two sizes is drawn, and the menu still opens | Passed | Passed | Not run |
| All five highlight colors show at full strength, the text under them stays black, and they survive a close and a restart | Passed | Passed | Passed |
| A darker green from another device shows in the light green, and the saved color stays | Passed | Passed | Not run |
| Each highlight in the list of annotations has a dot in its color | Passed | Passed | Not run |
| The list of annotations is two pixels below the book's font size, with four lines of each and no space between them | Passed | Passed | Not run |
| With color off, highlights are black and white | Passed | Passed | Passed |
| The reading position is kept after a close and a restart | Passed | Passed | Passed |
| Two columns with wider margins | Passed | Passed | Passed |
| With Override Book Layout on, an indent that most of a book has goes, and the text is centered | Passed | Passed | Not run |
| Quotations and lists in a book keep their indent | Passed | Passed | Not run |
| A highlight dragged past the end of the page goes on on the next one | Passed | Passed | Not run |
| The same, back to the page before | Passed | Passed | Not run |
| Let go in the corner after the page has turned, it ends with that page, in two columns too | Passed | Passed | Not run |
| The same for a new selection | Passed | Passed | Not run |
| At a chapter's end it stops there | Passed | Passed | Not run |
| A chapter that loads while the sidebar closes gets columns of the right width | Passed | Passed | Not run |
| With two columns, selecting text where a new chapter starts beside the last one keeps the page | Passed | Passed | Not run |
| A stroke of the pen selects at once, quick or slow, in every direction | Passed | Passed | Not run |
| A stroke of the pen never turns the page, a tap does, with a small wobble too | Passed | Passed | Not run |
| Touches at the top and bottom edges leave the toolbar closed, a tap on the reading progress hides and shows it, and a tap in the middle opens the toolbar | Passed | Passed | Not run |
| So does a tap in the middle of a picture that fills the page | Passed | Passed | Not run |
| The hand that holds the pen may touch the page after a selection: the menu stays open | Passed | Passed | Not run |
| A stroke of the pen on blank page doesn't mark the page or show the toolbar | Passed | Passed | Not run |
| The pen shows the toolbar, opens a highlight, changes its color and drags its handles | Passed | Passed | Not run |
| The pen opens a link | Passed | Passed | Not run |
| A selection made with the pen goes on on the next page | Passed | Passed | Not run |
| The rows of the contents list stand close, turn by whole pages and open at the current chapter | Passed | Passed | Not run |
| The contents panel jumps to a chapter | Passed | Passed | Passed |
| 150 page turns in a row, and memory doesn't grow | Passed | Passed | Passed |

Source: [`tests/test_3_reader.py`](../tests/test_3_reader.py)

## Page numbers

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| Every one of 20 turns changes the page number | Passed | Passed | Passed |
| The same, in two columns | Passed | Passed | Passed |

Source: [`tests/test_9_pages.py`](../tests/test_9_pages.py)

## Settings

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| The About window says which build it is | Passed | Passed | Not run |
| Rows stand close on every page, nothing in them is cut off or sticks out, and each switch takes only its own taps | Passed | Passed | Not run |
| A book is drawn in each font that comes with the app, with its bold and italic | Passed | Passed | Not run |
| A font list opens at its button, inside its box, and covers no setting by half | Passed | Passed | Not run |
| A chosen font that isn't on the tablet gives way to one of its kind | Passed | Passed | Not run |
| A second tap with the finger closes a drop-down list, and a tap beside it does too | Passed | Passed | Not run |
| The same with the pen | Passed | Passed | Not run |
| A highlight color is picked in the color picker, which then closes | Passed | Passed | Not run |
| The error page fits the screen, and Try Again leads back to the book | Passed | Passed | Not run |
| Its other button leads to the library | Passed | Passed | Not run |
| After a fault in a book, the app starts again at that book | Passed | Passed | Not run |
| Every drop-down in Settings opens on a tap and takes a choice | Passed | Passed | Not run |
| An open book and its settings offer nothing that needs sound | Passed | Passed | Not run |
| An open book and its quick actions offer no drawing | Passed | Passed | Not run |
| Nor do the settings | Passed | Passed | Not run |
| The library offers nothing that needs sound | Passed | Passed | Not run |
| The boxes have as much space above and below their rows as at their sides | Passed | Passed | Not run |
| The scrollbar stays on the screen and follows the page | Passed | Passed | Passed |

Source: [`tests/test_9_settings.py`](../tests/test_9_settings.py)

## Libraries and odd files

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| With E-ink Mode off, a flick through a large library goes one way, however slow the app is | Passed | Passed | Not run |
| The library comes in pages of whole rows, by swipe and by button, and says which page it is | Passed | Passed | Not run |
| The pen turns the pages of the library too, and opens a book | Passed | Passed | Not run |
| A book closes to the page of the library it was opened from | Passed | Passed, second run | Not run |
| A group has pages of its own, counted by its own books | Passed | Passed | Not run |
| The library as a list, and with one or two columns, comes in whole pages too | Passed | Passed | Not run |
| Covers stand close together, with narrow margins at the sides | Passed | Passed | Not run |
| Compact shows covers without titles, with the progress in a bar attached below each: 16 on a page on the Move, 42 on the Paper Pro | Passed | Passed | Not run |
| Compact is one of the display modes, and only one is chosen at a time | Passed | Passed, second run | Not run |
| Compact with a chosen number of columns | Passed | Passed | Not run |
| In Compact, the name of a group stands below its box | Passed | Passed | Not run |
| A library of 461 books opens, scrolls, and opens a book | Passed | Passed | Passed |
| A very long book opens and closes | Passed | Passed | Passed |
| File names with accents, spaces, and Chinese characters work | Passed | Passed | Passed |
| Broken files are turned away, and the library stays whole | Passed | Passed | Passed |

Source: [`tests/test_5_library.py`](../tests/test_5_library.py)

## Opening and closing a book

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| The app gives its window back before it ends | Passed | Passed | Not run |
| The app ends within a few seconds even if a finger stays on the screen | Passed | Passed | Not run |
| A book opens in two refreshes: a frame around its cover, then its page | Passed | Passed | Not run |
| So it does when it opens with its sidebar | Passed | Passed | Not run |
| The page shows after 10 seconds even if the book never says it is ready | Passed | Passed | Not run |
| A book that can't be opened shows its error at once | Passed | Passed | Not run |
| The library shows at once, and is then replaced by the new one | Passed | Passed | Not run |
| A tap on a book before the new library is ready opens that book | Passed | Passed | Not run |
| A tap where the new library has another book opens nothing | Passed | Passed | Not run |
| A library that was scrolled down stays where it was | Passed | Passed | Not run |
| When the book can't be saved, the question about it shows | Passed | Passed | Not run |

Source: [`tests/test_9_closing.py`](../tests/test_9_closing.py)

## Setting up by touch alone

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| Importing a book with the + button | Passed | Passed | Passed |
| Signing in on the on-screen keyboard, and getting the library | Passed | Passed | Passed |
| A wrong password says so | Passed | Passed | Passed |

Source: [`tests/test_8_by_hand.py`](../tests/test_8_by_hand.py)

## Sync, against a local copy of Readest's own sync code

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| The reading position goes both ways | Passed | Passed | Passed |
| Highlights go both ways | Passed | Passed | Passed |
| A drawing made on another device is kept and synced, unchanged | Passed | Passed | Not run |
| A deleted highlight is deleted everywhere | Passed | Passed | Passed |
| The same highlight recolored on two devices settles on one color | Passed | Passed | Passed |
| Changes made offline on two devices both survive | Passed | Passed | Passed |
| Offline changes are sent once the tablet is back online | Passed | Passed | Passed |
| A server that fails or never answers never stops the reading | Passed | Passed | Passed |
| A book added on another device downloads and opens | Passed | Passed | Passed |
| Signing in on an empty tablet leaves a 461-book library whole | Passed | Passed | Passed |
| Closing the app while the library is still loading loses no books | Passed | Passed | Passed |

Source: [`tests/test_7_sync.py`](../tests/test_7_sync.py)

## The install script

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| It recognizes the tablet, the OS, AppLoad and its version, and an open app, and stops without a change when something is wrong | Passed | Passed | Passed |
| It uses an SSH key, finds the connected tablet by its name in the SSH settings, and asks for a password only when no key works | Passed | Passed | Passed |
| It installs and updates, refuses a damaged download, and leaves the library and other apps alone | Passed | Passed | Passed |
| Paper Pro and Move: the line in the tablet's menu goes in on a yes, is left alone by an update, is renewed for another OS version, and comes out | Passed | Passed | Not run |
| Paper Pro and Move: the line is taken out again when the tablet's screens don't start, stop, turn it down, or report a fault, when the user says no, and when the cable comes out | Passed | Passed | Not run |
| Paper Pro and Move: on another OS or AppLoad the menu stays as it is, and the app is installed | Passed | Passed | Not run |
| Paper Pro and Move: everything can be removed, and the books only on a second yes | Passed | Passed | Not run |

Source: [`tests/test_9_install.py`](../tests/test_9_install.py)

## The sidebar of a book

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| Paper Pro: the sidebar shows the current chapter and page numbers after page turns and a change of text size, and never lies over the page | Passed | Passed | Not run |
| Paper Pro: a new highlight is in its list | Passed | Passed | Not run |
| Paper Pro: while it is out of sight, taps at the left edge turn the page | Passed | Passed | Not run |
| Paper Pro: a sidebar that is not pinned lies over the page and goes with a tap beside it. Its pin moves the page over | Passed | Passed | Not run |
| Paper Pro: with a pinned sidebar that opens or closes, the page moves at once and is laid out for its new width after that, also with three taps in a row | Passed | Passed | Not run |
| A book with 381 annotations opens, turns pages, and gives the annotations their page numbers. Paper Pro: sidebar and page change together | Passed | Passed | Not run |
| Highlights made while the app looks up missing page numbers, just after a book opens, are kept | Passed | Passed | Not run |

Source: [`tests/test_9_sidebar.py`](../tests/test_9_sidebar.py)

## Copying a whole library from a Mac

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| 462 books and a highlight arrive whole, nothing changes on the Mac, and signing in downloads nothing and leaves the account as it was | Passed | Passed | Passed |
| It stops, and leaves the tablet as it was, when the tablet can't be reached, the connection breaks, a file arrives damaged, the app isn't installed or is open, or there is no library | Passed | Passed | Passed |

Source: [`tests/test_9_sideload.py`](../tests/test_9_sideload.py)

## Wi-Fi

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| A book opened, read, and closed while the first sync goes on keeps its place | Passed | Passed | Not run |
| The same before there is a connection | Passed | Passed | Not run |
| With 462 books, nothing holds up a tap for long after the start | Passed | Passed | Not run |
| Page turns in a book that was opened during the first sync leave Wi-Fi alone | Passed | Passed | Not run |
| A tap on the sync line in the menu of a book turns Wi-Fi on, syncs, says so meanwhile and after, and turns Wi-Fi off | Passed | Passed | Not run |
| So does a tap with Wi-Fi on, which stays on | Passed | Passed | Not run |
| With no network in reach, the line says that the sync failed | Passed | Passed | Not run |
| Opening a book turns Wi-Fi on, syncs, and turns it off | Passed | Passed | Passed |
| Page turns never turn it on, and closing the book sends the place | Passed | Passed | Passed |
| Reading on after a sync doesn't keep it on | Passed | Passed | Passed |
| Going back to the library sends the place | Passed | Passed | Passed |
| A highlight turns it on, and it goes off again | Passed | Passed | Passed |
| Opening the library updates it, and a book downloads | Passed | Passed | Passed |
| Signing in turns it on | Passed | Passed | Passed |
| Starting again while the last page is still being sent | Passed | Passed | Passed |
| Wi-Fi switched off by hand during a sync stays off | Passed | Passed | Passed |
| If the app is killed during a sync, Wi-Fi still goes off | Passed | Passed | Passed |
| With Wi-Fi already on, page turns send the place | Passed | Passed | Passed |
| A closed book's changes go out with another book's sync | Passed | Passed | Passed |
| A sleeping connection is woken, and left on | Passed | Passed | Passed |
| A network that takes 14 seconds to join | Passed | Passed | Passed |
| The tablet goes to sleep in the middle of a sync | Passed | Passed | Passed |
| The tablet sleeps and wakes with the app open | Passed | Passed | Passed |
| The connection drops in the middle of sending | Passed | Passed | Passed |
| The connection drops during a download | Passed | Passed | Passed |
| With no network in reach, it says so in full and gives up | Passed | Passed | Passed |
| Flight mode is never touched, and the message about it shows in full | Passed | Passed | Passed |
| When flight mode ends, an open library syncs by itself | Passed | Passed | Passed |
| When flight mode ends, an open book syncs by itself | Passed | Passed | Passed |
| The tablet's own flight mode setting is recognized without the flight mode check | Passed | Passed | Passed |
| If it can't tell flight mode from Wi-Fi off, it asks first | Passed | Passed | Passed |
| Being offline for long doesn't sign the user out | Passed | Passed | Passed |
| The flight mode check finds the setting that tells them apart | Passed | Passed | Passed |
| The flight mode check finds a blocked radio | Passed | Passed | Passed |
| The flight mode check says when it can't tell | Passed | Passed | Passed |
| Steps done wrong in the flight mode check save nothing | Passed | Passed | Passed |

Source: [`tests/test_9_wifi.py`](../tests/test_9_wifi.py)

## Starting, closing, and trouble

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| Ten starts in a row leave nothing behind | Passed | Passed | Passed |
| The X closes the app | Passed | Passed | Passed |
| Closing the app wipes the screen first: white, then a full refresh | Passed | Passed | Not run |
| So does a crash | Passed | Passed | Not run |
| Killed in the middle of things, it loses nothing that was saved | Passed | Passed | Passed |
| The tablet's own interface restarts under it | Passed | Passed | Passed |
| The tablet sleeps and wakes | Passed | Passed | Passed |
| A full disk | Passed | Passed | Passed |
| Damaged settings and library files | Passed | Passed | Passed |
| Started without AppLoad, it says so and quits | Passed | Passed | Passed |
| AppLoad is gone | Passed | Passed | Passed |
| AppLoad refuses the window | Passed | Passed | Passed |
| AppLoad gives it too little memory | Passed | Passed | Passed |
| AppLoad gives it a bad window number | Passed | Passed | Passed |

Source: [`tests/test_4_lifecycle.py`](../tests/test_4_lifecycle.py)

## The download

| Test | Move, 0.1.9 | Paper Pro, 0.1.9 | reMarkable 1 and 2, 0.1.3 |
| --- | --- | --- | --- |
| The program runs on this processor and needs no libraries | Passed | Passed | Passed |
| The start script is sound | Passed | Passed | Passed |
| The start script knows every model | Passed | Passed | Passed |
| A second start keeps the settings | Passed | Passed | Passed |
| The manifest has what AppLoad reads | Passed | Passed | Passed |
| The app's messages match AppLoad's own source code | Passed | Passed | Passed |

Source: [`tests/test_6_package.py`](../tests/test_6_package.py)
