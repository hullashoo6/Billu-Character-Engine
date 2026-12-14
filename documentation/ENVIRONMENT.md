# Windows checks
- Windows 11 Home Single Language, Intel Core i3-1115G4, 2 cores / 4 threads.
- About 11.8 GiB visible RAM; about 1.1 GiB free at initial check. Intel UHD Graphics, driver 30.0.101.1404. About 62.6 GiB free on C: at initial check.
- Existing Python 3.15.1, Git and Node.js; npm dependencies installed into this project only with install scripts disabled. Windows preview tested headless using a separate temporary Chromium profile with software WebGL.
- Blender was not in PATH or Program Files. Portable 4.5.17 download from the official Blender release archive. CPU render planned to limit iGPU and RAM pressure. Read the presence of blender/Billu.blend and documentation/blender-inspection.json to distinguish a completed Blender render from source scripts alone.
- No system setting changes. Claude’s Android repository untouched.

## Verified Blender setup
Portable Blender 4.5.17 LTS was extracted inside the project's tool cache. The archive SHA256 matched the official archive checksum: 282b9bfc14065d6341c0d70d83992f80bde09d99e0099bff260c94bbec93803d. Its CPU Cycles run imported the GLB, saved an editable master, rendered the portrait and reopened the 32-bone model with nine clips. No global install or separate add-on was needed.

## Android harness environment (rigged v2)
The Android SDK path recorded by the separate assistant was no longer present at build time. The project now has its own checked copies of API 36, Build Tools 36.0.0 and platform tools in the Billu tool cache, downloaded from Google's repository and matched against repository checksums. The separate debug app assembled offline; no phone was listed and nothing was installed on a device. The debug manifest requests no permissions.
