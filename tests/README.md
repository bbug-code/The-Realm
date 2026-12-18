# Local acceptance checks

Run the commands in the [root guide](../README.md). Static checks cover required files, project links, Windows export paths, world layout and image signatures. Engine tests use an isolated user directory for save fixtures. They do not measure graphics performance.

1. Open the browser study offline. Toggle M twice, explore, wait twice and reset. Verify both maps appear.
2. Start the Godot scene. Try G before rescue and after rescue. It must stay locked until the last pledge line is acknowledged. Turn guidance off and confirm the quest stays active.
3. Save, move and reload. Confirm the time, location, explored cells and companion state return. Toggle the camera and check that M pauses movement.
4. Reach the north gate. Confirm sparkles clear and the quest completes. Reload and verify completion persists.
5. Export Windows, close the editor and start the EXE with Steam closed and networking off. Verify a fresh save is separate from the debug slot.
6. Repeat on the first representative town scene for 15 minutes at 1280 x 720. Record frame times, memory, free disk and stalls in tests/results. Aim for 30 FPS. The empty lane cannot establish a production baseline.

The road planner, romance data and character presets are foundations. Check them again when real terrain, UI and characters are connected.
