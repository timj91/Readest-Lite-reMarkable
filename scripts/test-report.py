#!/usr/bin/env python3
"""Writes docs/test-results.md from the suite's results:
    scripts/test-report.py 'Move, 0.1.5=tests/results/move.json' 'Paper Pro, 0.1.5=tests/results/paper-pro.json' 'reMarkable 1 and 2, 0.1.3=tests/results/rm1-rm2.json' > docs/test-results.md
with the version that each one was run on.
Fails if a test has no description here, or a description has no test."""
import json, sys

GROUPS = [
 ('test_0_import', 'First start and importing', {
  'test_1_first_start_shows_an_empty_library_and_sets_colour': 'The first start shows an empty library. Color matches the screen, page numbers count every turn, and usage statistics are off',
  'test_2_a_book_imports_and_opens': 'A book imports and opens',
  'test_3_seeded_libraries': 'The sample libraries for the other tests are whole (1, 16, and 461 books)'}),
 ('test_1_screen', 'The screen', {
  'test_same_picture_as_the_x11_window': 'The picture in AppLoad is the same, pixel for pixel, as in a normal window',
  'test_every_pixel_is_opaque': 'No pixel is see-through',
  'test_an_open_page_at_rest_refreshes_nothing': 'An open page at rest refreshes nothing',
  'test_a_page_turn_costs_few_refreshes': 'A page turn takes few e-ink refreshes',
  'test_a_change_past_an_edge_of_the_screen': 'Something that changes out of sight, past any of the four edges of the screen, does no harm',
  'test_a_rotated_tablet_still_gets_a_picture': 'A tablet held sideways still gets a picture',
  'test_refresh_mode_is_asked_for_and_a_wrong_name_is_not': 'The refresh mode can be chosen, and a wrong name for it is ignored'}),
 ('test_2_input', 'Touch, pen, and buttons', {
  'test_tap_forward_and_back': 'Taps turn one page forward and back',
  'test_swipe_both_ways': 'Swipes turn one page each way',
  'test_page_buttons': 'Page and arrow keys turn pages',
  'test_quick_turns_all_count': 'Quick taps in a row all count',
  'test_finger_hold_and_drag_selects': 'Hold and drag with a finger selects text',
  'test_a_selection_reaches_the_end_of_every_line': 'In justified text, a selection reaches the end of every line',
  'test_pen_hold_and_drag_selects': 'Hold and drag with the pen selects text',
  'test_a_palm_under_the_pen_changes_nothing': 'A palm on the glass while using the pen changes nothing',
  'test_the_toolbar_at_the_top_edge_still_takes_taps': 'The toolbar at the top edge takes taps',
  'test_pulling_down_apploads_bar_leaves_the_page': "Pulling down AppLoad's bar leaves the page alone",
  'test_a_finger_that_leaves_the_window_does_not_tap_the_corner': "A finger that slides off the window doesn't tap a corner",
  'test_a_finger_that_never_lifts_does_not_lock_the_screen': "A finger that AppLoad never reports as lifted doesn't lock the screen",
  'test_a_resting_finger_sent_as_pressed_again_turns_one_page': 'A resting finger that AppLoad reports twice turns one page, not two',
  'test_a_flood_of_moves_leaves_it_answering': 'A flood of touch events leaves it answering',
  'test_unknown_messages_are_left_alone': 'Messages it doesn\'t know are ignored'}),
 ('test_9_size', 'The page, measured on the picture', {
  'test_the_page_fills_the_screen': 'The page fills the screen, and no text runs off it',
  'test_taps_and_swipes_turn_one_page': 'Taps and swipes turn one page',
  'test_the_finger_selects_what_it_touches': 'The finger selects the words it touches, near the top and near the bottom',
  'test_the_pen_selects_what_it_touches': 'The pen selects the words it touches, near the top and near the bottom',
  'test_two_columns': 'Two columns have a clear gap between them',
  'test_a_highlight_is_kept_and_synced': 'A highlight is kept and synced'}),
 ('test_3_reader', 'Reading and highlights', {
  'test_all_five_colours_show_and_survive_a_close_from_appload': 'All five highlight colors show at full strength, the text under them stays black, and they survive a close and a restart',
  'test_a_green_picked_elsewhere_shows_in_the_same_one': 'A darker green from another device shows in the light green, and the saved color stays',
  'test_the_list_shows_each_colour': "Each highlight in the list of annotations has a dot in its color",
  'test_the_list_has_the_size_of_the_book_and_close_lines': "The list of annotations has the book's font size, with no space between its lines",
  'test_without_colour_mode_highlights_are_black_and_white': 'With color off, highlights are black and white',
  'test_the_place_is_kept': 'The reading position is kept after a close and a restart',
  'test_two_columns_with_wider_margins': 'Two columns with wider margins',
  'test_contents_panel_jumps_to_a_chapter': 'The contents panel jumps to a chapter',
  'test_150_page_turns': "150 page turns in a row, and memory doesn't grow"}),
 ('test_9_pages', 'Page numbers', {
  'test_every_turn_changes_it': 'Every one of 20 turns changes the page number',
  'test_every_turn_changes_it_in_two_columns': 'The same, in two columns'}),
 ('test_9_settings', 'Settings', {
  'test_rows_stand_close_and_each_switch_takes_its_own_taps': 'Rows stand close on every page, nothing in them is cut off or sticks out, and each switch takes only its own taps',
  'test_a_box_has_as_much_space_above_and_below_as_at_its_sides': 'The boxes have as much space above and below their rows as at their sides',
  'test_the_scrollbar_stays_and_follows': 'The scrollbar stays on the screen and follows the page'}),
 ('test_5_library', 'Libraries and odd files', {
  'test_461_books_open_scroll_and_read': 'A library of 461 books opens, scrolls, and opens a book',
  'test_a_long_book': 'A very long book opens and closes',
  'test_a_name_with_accents_spaces_and_cjk': 'File names with accents, spaces, and Chinese characters work',
  'test_broken_books_are_turned_away': 'Broken files are turned away, and the library stays whole'}),
 ('test_9_closing', 'Closing a book', {
  'test_the_library_shows_at_once': 'The library shows at once, and is then replaced by the new one',
  'test_a_tap_before_the_library_is_ready': 'A tap on a book before the new library is ready opens that book',
  'test_a_tap_where_another_book_is_by_then': 'A tap where the new library has another book opens nothing',
  'test_a_scrolled_shelf': 'A library that was scrolled down stays where it was',
  'test_a_save_that_fails_still_asks': 'When the book can\'t be saved, the question about it shows'}),
 ('test_8_by_hand', 'Setting up by touch alone', {
  'test_import_from_the_import_folder': 'Importing a book with the + button',
  'test_sign_in_by_typing_and_get_the_library': 'Signing in on the on-screen keyboard, and getting the library',
  'test_a_wrong_password_says_so': 'A wrong password says so'}),
 ('test_7_sync', 'Sync, against a local copy of Readest\'s own sync code', {
  'test_the_place_goes_both_ways': 'The reading position goes both ways',
  'test_highlights_go_both_ways': 'Highlights go both ways',
  'test_a_deleted_highlight_goes_everywhere': 'A deleted highlight is deleted everywhere',
  'test_the_same_highlight_recoloured_on_both': 'The same highlight recolored on two devices settles on one color',
  'test_both_change_things_offline': 'Changes made offline on two devices both survive',
  'test_offline_and_back': 'Offline changes are sent once the tablet is back online',
  'test_a_failing_or_silent_server_never_stops_the_reading': 'A server that fails or never answers never stops the reading',
  'test_a_book_from_the_mac_downloads_and_opens': 'A book added on another device downloads and opens',
  'test_signing_in_an_empty_tablet_leaves_a_461_book_library_whole': 'Signing in on an empty tablet leaves a 461-book library whole',
  'test_closing_during_the_first_listing_loses_no_books': 'Closing the app while the library is still loading loses no books'}),
 ('test_9_install', 'The install script', {
  'test_it_stops_when_the_tablet_is_not_ready': 'It recognizes the tablet, the OS, AppLoad and its version, and an open app, and stops without a change when something is wrong',
  'test_it_uses_an_ssh_key': 'It uses an SSH key, finds the connected tablet by its name in the SSH settings, and asks for a password only when no key works',
  'test_it_installs_and_updates': 'It installs and updates, refuses a damaged download, and leaves the library and other apps alone'}),
 ('test_9_sideload', 'Copying a whole library from a Mac', {
  'test_461_books_and_highlights_arrive_and_signing_in_downloads_nothing': '462 books and a highlight arrive whole, nothing changes on the Mac, and signing in downloads nothing and leaves the account as it was',
  'test_it_stops_before_it_can_do_harm': "It stops, and leaves the tablet as it was, when the tablet can't be reached, the connection breaks, a file arrives damaged, the app isn't installed or is open, or there is no library"}),
 ('test_9_wifi', 'Wi-Fi', {
  'test_opening_a_book_turns_it_on_syncs_and_turns_it_off': 'Opening a book turns Wi-Fi on, syncs, and turns it off',
  'test_page_turns_never_turn_it_on_and_the_place_goes_with_closing': 'Page turns never turn it on, and closing the book sends the place',
  'test_reading_on_after_a_sync_does_not_keep_it_on': "Reading on after a sync doesn't keep it on",
  'test_going_back_to_the_library_sends_the_place': 'Going back to the library sends the place',
  'test_a_highlight_turns_it_on': 'A highlight turns it on, and it goes off again',
  'test_the_library_is_pulled_and_a_book_downloaded': 'Opening the library updates it, and a book downloads',
  'test_signing_in_turns_it_on': 'Signing in turns it on',
  'test_starting_again_while_the_last_page_is_still_going_out': 'Starting again while the last page is still being sent',
  'test_switched_off_again_by_its_owner_meanwhile': 'Wi-Fi switched off by hand during a sync stays off',
  'test_killed_while_it_is_on_leaves_it_off': 'If the app is killed during a sync, Wi-Fi still goes off',
  'test_page_turns_send_the_place_when_connected': 'With Wi-Fi already on, page turns send the place',
  'test_a_closed_book_goes_with_another_books_sync': "A closed book's changes go out with another book's sync",
  'test_a_sleeping_connection_is_woken_and_left_on': 'A sleeping connection is woken, and left on',
  'test_a_network_that_takes_14_seconds': 'A network that takes 14 seconds to join',
  'test_the_tablet_sleeps_in_the_middle_of_a_sync': 'The tablet goes to sleep in the middle of a sync',
  'test_the_tablet_sleeps_while_the_app_is_open': 'The tablet sleeps and wakes with the app open',
  'test_a_connection_lost_in_the_middle_of_sending': 'The connection drops in the middle of sending',
  'test_lost_while_downloading_a_book': 'The connection drops during a download',
  'test_no_network_says_so_and_gives_up': 'With no network in reach, it says so in full and gives up',
  'test_flight_mode_is_never_touched': 'Flight mode is never touched, and the message about it shows in full',
  'test_the_end_of_flight_mode_syncs_an_open_library': 'When flight mode ends, an open library syncs by itself',
  'test_the_end_of_flight_mode_syncs_an_open_book': 'When flight mode ends, an open book syncs by itself',
  'test_the_tablets_own_flight_mode_is_known_without_the_check': "The tablet's own flight mode setting is recognized without the flight mode check",
  'test_off_that_may_be_flight_mode_waits_for_a_yes': "If it can't tell flight mode from Wi-Fi off, it asks first",
  'test_an_expired_session_offline_stays_signed_in': 'Being offline for long doesn\'t sign the user out',
  'test_finds_a_setting': 'The flight mode check finds the setting that tells them apart',
  'test_finds_a_blocked_radio': 'The flight mode check finds a blocked radio',
  'test_says_when_it_cannot_tell': "The flight mode check says when it can't tell",
  'test_steps_done_wrong_save_nothing': 'Steps done wrong in the flight mode check save nothing'}),
 ('test_4_lifecycle', 'Starting, closing, and trouble', {
  'test_ten_starts_leave_nothing_behind': 'Ten starts in a row leave nothing behind',
  'test_the_x_button': 'The X closes the app',
  'test_killed_in_the_middle_of_things': 'Killed in the middle of things, it loses nothing that was saved',
  'test_the_tablets_interface_goes_away': "The tablet's own interface restarts under it",
  'test_the_tablet_sleeps_and_wakes': 'The tablet sleeps and wakes',
  'test_a_full_disk': 'A full disk',
  'test_damaged_settings_and_library_files': 'Damaged settings and library files',
  'test_not_started_by_appload': 'Started without AppLoad, it says so and quits',
  'test_appload_is_gone': 'AppLoad is gone',
  'test_appload_refuses': 'AppLoad refuses the window',
  'test_appload_gives_too_little_memory': 'AppLoad gives it too little memory',
  'test_a_window_number_that_is_not_one': 'AppLoad gives it a bad window number'}),
 ('test_6_package', 'The download', {
  'test_the_program_is_static': 'The program runs on this processor and needs no libraries',
  'test_the_start_script': 'The start script is sound',
  'test_the_start_script_knows_every_model': 'The start script knows every model',
  'test_a_second_start_keeps_the_settings': 'A second start keeps the settings',
  'test_the_manifest_is_what_appload_reads': 'The manifest has what AppLoad reads',
  'test_messages_match_apploads_header': "The app's messages match AppLoad's own source code"}),
]
runs = [a.split('=', 1) for a in sys.argv[1:]]; got = {}; count = {}
for model, d in runs:
    j = json.load(open(d)); count[model] = j['counts']
    for name, how, secs, why, note in j['tests']:
        f, _, t = name.split('.'); got.setdefault((f, t), {})[model] = (how, note)
