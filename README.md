# Pocket preview (current visual direction)
Open Start-Billu.cmd. See documentation/POCKET_BILLU.md. The 3D prototype described below is archived art research and can be inspected at /rig-study; it is not the current visual direction.

# Billu Character Engine | बिल्लू
One ginger-and-white character, developed separately from the Android assistant. Nothing connects to an AI service, microphone, or public server.

## Play the Windows preview
Double-click **Start-Billu.cmd** or run `npm.cmd run preview` and open http://127.0.0.1:8421/. Tap in the stage to get his attention. Buttons and typed Hindi use the same local behaviour controller. Try बिल्लू, दौड़ो। then बिल्लू, रुको।. Close the console to stop the server. Dependencies are already in this working copy; a new copy uses `npm ci --ignore-scripts`.

## Rebuild and check
With Python 3 and Node installed:
1. `python scripts/bake_vertex_coat.py`
2. `python scripts/add_motions.py`
3. `npm.cmd run validate` and `npm.cmd test`
4. With the preview server open, `node scripts/smoke.mjs 8418`
5. When Blender is available: `blender --background --factory-startup --python-exit-code 1 --python scripts/blender_master.py`.

See documentation/ANDROID_INTEGRATION.md and licenses/THIRD_PARTY_NOTICES.md. The viewer is an engineering preview, not an Android app.


## Continuous-motion asset
The newer export is in exports/pocket-asset-v1. Open its Open-Billu.html directly for the offline preview. Deliverable: exports/Billu-Glass-Tap-Asset.zip. Watch previews/Billu-glass-tap-preview.mp4. Rebuild with scripts/build_pocket_asset.py (project-local Pillow, OpenCV, NumPy and ImageIO FFmpeg required). Verification: 293 alpha-valid frames across four clips, eight-second MP4 decoded, offline Chromium test passed. The previous six-pose preview remains a visual study.

## Rigged 3D build
Run Start-3D-Billu.cmd for the new 3D character. Editable source: blender/v2/Billu-Rigged.blend. Runtime model, manifest and validation: exports/rigged-v2. The Windows browser preview exercises the new rig and does not use the rendered sprite study.
