# Simple Sound Manager

A local desktop app for Windows 10/11 and Linux. No subscription, account, browser server, ads, or telemetry. The manager's source is MIT licensed.

## Controls

**Waveform capture is off by default on every input and output.** Enable an individual **Waveform** checkbox to calculate/display its three-second trace; disable it to discard history and stop its processing/rendering overhead. Audio routing, EQ and microphone Listen/Meter remain independent. An upgrade resets previously auto-enabled Waveform preferences once; subsequent manual opt-ins persist. Microphone waveforms additionally require enabling Meter or Listen. See [HELP.md](HELP.md).

## Development toward 0.11 — everyday controls

The development source adds a compact tray quick mixer for native master, output and active-app levels, output/microphone group mute, scene recall and linked ±5 percentage-point adjustment of visible selected or pinned outputs. Linked moves preserve scalar offsets and stop together at a boundary. No new audio streams are opened by the popup. See [Help](HELP.md) for limits and operation. This is not part of the published 0.10.2 installer; hardware/taskbar qualification remains pending.

The next development increment adds a local **Playback protection** dialog, a 0–100% routed playback ceiling and configurable 0–2000 ms soft-start/software gain rise (default 200 ms). It applies after EQ without rewriting OS volume or native output trims. Decreases and mute are immediate at the worker; hardware volume changes and direct routes remain outside this protection. These settings survive restart and are not replaced by scenes/backups. Live hardware behavior and acoustic level remain unverified.

## Version 0.10.2 — Windows master volume correction

The normal Windows master volume and mute now control manager-routed playback without replacing independent output trims, EQ or delays. Routing startup no longer forces the Windows virtual cable to full volume or unmutes it. See [release notes](RELEASE_NOTES.md) and [Help](HELP.md) for the optional native-volume compatibility mode. Automated source checks passed on the hosted Windows runner; live VB-CABLE hardware behavior remains unverified.

## Version 0.10.1 — Opt-in waveform capture and Windows installer

An Avast scan quarantined the `SimpleSoundManagerLauncher.exe` bundled with PyInstaller `--onefile` as `Win64:MalwareX-gen [Trj]`. This was the packaged **launcher**, not evidence that the Python updater ran or that the file was confirmed malicious. Because one-file Python packaging can trigger heuristic detections, the Windows launcher now builds as a conventional C#/.NET Framework executable and Windows releases gain a normal Inno Setup installer/uninstaller. The existing checksum-verified update mechanism remains, with new releases preferring Setup.exe and older ZIP releases remaining compatible. **The 0.10.1 Windows build, 132-check automated test suite (35 hardware-dependent checks skipped on the hosted runner), package assembly and SHA-256 verification passed in GitHub Actions. Manual installation, in-place updater handoff on Windows hardware, long-duration audio performance and Avast re-scanning remain outstanding.** See [historical 0.10.1 update notes](https://github.com/mrcalzon02/HB-TTRPG-tools/blob/9892bdb78516c32fe839e2a2e026ce8c44c42de7/tools/sound-manager/RELEASE_NOTES.md).

Open **Manage → Help** or tray **Help** for the offline searchable [HELP.md](HELP.md) reference and code map. [CONTRIBUTING.md](CONTRIBUTING.md) requires help updates with every behavior change, including correcting/removing obsolete information. Further navigation, contextual help and the complete function-level reference remain tracked as H01–H10.

The compact interface keeps Start/Stop, mute, EQ bypass, Auto sync, test clicks, search, layout and App mixer visible. Device timing and nudges share one row. **Manage** groups Scenes, Health/devices, backups, Help, Hotkeys and Updates, with submenus for startup/reconnect and recovery/resets. Each device's **...** menu holds Pin/Rename/default/Hide. Smaller buttons and spacing make more devices visible; existing audio settings are retained.

Version 0.10 adds **Health / devices**, **App mixer**, and opt-in **Hotkeys**, plus **Solo** on each output and ±1/5/10 ms timing nudges on every input/output. **Test sync clicks** sends quiet, once-per-second pulses through the selected output processing for ten seconds; press it again to stop. It helps you listen for timing differences and does not perform acoustic measurement.