known = {(f, t) for f, _, ts in GROUPS for t in ts}
if known != set(got): sys.exit(f'no description: {sorted(set(got) - known)}\nno test: {sorted(known - set(got))}')
word = {'pass': 'Passed', 'FAIL': '**Failed**', 'skip': 'Skipped'}
total = len(known); tally = {m: {h: sum(got[k].get(m, ('none',))[0] == h for k in known) for h in word} for m, _ in runs}
print('# Test results\n')
print('Every test, with its result in the last full run for each screen, in an emulator. The version it was run on is beside the screen. See [Testing](testing.md) for the method and its limits.\n')
print('| Screen | Passed | Failed | Skipped |\n| --- | --- | --- | --- |')
for m, _ in runs: t = tally[m]; print(f"| {m} | {t['pass']} of {total} | {t['FAIL']} | {t['skip']} |")
print('\n"Second run" means that the test failed in the full run, and this is its result when it was run again. [What happened](testing.md#automated-suite).') if any('second run' in v[1] for g in got.values() for v in g.values()) else None
print('\nThis page is written by [`scripts/test-report.py`](../scripts/test-report.py) from the suite\'s own output in [`tests/results`](../tests/results).')
for f, title, ts in GROUPS:
    print(f'\n## {title}\n\n| Test | ' + ' | '.join(m for m, _ in runs) + ' |\n| --- |' + ' --- |' * len(runs))
    for t, text in ts.items(): print(f'| {text} | ' + ' | '.join(word.get(got[f, t].get(m, ('',))[0], 'Not run') + (', second run' if 'second run' in got[f, t].get(m, ('', ''))[1] else '') for m, _ in runs) + ' |')
    print(f'\nSource: [`tests/{f}.py`](../tests/{f}.py)')
