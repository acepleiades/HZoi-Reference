# HZoi animation inventory

The reference includes 73 rest-pose AnimSequences at the HZoi 1.7.1 animation
paths. They match the player pack's skeletons, frame rates and durations.
Unreal holds the skeleton's reference pose throughout each clip. The native
validation report verifies zero bone tracks, curves and notifies for each clip.

In the scene declarations, F and M tracks target the characters. MA tracks
target the attached mesh independently on the same scene clock. The table
shows the paths and timing retained for those examples.

| Source stem | Tracks | Duration |
| --- | --- | --- |
| `HZOI_Standing_idle` | F, M, MA | 3 s |
| `HZOI_Standing_hand_job` | F, M, MA | 10 s |
| `HZOI_Male_standing_female_kneeling_fellatio` | F, M, MA | 10 s |
| `HZOI_Standing_rear_sex` | F, M, MA | 10 s |
| `HZoi_bed_idle` | MA | 4 s |
| `HZoi_bed_fellatio` | F, M, MA | 10 s |
| `HZoi_bed_female_mounted_sex_kissing` | F, M, MA | 10 s |
| `HZoi_bed_handjob` | F, M, MA | 10 s |
| `HZoi_sofa_idle` | F, M, MA | 4 s |
| `HZoi_sofa_handjob` | F, M, MA | 10 s |
| `HZoi_sofa_fellatio` | F, M, MA | 10 s |
| `HZoi_sofa_rear_sex` | F, M, MA | 10 s |

## Converted bed tracks

The single-bed and queen-bed branches share 36 converted tracks across
these twelve sets. Each frame count measures intervals at 60 fps.

| Source stems | Tracks per stem | Duration at 60 fps |
| --- | --- | --- |
| `FemaleAllFours_S0`, `FemaleLyingOnSide_S0`, `Sitting_S0`, `SpreadLegsFemale_S0` | F, M, MA | 280 frames (4⅔ s) |
| `MountedFemale_S0`, `ReverseMountedFemale_S0` | F, M, MA | 300 frames (5 s) |
| `KissingRubbingClitoris_S2`, `LyingRubbingClitoris_S2`, `SpooningSex_S2` | F, M, MA | 600 frames (10 s) |
| `Sx_Doggystyle_S2`, `Sx_DoggystyleLoweredTorso_S2`, `RearSexHoldingArms1_S2` | F, M, MA | 600 frames (10 s) |

The final row supplies the [three variations under Female All Fours](authoring-walkthrough.md#share-tracks-across-two-bed-sizes).
The player pack includes all nine tracks. This checkout supplies a rest-pose
placeholder at each of those paths.

## Standing solo tracks

| Object stem | Use | Duration at 60 fps |
| --- | --- | --- |
| `45_StandingMasturbation_S1_F` | First solo loop | 600 frames (10 s) |
| `45_StandingMasturbation2_S1_F` | Second solo loop | 600 frames (10 s) |
| `45_StandingMasturbation_Climax_F` | Shared one-shot | 300 frames (5 s) |

The female solo hub references inZOI's own idle animation. Each loop routes
to a one-shot on task completion, and each one-shot returns to its own loop.

## Timing and asset paths

The [import plan](../imports.json) maps source filenames to the native
object paths used by the scene JSON. The
[animation inventory](../animation-inventory.json) gives the original
timing, frame ranges, and bone data. The
[placeholder manifest](../animation-placeholders.json) records the actual
reference skeleton and timing for each replacement. The
[native validation report](../animation-placeholder-validation.json) records
the verified empty animation data and hashes of the generated packages.
These inventories can guide exports from your own animation rig.

The HZoi bed idle nodes reuse the framework's neutral bed body tracks.
The AAL scenes reference a separate library supplied by the player.
The sofa branch uses `sofa.pair` and a 44 cm authored support plane. Its
activity tracks contain one-second cycles at 60 fps, with the movement peak
at frame 30 of each cycle. The full clip lasts ten seconds; it is not one
ten-second movement cycle.
[Placement and optional-track examples](authoring-walkthrough.md)

Use the [placeholder generation steps](reference-assets.md#regenerate-the-animation-placeholders)
to recreate these assets in a separate ModKit project. For motion, contact,
attachment alignment and procedural effects, test with your own clips or
the HZoi player pack. A successful placeholder load does not validate those details.
