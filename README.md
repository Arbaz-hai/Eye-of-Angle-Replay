# Eye of Angle | Offline traffic-conflict replay

A reproducible, non-actuating research prototype extending Arbaz's November 2026 EyeofAngle Cyberwave pedestrian-assistance scene for Cohort 3. The existing scene uses a four-lane road, zebra crossing, sidewalks and a **static robot mock-up**; the exported schema declares digital twin sensors but does not expose working closed-loop actuation in this project. This extension uses real user-owned **Cyberwave Universal Schema** numeric geometry and clearly synthetic vehicle observations to demonstrate offline conflict analysis.

**AI assistance disclosure:** The December 27 replay, tests, documentation and video were developed with AI assistance at Arbaz's request. The November scene is the existing work; the replay is new. The original scene has not been overwritten.

## Demo

[Watch or download the 48-second generated replay video](https://github.com/Arbaz-hai/Eye-of-Angle-Replay/blob/main/artifacts/eye-of-angle-offline-demo.mp4).

## Run

From the repository root with Python 3.10+:

```sh
python -m unittest discover -s tests -v
python replay.py
```

To regenerate the demonstration video under one minute:

```sh
python -m pip install -r requirements.txt
# FFmpeg must be available on PATH
python render_demo.py
```

For your own Cyberwave scene, open the environment editor, **File → Export → Export as Universal Schema JSON**, then run `python extract_scene.py path/to/export.json`. The shipped `scene_geometry.json` includes only sanitized numeric box primitives, stripping twin IDs, mesh URLs, account references, arbitrary metadata and assets. The original export has 118 procedural links, including two ambiguous repeated names, and the sanitized fixture keeps 110 unambiguous box primitives. No third-party robot models or assets are redistributed.

## Method

The exported road is 14 m wide and the crosswalk 4 m wide. A signed constant-velocity model predicts the interval during which a vehicle's bounding box overlaps the crossing x extent. Age and position uncertainty expand the predicted box; missing/stale/nonfinite observations, incomplete coverage and unknown signal state yield unavailable status unless an observed modeled conflict already exists. Signals and velocity observations in this replay are deterministic scenario data, not real sensors.

Eight scenarios exercise opposing traffic, a stopped vehicle, receding traffic, stale or missing observations, signal stop, and position uncertainty. Eleven unit tests cover interval direction, boundary inclusion, invalid inputs, and fixture dimensions. `artifacts/scenarios.json` is the actual output of the same replay code.

## Important limitations

This is an **offline geometry-based 2D replay**, not a validated autonomous crossing system. It does not run Cyberwave's remote MuJoCo physics or use live device telemetry; the cloud browser could not initialize its WebGL viewer. It does not command robots, signals, vehicles, or pedestrians, and does not authorize a crossing. A “NO CONFLICT IN MODEL” label is only a statement about the synthetic observation window, not safety. No real-world deployment, collision prevention, perception, accessibility or performance claims are made. Future work requires live simulation, real sensing, validated kinematics, uncertainty and human oversight.