**Health / devices** shows connected, disconnected, muted, failed, waiting and processing states; source-silence guidance; queue drops; driver latency; and measured DSP time per block. Processing time excludes native playback waits and is not total CPU usage. Move devices up/down to save their order, or hide/show them in the menu. Hidden devices keep their existing audio selection. Manual ordering takes precedence over Pin; hidden devices remain accessible in this dialog. Visibility and order are included in setup backups.

**Solo** temporarily silences other manager-routed outputs without changing their selection or native mute settings. **End solo**, stopping routing, deselecting the solo target, or its disconnection restores the other routed outputs. Panic mute still wins. Solo is a session-only control.

**App mixer** groups current app sessions for volume/mute and saved destination assignment. Windows uses native render sessions and its internal audio policy API; Linux uses PulseAudio/PipeWire-Pulse sink inputs. **Manager mix** sends through the manager's selected outputs and processing. A physical destination bypasses manager EQ/delay/solo. Some apps require playback restarted after an assignment. Unsupported policy calls and missing outputs are reported; failed assignments do not retry every poll. App routing preferences persist locally, including new app streams, but are not part of portable backups or scenes. Native app volume/mute belongs to the OS and is not saved in scenes.

Desktop hotkeys are off by default. Enable them in **Hotkeys**: Ctrl+Alt+Shift+P/M toggles output/microphone mute, O cycles visible pinned outputs (or visible outputs if none are pinned), and S cycles saved scenes. Customize each combination; registration conflicts are shown. Windows and X11 support native registration. On Wayland, configure the displayed `--action` commands in desktop settings. Commands control the already-running manager through its user-local channel. Automatic Wayland portal registration is still pending. Local Ctrl+Alt+P/M shortcuts remain available in the app window.

Version 0.9 adds **Backup / restore** in the window and tray. Export the current mix, named EQ profiles, scenes, labels, pinned devices, waveform/display choices and app preferences as one portable JSON file. Loading a file only builds a preview: nothing is applied until **Restore reviewed setup** is clicked.

Every saved device has a mapping choice: use current hardware of the same input/output type, keep its saved ID for later reconnection, or skip it. Exact IDs and unique native-name/type matches are suggested; ambiguous names never choose arbitrary hardware. Duplicate target assignments are rejected. Mappings also update saved scenes and their backup-output references. Named scene/profile catalogs are replaced by the backup; unrelated device display preferences are retained.

Restore first saves a local **pre-restore copy**, available through **Open pre-restore copy** even after restarting the app. Microphone Listen/Meter restoration is off by default, and scene microphone-restore policy is reset to off unless explicitly opted in. Current mute guards remain active. Driver setup, login registration, recovery records, update-check timestamps and executable paths are excluded. Freeze snapshots stay session-only and are cleared on restore. Restore keeps routing's current on/off state; a source-layout change may restart an already-running route. Native hardware failures are reported, and the safety copy remains available.

Version 0.8 adds **Scenes** in the window and **Audio scenes** in the tray. Configure a mix, then save it under a name such as Desk, Gaming or Movies. Apply restores stored output selections, connected-device volumes/mutes, input/output EQ, delays, PCM layout, EQ bypass and the chosen backup output. Save/update, rename, delete, import and export scenes from the same panel; up to 64 named scenes are supported.

**Previous mix** returns to the mix captured just before the last scene application. Repeated use swaps the two mixes for A/B comparison. It is session-only. Routing retains its on/off state. Healthy streams stay open when the system capture layout is unchanged; changing capture layout while running requires one controlled restart. Panic and microphone mute groups remain in force, and waveform/display preferences are preserved.

The optional **Also restore microphone Listen / Meter switches** checkbox is off by default: normal scene recall preserves current microphone capture switches. Opting in allows a saved scene to enable them. Input EQ and native input volume/mute are still scene controls. Native endpoint errors are reported rather than hidden. Disconnected device profiles are retained by exact ID; reapply a scene after reconnection to restore its native levels. Imported scenes validate before application and never import driver, login-startup, default-restoration or other operational settings. Automatic device remapping, per-app routes and scene-on-startup/connect rules remain separate backlog work.

