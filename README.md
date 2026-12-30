# XRE Controller Smoothing

Magisk module for the VIVE XR Elite, build 13028 (Android 12). It adjusts the smoothing applied to **controller** poses in the
tracking service (`com.htc.vr.device.ser`), upstream of both OpenXR and Wave. Head and hands are not affected.

**Little tested.** It installs and loads on a headset (`state=active`, level 1), but the effect of levels 0, 2 and 3 has only been
checked by emulation on a PC.

## Levels

| Level | Name | Effect |
|---|---|---|
| 0 | Raw | Low-pass filter requested off, and no more 100 ms glide hiding optical corrections over 1 cm. Corrections become clean jumps. |
| **1** | **Stock (default)** | HTC's behaviour. The low-pass filter is already off, the glide is on. |
| 2 | Light | 60 Hz low-pass filter in the controller, glide on. |
| 3 | Strong | 20 Hz low-pass filter in the controller, glide on. |

Four steps rather than a continuous setting: the controller accepts no other filter values. The tracking software compensates
the filter's delay by shifting timestamps (5 ms at 60 Hz, 10 ms at 20 Hz). This module does not touch motion prediction.

A new level applies at the **next app switch** or the **next controller reconnection**, without a restart. Only the first
installation needs a reboot.

## Control interface

    su -c 'sh /data/adb/modules/xre_controller_smoothing/ctl.sh <command>'

| Command | Output |
|---|---|
| `get` | `0` to `3` (`-1` if the property holds an unknown value) |
| `set <0-3>` | `level=N` and `applies=next_app_switch_or_controller_reconnect` |
| `status` | `level=`, `min=0`, `max=3`, `default=1`, `state=` |
| `reset` | back to level 1, and rearms after a safety stop |

Exit codes: `0` ok, `2` bad argument, `3` module inactive, `4` write failed.

`state` is `active`, `reboot_needed`, `incompatible` (HTC's library changed, nothing is mounted), `safety` (too many unstable
boots, stock library restored), `corrupt`, `not_mounted` or `disabled`. Offer the setting only when it is `active`.

## What it changes

- It mounts a patched copy of `/vendor/lib64/libcrtracking.so`; the partition is untouched. The copy is made on the headset from
  the original, and only if its SHA-256 is exactly the expected one. No HTC file is distributed.
- It writes HTC's property `persist.tracking.feature.cr.hwlpf` (level 0 → `3`, 1 → `0`, 2 → `1`, 3 → `2`).

The property alone is not enough: HTC reads it when the controllers connect, then resets it at the next app switch. The patch
fixes that and adds the value `3`. With `0`, the original path is kept.

## Install and test

1. Install the zip from Magisk's Modules tab and reboot. `status` should show `level=1` and `state=active`; check that head,
   hands and controllers track normally.
2. On a computer: `adb logcat -v time CR:I HDrf:D '*:S' | grep LPF`
3. Run `set 3`, then start an OpenXR game with both controllers on. For each controller expect `Set LPF to 20Hz`, then
   `RF_CMD_SET_LPF: value=1`. After another app switch it must not go back to `Set LPF to Default`.
4. Compare levels 1 and 3 while aiming at a distant point. If nothing changes although the log is right, the controller
   firmware ignores the command: go back to 1.
5. Run `set 0`, restart the game, hide a controller behind your back and bring it back: it should snap instead of glide.

## Going back

- Setting only: `set 1`, then switch apps.
- Module: `set 1`, remove or disable it in Magisk, reboot. Uninstalling also clears the property.
- If tracking no longer works: `adb shell "su -c 'touch /data/adb/modules/xre_controller_smoothing/disable'"`, then reboot.

## Safeguards

- Both SHA-256 sums are checked before every mount; on a mismatch nothing is mounted.
- If the tracking service restarts 3 times or more shortly after boot, or after 3 boots in a row that were not validated, the
  module switches to `safety`. Keep the headset on for about 3 minutes to validate a boot.
- The scripts never block the boot.

`src/cave.S` holds the added code, `src/make_patch.py` the addresses, `src/emulate.py` the comparison of both libraries.
