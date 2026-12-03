# Simple Sound Manager 0.10.2 — Windows master volume correction

Fixes the reported loss of effective Windows system master volume while multi-output routing is active.

- Read the capture cable's Windows master volume and mute during routing and apply master gain to managed playback.
- Respect Windows master mute and zero volume without changing individual device trims, EQ, delay, or selection.
- Stop forcing the virtual cable to 100% and unmuted when routing starts or retries.
- Display Windows master volume/mute in the running status.
- Provide an optional saved native-volume compatibility setting to avoid duplicate attenuation if VB-CABLE itself attenuates captured loopback audio. See Help for usage.
- Preserve existing settings, installer and updater paths.

Automated source checks passed on the hosted Windows runner for the fix commit. Live VB-CABLE and physical output verification remain pending; no acoustic or installed-driver validation is claimed. Direct-to-device applications remain outside the managed master path. The release workflow must independently pass its build and package checks before publication.

Update through Manage → Updates, then Install and restart. No audio driver reinstall is required.