Version 0.7 adds per-device **Freeze** in the main card and Equalizer. It holds a shared three-second waveform snapshot and level readings while routing, EQ, and input capture continue. Switch views or resize without losing the held trace; unfreeze to resume live rendering. Freeze is session-only, is labelled clearly, and never saves audio to disk. With no stream available it shows an honest empty snapshot instead of enabling a microphone.

Windows taskbar grouping now uses the stable `Calzon.SimpleSoundManager` identity on the launcher, app process, and app-owned shortcuts. This follows [Microsoft's AppUserModelID rules](https://learn.microsoft.com/en-us/windows/win32/shell/appids) so versioned releases do not become separate taskbar applications. The installer repairs matching pins, including hidden shortcut folders. A legacy cached pin may need one unpin/re-pin from the running app after upgrading.

**Reset meter holds** in the main window clears held peaks and clip counts for all devices. **Reset meter hold** in an Equalizer affects only that device. Frozen shapes and their RMS readings are retained, and audio continues. Double-clicking a trace still resets that device's holds. Hiding Waveform pauses rendering; Freeze pauses the displayed data rather than playback.

Version 0.6.3 fixes EQ waveform visibility: Waveform on now displays a compact live trace beside EQ controls, while Display → Live waveform gives the larger view. Both obey the device's Waveform switch. The response curve remains a static EQ gain curve, distinct from the moving audio trace.

Version 0.6.2 adds a saved **Waveform** checkbox on each input and output. In its Equalizer, **Display** switches between the advanced EQ controls and a larger **Live waveform**; the mode is saved per device. Its Waveform checkbox shares the main card's preference. Hidden waveform display timers stop without changing routing or Meter/Listen. **Bypass all EQ** temporarily bypasses filters, preamp, balance and EQ headroom across routed inputs/outputs without overwriting profiles or delays; the final peak guard and mute controls remain active. **Reset all delays** clears output, monitor, and system-input timing, including saved disconnected devices, while preserving EQ and selection.

Clicking the pinned/Start Menu shortcut while the app is running now directly reopens its window through a user-local channel, even if the tray icon is hidden. It does not start another audio engine. Existing versions older than 0.6.2 need to be closed once during installation because they cannot receive reopen requests.

The app, tray, stable launcher and shortcuts now share an original speaker/waves/level-dial icon. SVG artwork is rendered directly at each required size; Windows embeds seven sizes from 16–256 px. The installer assigns the current release's icon file to repaired shortcuts to avoid stale generic icons. Linux launchers use the same SVG.

Both graphic EQ banks have horizontal dB guide lines and a highlighted zero line: classic ±12 dB in 3 dB divisions, earlier ±24 dB in 6 dB divisions. Guides track the actual slider travel when the window is resized.

Version 0.6.1 restores always-visible Output delay, Monitor delay, exact millisecond entries, and System audio input delay in the Inputs tab. Auto sync delays remains in the main toolbar. Layout / backup hides only channel layouts and the backup-output picker. Existing delays and EQ headroom settings are retained.

## Updates

Open **Updates** in the window, or **Check for updates** in the tray. Optional startup checking is enabled by default and runs at most once per day. Disable it in Updates for fully offline operation. Checks read the public `mrcalzon02/HB-TTRPG-tools` GitHub Releases list and filter stable `simple-sound-manager-vMAJOR.MINOR.PATCH` tags. Other Foundry tools, drafts, and prereleases are ignored. No account or token is needed.

A newer release offers **Update / Not now** and release notes. Windows prefers the verified conventional Setup.exe for new releases and keeps ZIP validation/installation for older releases; Linux still downloads source ZIPs. Update downloads while audio continues and verifies the GitHub SHA-256 asset digest or published SHA256SUMS.txt and advertised size, plus ZIP paths when applicable. **Install and restart** is a separate explicit action. It restores owned audio defaults, closes streams, and starts a helper that waits for the process to exit before running the per-user installer and reopening the app. Settings and prior Windows releases are retained. Updates do not install audio drivers or enable login startup. Failed checks/downloads leave audio and the installed version intact. Installer logs are in the settings folder under `updates/install.log`.

Linux receives the source ZIP and uses its regular user installer, including dependency downloads; the same Python/Qt/Pulse prerequisites apply. Live Linux handoff still needs hardware validation. Windows packages are not Authenticode signed; hashes verify correspondence to the trusted GitHub release, not an independent publisher certificate.

Maintainers: build with build.ps1, install Inno Setup 6 (ISCC.exe), run `python prepare-release.py`, and publish Setup.exe, both ZIPs and SHA256SUMS.txt as a GitHub Release under the product-specific tag. Use the generated `build/release-VERSION/RELEASE_NOTES.md` as the release description, updating its validation status with verified results. Use `--latest=false` so other tools using `/releases/latest` retain their existing download. Update the Foundry page and tools/sound-manager/release.json to match. This tag convention allows independent tools to have separate release series in the same repository.

## Routing and device controls

Version 0.6 adds stable-reconnect recovery, a chosen backup output, explicit Retry selected, and bounded recovery after capture/service failures. Reconnection requires a device to disappear and then remain available for six seconds; attempts have a thirty-second cooldown and a three-attempt limit per five minutes. A failed device that merely stays listed is not repeatedly reopened. Manual Stop or Cancel retry cancels recovery. Startup/service availability is retried for a bounded period; persistent failures display a manual retry option. Resume notifications request delayed recovery on Windows and Linux systems with logind/QtDBus support.

Choose a **Backup output** under Layout / backup. It is used only if selected outputs fail, and does not overwrite your saved selection. Microphone processing is restarted only if its Meter/Listen setting was already enabled.

Windows shortcuts now use a stable launcher at the main install path. The launcher opens the current release, rather than a stale old executable. The installer repairs matching desktop/Start Menu/taskbar shortcuts and updates login startup to the stable entry. The version is displayed in the window title and heading.

Version 0.5 adds **Mute all outputs** and **Mute all microphones** in the window and tray. Restore returns devices to their previous mute states, so an already-muted device stays muted. Output panic mute also silences the processing path without reopening streams. The group mute remains in force for newly connected devices and survives an app restart. `Ctrl+Alt+P` and `Ctrl+Alt+M` operate these controls while the manager window is active. Version 0.10 adds separate opt-in desktop hotkeys described above.

Use **Pin** to put a device first, **Rename** for a friendly label, and the search box to filter devices. Driver names and IDs are preserved. Volume, EQ, timing and waveforms stay visible; **Layout / backup** reveals channel layouts and backup controls.

EQ **Undo/Redo** keeps up to 50 states for each device during the app session, including profile loads and reset. Rapid changes to one slider form one editing step. Waveforms display peak hold, smoothed RMS level in dBFS, and samples that hit the EQ peak guard. Double-click a waveform to clear its peak/clip hold. These levels describe the processed stream before the OS endpoint's volume control.

**System audio layout** selects Auto, Mono, Stereo, Quad, 5.1, 7.1, or 7.1.4 PCM. Auto follows the channel count of the selected hardware. Each output's Playback layout can retain native channels or downmix. Modes beyond its configured channel count are disabled. Configure real surround hardware in the operating system first. Stereo sources keep their original front channels; extra speakers are not artificially filled. Center/surround/height signals are folded when necessary, with headroom; LFE is not dumped into ordinary stereo speakers.

Windows multichannel capture uses the cable's multichannel endpoint and temporarily sets its PCM format; the original format is restored on Stop/Quit. Linux creates a null sink with an explicit channel map. Mono capture can use a stereo device with a software mono mix. Layouts are live PCM channel arrangements, not Dolby codec encoders. Dolby Digital/Plus/TrueHD/AC-4 bitstreams and Atmos object metadata are not preserved by a normal mixed PCM loopback. An external player may decode supported content to PCM before routing. Real Atmos delivery requires a compatible spatial/encoded output integration and hardware; a 7.1.4 PCM label alone does not mean Dolby Atmos support. Common receivers may require an encoded/spatial route for height channels rather than accepting 12-channel PCM.

The main EQ view is a classic 15-band sound balancer from 25 Hz to 16 kHz, grouped into sub bass, bass, mids, and treble/brilliance. Separate **Bass**, **Mid**, and **Treble** sliders provide broad tone adjustment. Every input and output has its own Equalizer button and settings. The earlier ten-band and parametric controls remain in additional tabs so existing adjustments are preserved.

Each device card displays a rolling three-second waveform of its processed stream. Output waveforms update while routing runs. Turn **Meter** on for a microphone waveform without hearing it, or use **Listen** to monitor the microphone through the selected outputs. Microphone EQ applies to the stream processed here; it does not replace other apps' direct microphone input. Bluetooth microphone capture can put a headset into call mode, so Meter and Listen remain off by default. The waveform history is a bounded in-memory envelope and is never written as an audio recording.

* Pick any combination of connected outputs with **Play here**, then **Start multi-output audio**.
* Each selected output has precise ten-band graphic EQ (±24 dB, 0.1 dB steps), plus up to 24 parametric filters: peaks, low/high shelves, low/high passes, and notches. Each filter has frequency, gain, bandwidth/Q, and an enabled switch.
* Preamp, stereo balance, EQ bypass, a response curve, automatic headroom, and a final peak guard help tune each output. Save named profiles, import/export JSON profiles, or copy EQ to another output without changing its selection or delay.
* Set output and microphone volume, mute, and default device from the same window.
* Close the window to keep routing in the tray. Use the tray menu to toggle outputs or quit.
* EQ, output selection, and delays survive restarts. Routing starts automatically when you open the app by default. Turn **Start sound automatically** off if you prefer manual control.
* **Start at login** is optional. It registers the app for your user account on Windows or creates an XDG desktop autostart entry on Linux. It opens in the tray where available, then routes audio automatically. Disable the checkbox to remove that entry.
* Each output has a 0–2000 ms delay slider. Add delay to devices that play early; a device that already plays late cannot be advanced, so delay the other devices to match it.
* **Auto sync** estimates compensation from driver-reported stream latency for active outputs and monitored inputs. It does not measure acoustic arrival times, and Bluetooth codec latency may not be included in the driver's report. Use the sliders for final listening adjustments.
* Stop or Quit restores the previous default output. On reopening after a crash, the app attempts to restore the recorded defaults.
* A failed output stays paused until you turn Play here off and on. Device polling does not repeatedly reopen failed Bluetooth streams. Healthy outputs keep playing.
* The signal status distinguishes received system sound from a silent capture bus.

During Windows routing, the ordinary Windows master slider and mute are read from the capture cable and applied to managed playback independently of physical endpoint trims. Starting or retrying does not reset the cable volume or mute. A saved compatibility mode for cables that already apply native volume is documented in [Help](HELP.md); live hardware validation remains pending.

**Play here** controls routed audio. **Mute** and volume control the real system endpoint, even when routing is stopped. Equalization affects audio passing through this app; it does not install system effects on every hardware endpoint. Input controls cover volume, mute, default microphone, optional **Listen** monitoring, and monitoring delay. Monitoring is off by default. Use headphones when monitoring microphones to avoid acoustic feedback. The input delay applies to monitoring inside this app; recording/voice apps still use their own input paths. A processed virtual microphone and microphone EQ are not implemented.

## Windows installation

Use the published `SimpleSoundManager-VERSION-Setup.exe` for a conventional per-user Windows installer, Start Menu shortcut, optional desktop shortcut, and Windows Installed Apps uninstaller. It doesn't need admin rights or Python. The old `Install.cmd` / `install-windows.ps1` remain for source installs and compatibility with older release ZIPs. Building from source requires Python 3.11 or newer.

Updates install in a separate release folder. If the manager is already running, installation leaves its playback untouched and updates the Start Menu shortcut for your next launch. Quit the old version through its tray menu before opening the update.

For multi-output audio and EQ, click **Windows audio setup** once. This downloads and runs the original signed **VB-CABLE** installer directly from [VB-Audio](https://vb-audio.com/Cable/index.htm); Windows asks for administrator permission. Wait until the app reports setup finished, then restart Windows. Reopen Simple Sound Manager, select outputs, and click Start. The manager itself does not need administrator rights.

VB-CABLE is third-party donationware from **www.vb-cable.com**; all participations are welcome. The base download is available without purchasing a paid cable pack. Its license is separate from this app. See [VB-Audio's terms](https://vb-audio.com/Services/licensing.htm), especially for professional use. It is installed separately and is not bundled in this repository's app binaries.

The driver provides a silent virtual speaker. This app captures that speaker's stream, equalizes it separately for each destination, and sends it to the enabled real outputs. It never routes the stream back to its capture speaker.

Apps that explicitly choose their own output or use exclusive/ASIO mode can bypass the manager. Choose **CABLE Input** or the system default inside those apps. Some already-running apps need playback restarted when Windows changes the default device. When routing stops, existing apps that remain on CABLE Input may also need playback restarted.

## Linux installation

Run `bash install-linux.sh` as your regular desktop user. Open **Simple Sound Manager** in the applications menu afterward. It creates a private Python environment and uses the existing PipeWire-Pulse or PulseAudio server to create its routing bus when you click Start. It removes the bus on a clean stop.

Prerequisites: Python 3.11+, venv/pip, `pactl`, `libpulse`, and a working desktop Qt environment. On Debian/Ubuntu, install `python3-venv`, `pulseaudio-utils`, `libpulse0`, and the normal Qt/XCB system libraries for your desktop. On Fedora/Arch use the equivalent distro packages. Existing playback streams on the previous default output are moved to the bus; apps explicitly assigned elsewhere keep that assignment. Pure ALSA/JACK setups without PulseAudio compatibility are not supported.

GNOME desktops without a tray extension keep the window visible; closing it stops and quits. Linux audio routing is implemented and covered by backend tests but has not been tested against live Linux hardware in this workspace.

## Build / check

Windows: `powershell -ExecutionPolicy Bypass -File build.ps1`. This compiles the stable launcher using the Windows .NET Framework 4.x C# compiler rather than PyInstaller `--onefile`. To generate Setup.exe and release archives, install Inno Setup 6 and run `python prepare-release.py`.

Development: install `requirements.txt` in a virtual environment, run `python run.py`, and run `python -m unittest discover -s tests -v`.

Read-only device inventory: `python run.py --probe`.

Offscreen preview using real device names: `python run.py --screenshot preview.png`.

The Windows distribution keeps its shared libraries beside the executable so the Qt libraries can be replaced. Build scripts collect dependency license notices. Source and scripts must accompany any redistributed binary; consult `THIRD-PARTY-NOTICES.md`.

## Practical limits

The routing engine processes PCM at 48 kHz and adapts named channels to each output. Different physical devices and Bluetooth codecs have different latency; the saved delays provide manual compensation, but synchronization may vary with connection or codec changes. Output queues are bounded to prevent delayed audio building up indefinitely, and failures are isolated to the affected output.

Settings live in `%LOCALAPPDATA%/SimpleSoundManager` on Windows and `$XDG_CONFIG_HOME/SimpleSoundManager` (usually `~/.config/SimpleSoundManager`) on Linux. The `SOUND_MANAGER_DATA` environment variable overrides that location for isolated checks.

For the new installer use Windows Installed Apps to uninstall. Old script-only installations can still be removed by deleting their `Programs/SimpleSoundManager` directory and Start Menu shortcut after quitting. Settings in `%LOCALAPPDATA%/SimpleSoundManager` remain intact. Uninstall VB-CABLE separately using its official setup program (administrator rights and a reboot required). Linux: quit, then remove the app's user-local directory, launcher, and desktop entry. Saved settings can be kept or deleted separately.
