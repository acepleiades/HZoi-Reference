# HZoi animation inventory

The reference includes 83 rest-pose AnimSequences at the HZoi 1.9.0 animation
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
| `HZoi_shower_idle` | MA | 3 s |
| `HZoi_shower_handjob` | F, M, MA | 10 s |
| `HZoi_shower_fellatio` | F, M, MA | 10 s |
| `HZoi_shower_rear_sex_grabbing_breasts` | F, M, MA | 10 s |

## Converted bed tracks

The single-bed and queen-bed branches share 36 converted tracks across
these twelve sets. Each frame count measures intervals at 60 fps.

| Source stems | Tracks per stem | Duration at 60 fps |
| --- | --- | --- |
| `FemaleAllFours_S0`, `FemaleLyingOnSide_S0`, `Sitting_S0`, `SpreadLegsFemale_S0` | F, M, MA | 280 frames (4⅔ s) |
| `MountedFemale_S0`, `ReverseMountedFemale_S0` | F, M, MA | 300 frames (5 s) |
| `KissingRubbingClitoris_S2`, `LyingRubbingClitoris_S2`, `SpooningSex_S2` | F, M, MA | 600 frames (10 s) |
| `Sx_Doggystyle_S2`, `Sx_DoggystyleLoweredTorso_S2`, `RearSexHoldingArms1_S2` | F, M, MA | 600 frames (10 s) |

The final row supplies the [three bundled positions under Female All Fours](authoring-walkthrough.md#share-tracks-across-two-bed-sizes).
The player pack includes all nine tracks. This checkout supplies a rest-pose
placeholder at each of those paths.

## Optional AAL tracks

Each row uses three synchronized tracks at 60 fps over ten seconds. Both
bed sizes share the same `_F` and `_M` tracks and use the same `_MA` track
in the [attachment profile](../packs/hzoi/profiles/region_attachment.json).
The player supplies these nine tracks separately. They are outside the
83 HZoi placeholders and the HZoi import plan.

| Position | Object stem in `/Game/AAL/Animations/` | Parent idle |
| --- | --- | --- |
| Missionary | `AAL_bed_frontal_sex` | Spread Legs Female |
| Rear Sex Squatting | `AAL_bed_rear_sex_squatting` | Female All Fours |
| Prone Sex | `AAL_bed_prone_sex` | Female All Fours |

## Standing solo tracks

| Object stem | Use | Duration at 60 fps |
| --- | --- | --- |
| `45_StandingMasturbation_S1_F` | First solo loop | 600 frames (10 s) |
| `45_StandingMasturbation2_S1_F` | Second solo loop | 600 frames (10 s) |
| `45_StandingMasturbation_Climax_F` | Shared one-shot | 300 frames (5 s) |

The female solo hub references inZOI's own idle animation. Each loop routes
to a one-shot on task completion, and each one-shot returns to its own loop.

## Hand placement

**Declare each sustained hold in the scene's `actions` array.** Choose the
[holding action](https://github.com/acepleiades/SceneZOI/blob/main/docs/scene-metadata.md#holding-a-body-region)
for the region beneath the palm. A pose tag alone cannot trigger adjustment.
The `actor` owns the hand and the `target` supplies the contact surface.

In [Sofa Idle](../packs/hzoi/scenes/10_sofa_idle.json), both hands rest on
the same Zoi's thighs. One entry covers both hands.

```json
{"type": "holding_thigh", "actor": "female", "target": "female", "performer": "female"}
```

In [Standing Rear](../packs/hzoi/scenes/04_standing_rear.json), the two hands
hold different regions. Declare both `holding_waist` and `holding_wrist`.
SceneZOI adjusts the waist contact and leaves the wrist grip as animated.

In [Rear Sex Squatting](../packs/hzoi/scenes/oare/queen/aal_rear_sex_squatting.json),
both palms rest on the upper back near the shoulder blades. SceneZOI
uses `holding_shoulder` to fit the hands there. The `holding_back` action
describes the contact for add-ons and cannot trigger adjustment on its own
in SceneZOI 1.15.0. In [Prone Sex](../packs/hzoi/scenes/oare/queen/aal_prone_sex.json),
one `holding_waist` action covers both hands.

With your own motion or the player pack, start each palm close to and
facing the intended surface. Compare a full loop with
[Hand Placement](https://github.com/acepleiades/SceneZOI/blob/main/docs/settings.md#hand-placement)
on and off, then try another body shape and outfit. The reference poses
let you check the declarations and asset paths only.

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

The bed and shower idles reuse SceneZOI's neutral body tracks. That leaves
only an MA track for each idle in the table. The [attachment profile](../packs/hzoi/profiles/region_attachment.json)
maps both `scenezoi.shower_idle` and `hzoi.shower_idle` to the same three-second
clip. Each shower activity has its own set of three tracks.
The AAL scenes reference a separate library supplied by the player.
The sofa branch uses `sofa.pair` and a 44 cm authored support plane. Its
original activity tracks contain ten one-second cycles at 60 fps, with the
movement peak at frame 30 of each cycle. The placeholders retain the timing
and hold the reference pose.
[Placement and optional-track examples](authoring-walkthrough.md)

Use the [placeholder generation steps](reference-assets.md#regenerate-the-animation-placeholders)
to recreate these assets in a separate ModKit project. For motion, contact,
attachment alignment and procedural effects, test with your own clips or
the HZoi player pack. A successful placeholder load does not validate those details.
