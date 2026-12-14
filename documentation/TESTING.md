# Verification
- Tested in local Chromium: loaded the animated GLB, rendered it, and accepted typed Hindi commands for run, dance, seated doze, and stop. Test is replayable using scripts/smoke.mjs.
- Local behavior tests: Hindi parsing, interruption, automatic scheduling, and return to idle.
- Khronos glTF Validator: 0 errors. 49 warnings concern inherited asset joint slots with zero influence and automatically generated tangents. These are not a mobile GPU or battery benchmark.
- GLB: 2,413,492 bytes; 57,767 triangles, 33,363 vertices, five materials, one 32-joint skeleton, nine animation clips.
- The 3D viewport is a Windows test harness, not a native Android integration. No Android device benchmark was run.
