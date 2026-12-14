# Billu | Rigged character v2

This is the rigged 3D character build, not the Glass Tap sprite prototype. One warm ginger-and-white domestic cat, with a quieter expression, separate tapered whiskers, normalized four-weight skinning, 30 joints, and one local eyelid deformation. The GLB has 28 named clips. Blender Cycles rendered the included portrait from this same master.

## Files
- Billu-Rigged.blend: editable mesh, materials, animation actions and NLA, render scene.
- Billu-Rigged.glb: compact glTF asset (Y up, +Z forward).
- billu-animations.json: clip names/durations and loop flags; validation.json: Khronos results.
- Start-3D-Billu.cmd: Windows local preview, requires Node.js; exact Hindi commands or buttons. Touch the cat to get its attention. Enable the detail view for larger motion inspection.
- build_billu_rigged.py: reproducible Blender build; source/calico.glb is the CC0 source mesh.
- When included, Billu-3D-preview-debug.apk: separate Android preview app, not the Claude assistant. Debug sideload; not for distribution.

## Behaviour and integration
The local controller supports timed one-shots, gesture interruption, motion with turning, walk/run, sleep/wake transitions, jump, stretch, groom, dance, knock, touch and a few non-repetitive idle gestures. Tap/click never controls the operating system. The glass-tap visual cue is deliberately short. No real microphone, wake word, Hindi ASR, phone controls, network or assistant actions were built into this character test. Preserve Claude's existing input and speech/pointing pipeline; route his existing UI state into the character's animation state. A speaking clip moves the mouth region; it does not yet lip-sync live audio. The existing 2D Glass Tap asset can remain a fallback. No changes were made in Claude's checkout.

## Artist and source
[Mint: Calico Cat](https://mint.gg/free-3d-models/calico-cat), dedicated by the provider under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Retextured and re-rigged for Billu, with new animations and geometry for whiskers. No assets were taken from LoveFrom. The local renderer uses MIT-licensed Three.js; see bundled license.

## Tested and limitations
Blender imported the new model, exported the GLB and rendered the portrait; the Khronos validator reports no errors. Local desktop Chromium loaded all 28 clips; typed Hindi stop, running position change, sleep, wake, knocking, dance, jumping and grooming exercised. Animation is still a first-pass 3D prototype: loops and IK contacts need artist polish; close-up face/fur, weight transfer, and the lofted sleeping posture are not production quality. Real Android responsiveness, battery, device memory, live Hindi and three optimized model tiers are not yet verified.
