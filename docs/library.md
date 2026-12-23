# Copy a library from a Mac

`scripts/library-to-tablet.py` copies a Readest library from a Mac to the tablet over USB: books, covers, highlights, notes, and reading positions. After signing in on the tablet, only changes are synced, so the books aren't downloaded again.

> [!IMPORTANT]
> Works only with standard Readest installations on macOS: the App Store version, or the download from Readest, with its library in the usual folder. It doesn't work on Windows, Linux, or other devices.

Requires Python 3 on the Mac, and Readest Lite installed on the tablet. Download the script:

```sh
curl -fLO https://raw.githubusercontent.com/timj91/Readest-Lite-reMarkable/main/scripts/library-to-tablet.py
```

1. Let Readest on the Mac finish syncing, and quit it.
2. Close Readest Lite on the tablet from AppLoad's bar.
3. List what would be copied. This changes nothing:

   ```sh
   python3 library-to-tablet.py --check
   ```

4. Copy the library. The script asks before it starts, and verifies every file afterwards:

   ```sh
   python3 library-to-tablet.py root@10.11.99.1
   ```

5. Open Readest Lite, and sign in with the same account.

## Details

- The script only reads on the Mac. macOS may ask whether Terminal can access another app's data. This is Readest's library folder.
- Nothing is deleted on the tablet. An existing library is moved to `readest-lite.before-` and the date.
- Settings aren't copied, because margins and font sizes for a Mac don't suit the tablet.
- PDFs are listed but not copied. Readest Lite can't open them.
- Books that were never downloaded on the Mac appear on the shelf, and download when tapped.
- If Readest's library is in another folder, add `--from` and the folder.
