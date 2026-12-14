# Billu | Glass Tap | Pocket asset v1

One ginger-and-white character; one fixed view; transparent WebP animation atlases for idle, listen, glass knock and resting. Open Open-Billu.html on Windows after extracting the entire folder. Tap the cat to see the listening animation. Trigger the knock from its button. This is a silent, entirely local preview. The ready-made MP4 is for review, not the transparent app asset.

## Runtime handoff
Read billu-motion.json. All four atlases use 160 x 160 px tightly aligned cells, 24 fps, row-major order, and straight alpha. Keep the origin fixed between clips; draw at the intended small scale and do not intercept input outside the cat. The occupied part is narrower than the full transparent square. Keep idle/rest looping. Listen and knock are one-shots returning to idle. Knock events are optional sound cues and should not fire without deliberate user action. Decode sheets only when needed. Pause animation when hidden or the app is backgrounded. Include the 2D fallback; test on actual Android devices before integration.

## Scope and provenance
Original AI-assisted ginger-and-white design: poses developed for this project and interpolated into moving frames. No LoveFrom graphics/code and no material from the retired orange rig are included. No network, microphone, or dependencies in the preview. This is a fixed-camera animation asset; it is not a 3D rig or a mobile performance claim. Walking, running, jump, dance, lip-sync, and convincing lie-down transitions are not in this packet. Rest is a loop, not a sit-to-sleep transition. The current Android project was not changed.
