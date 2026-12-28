# Install, update, and remove

For a Mac or Linux terminal, or PowerShell on Windows.

> [!WARNING]
> Provided as is, without warranty of any kind. Installing it can cause data loss or make the tablet unusable. Use it at your own risk. The authors and contributors are not liable for any damage or loss. Back up the tablet first.

## Before installing

**Developer mode.** Required on the Paper Pro and the Move. It erases the tablet, reduces its security, and shows a warning at every start. Sync the tablet first, and read [reMarkable's documentation](https://developer.remarkable.com/documentation/developer-mode). The reMarkable 1 and 2 don't have or need it.

**AppLoad 0.6.0.** Requires OS 3.28 or 3.29. Install it with [reManager](https://github.com/rmitchellscott/reManager) or [Vellum](https://github.com/vellum-dev/vellum-cli), following their instructions. Open AppLoad once to confirm that it works.

**System updates.** An OS update can remove the modifications that AppLoad depends on, and a new version may not be supported. Turn automatic updates off.

**Connection.** Connect the tablet over USB. Its address is `10.11.99.1`, the user is `root`, and the password is under Settings, General, Help, Copyrights and licenses.

## Install

On a Mac or Linux computer, with the tablet connected over USB:

```sh
curl -fLO https://github.com/timj91/Readest-Lite-reMarkable/releases/latest/download/install.sh
sh install.sh
```

The script connects to the tablet and checks:

| Check | Needed |
| --- | --- |
| Tablet | Paper Pro, Paper Pro Move, reMarkable 1, or reMarkable 2 |
| OS | 3.28 or 3.29 |
| AppLoad | Installed, version 0.6.0, and running |
| Free space | 500 MB |
| Readest Lite | Not open |

Each line reads `OK`, `UNSURE`, or `STOP`. With a `STOP`, nothing is installed. Otherwise the script asks, downloads the file for the tablet from the release, compares its checksum, copies it to the tablet, verifies every file there, and only then puts it in place.

If the tablet accepts an SSH key, the script uses it. Otherwise it asks for the password, once. If `~/.ssh/config` has names for the USB address, the script finds the one that belongs to the connected tablet.

| Command | Use |
| --- | --- |
| `sh install.sh --check` | Only runs the checks |
| `sh install.sh --remove-menu` | Takes Readest out of the tablet's menu, and keeps the app |
| `sh install.sh --remove` | Removes the menu line and the app, and asks whether to delete the books |
| `sh install.sh NAME` | Uses a name from `~/.ssh/config` |
| `sh install.sh -i ~/.ssh/KEY` | Uses this SSH key |
| `sh install.sh root@ADDRESS` | Uses another address than the USB one |

Then open AppLoad on the tablet, tap **Reload**, and tap **Readest Lite**.

## Readest in the tablet's menu

After installing the app, the script offers to put a line named **Readest** in the tablet's own menu, under AppLoad. A tap on it opens the app.

| Needed | |
| --- | --- |
| Tablet | Paper Pro or Paper Pro Move |
| OS | 3.29 |
| AppLoad | 0.6.0, running, installed with its own menu line |

Where one of these is missing, the script says which, and leaves the menu as it is. The app works without the line.

- **It restarts the tablet's screens once.** Close any open notebook first. The restart takes about half a minute, and the tablet may ask for its passcode.
- **The restart is watched for 40 seconds.** If the screens stop, or report a fault, the line is taken out and the screens restart without it. This happens on the tablet itself, so it works with the cable unplugged too. The script then asks whether the menu looks right, and takes the line out if not.
- **It is for one OS version.** The line is marked with the version on the tablet. After an OS update it stays away. Run the script again to renew it.
- **It uses AppLoad's own way in.** XOVI and qt-resource-rebuilder, which come with AppLoad, add the line when the menu loads. No system file is changed.

If the screen stays blank or stuck:

1. Hold the power button until the tablet turns off, then turn it on again. It starts without XOVI, with its normal menu, unless XOVI was set to start by itself.
2. Run `sh install.sh --remove-menu`.
3. Start XOVI again in the usual way.

## Install by hand

For Windows, or without the script. The line in the tablet's menu needs the script.

**1. Check the tablet.** AppLoad should be listed, and 500 MB should be free.

```sh
ssh root@10.11.99.1 'df -h /home; ls /home/root/xovi/extensions.d/appload.so'
```

**2. Download** the file from [Releases](https://github.com/timj91/Readest-Lite-reMarkable/releases). Its name should still end in `.tar.gz`. If Safari unpacked it, turn off **Open "safe" files after downloading** in Safari's settings, and download it again.

| Tablet | File |
| --- | --- |
| Paper Pro, Paper Pro Move | `readest-lite-paper-pro.tar.gz` (works for both) |
| reMarkable 1, reMarkable 2 | `readest-lite-rm1-rm2.tar.gz` |

**3. Copy the app.** On the reMarkable 1 and 2, use the other file name.

```sh
ssh root@10.11.99.1 'mkdir -p /home/root/xovi/exthome/appload && tar -xz -C /home/root/xovi/exthome/appload' < readest-lite-paper-pro.tar.gz
```

In PowerShell, `<` doesn't work. Copy the file, then unpack it:

```powershell
scp -O readest-lite-paper-pro.tar.gz root@10.11.99.1:/home/root/
ssh root@10.11.99.1 'mkdir -p /home/root/xovi/exthome/appload && tar -xzf /home/root/readest-lite-paper-pro.tar.gz -C /home/root/xovi/exthome/appload && rm /home/root/readest-lite-paper-pro.tar.gz'
```

**4. Verify the files.** Every line should end in `OK`.

```sh
ssh root@10.11.99.1 'cd /home/root/xovi/exthome/appload/readest-lite && sha256sum -c SHA256SUMS'
```

**5. Open the app.** In AppLoad, tap **Reload**, then **Readest Lite**.

## Update

Close Readest Lite from AppLoad's bar, wait a minute, and install the new version the same way. Books, settings, and highlights are kept. Changes made to `run.sh` are not.

## Remove

```sh
sh install.sh --remove
```

The script takes out the menu line and the app, and asks separately whether to delete the books, settings, and highlights on the tablet. Synced data stays in the Readest account. If the line was in the menu, the tablet's screens restart once.

Without the script, this deletes the app and everything it stored on the tablet:

```sh
ssh root@10.11.99.1 'rm -r /home/root/xovi/exthome/appload/readest-lite /home/root/readest-lite'
```

Then tap **Reload** in AppLoad. If the menu line was installed, delete it too, and restart the tablet's screens:

```sh
ssh root@10.11.99.1 'rm /home/root/xovi/exthome/qt-resource-rebuilder/readest-menu.*; systemctl restart xochitl'
```

## Files on the tablet

| Folder | Contents |
| --- | --- |
| `/home/root/xovi/exthome/appload/readest-lite` | The app, about 110 MB |
| `/home/root/readest-lite` | Library, settings, and log |
| `/home/root/xovi/exthome/qt-resource-rebuilder` | With the menu line: `readest-menu.qmd` and `readest-menu.rcc`, 2 KB |

Nothing else is changed.

## Troubleshooting

**The app isn't in AppLoad's list.** Tap Reload again. Check that `external.manifest.json` is directly inside the `readest-lite` folder.

**Readest is gone from the tablet's menu.** The line is for one OS version. Run `sh install.sh` again. After a restart of the tablet, start XOVI first: AppLoad's line comes back with it.

**The app closes at once, or stays white.** Read the log:

```sh
ssh root@10.11.99.1 'tail -50 /home/root/readest-lite/readest-lite.log'
```

**"Connection reset by peer".** Some mod installers cause a Paper Pro or Move to lose its SSH host key. Restart the tablet, enter the passcode, and try again.

**The connection times out.** Turn off any VPN on the computer.

**"Remote host identification has changed".** Every reMarkable uses the same USB address, so a second tablet triggers this warning. Give each tablet a name in `~/.ssh/config`, and use that name in place of `root@10.11.99.1`:

```
Host move
  HostName 10.11.99.1
  User root
  HostKeyAlias move
```

**The app asks before it turns Wi-Fi on.** It couldn't tell flight mode from Wi-Fi switched off. The app knows the difference on OS 3.29. On another OS, this check finds it. It asks for each to be set, compares them, and saves the result. Keep the cable connected.

```sh
ssh -t root@10.11.99.1 sh /home/root/xovi/exthome/appload/readest-lite/wifi-check.sh
```

**Text is too small or too large.** Change it in Settings, Font. To scale the whole interface, change `SCALE` near the top of `run.sh`.

**The tablet's own interface stops.** Restart the tablet. Readest Lite runs only when opened, and never at startup. If it happens with the menu line installed, see [the menu line](#readest-in-the-tablets-menu).

For anything else, [open an issue](https://github.com/timj91/Readest-Lite-reMarkable/issues) with the tablet model, the OS version, and the log.
