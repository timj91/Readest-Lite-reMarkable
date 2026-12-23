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

**1. Download** the file from [Releases](https://github.com/timj91/Readest-Lite-reMarkable/releases).

| Tablet | File |
| --- | --- |
| Paper Pro, Move | `readest-lite-move.tar.gz` |
| reMarkable 1, reMarkable 2 | `readest-lite-rm1-rm2.tar.gz` |

**2. Check the space.** 500 MB should be free, and AppLoad's folder should be listed.

```sh
ssh root@10.11.99.1 'df -h /home; ls /home/root/xovi/exthome/appload'
```

**3. Copy the app.** On the reMarkable 1 and 2, use the other file name.

```sh
ssh root@10.11.99.1 'tar -xz -C /home/root/xovi/exthome/appload' < readest-lite-move.tar.gz
```

In PowerShell, `<` doesn't work. Copy the file, then unpack it:

```powershell
scp -O readest-lite-move.tar.gz root@10.11.99.1:/home/root/
ssh root@10.11.99.1 'tar -xzf /home/root/readest-lite-move.tar.gz -C /home/root/xovi/exthome/appload && rm /home/root/readest-lite-move.tar.gz'
```

**4. Verify the files.** Every line should end in `OK`.

```sh
ssh root@10.11.99.1 'cd /home/root/xovi/exthome/appload/readest-lite && sha256sum -c SHA256SUMS'
```

**5. Run the Wi-Fi check.** Wi-Fi switched off and flight mode look alike to an app. The check asks for each to be set, compares them, and saves the difference. Keep the cable connected.

```sh
ssh -t root@10.11.99.1 sh /home/root/xovi/exthome/appload/readest-lite/wifi-check.sh
```

Without this step, the app doesn't turn Wi-Fi on by itself. It asks when Sync is tapped.

**6. Open the app.** In AppLoad, tap **Reload**, then **Readest Lite**.

## Update

Close Readest Lite from AppLoad's bar, then repeat steps 3 and 4 with the new file. Books, settings, and highlights are kept.

## Remove

This deletes the app and everything it stored on the tablet. Synced data stays in the Readest account.

```sh
ssh root@10.11.99.1 'rm -r /home/root/xovi/exthome/appload/readest-lite /home/root/readest-lite'
```

Then tap **Reload** in AppLoad.

## Files on the tablet

| Folder | Contents |
| --- | --- |
| `/home/root/xovi/exthome/appload/readest-lite` | The app, about 110 MB |
| `/home/root/readest-lite` | Library, settings, and log |

Nothing else is changed.

## Troubleshooting

**The app isn't in AppLoad's list.** Tap Reload again. Check that `external.manifest.json` is directly inside the `readest-lite` folder.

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

**Text is too small or too large.** Change it in Settings, Font. To scale the whole interface, change `SCALE` near the top of `run.sh`.

**The tablet's own interface stops.** Restart the tablet. Readest Lite runs only when opened, and never at startup.

For anything else, [open an issue](https://github.com/timj91/Readest-Lite-reMarkable/issues) with the tablet model, the OS version, and the log.
