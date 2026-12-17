# Build a scene players can configure

Start with the encounter you want to make. Decide what the characters should
look at, how they should sound, and what players should see when a task finishes.
These choices belong in the scene and its shared declarations. Gameplay mods
can start the same scene through the API and get the same authored behavior.
This checkout supplies rest-pose animation placeholders and silent audio.
Its JSON shows the real HZoi setup; use your own clips or the player pack
when checking motion, contact and sound.

## Match the furniture and the roster

HZoi 1.7.2 has 42 paired definitions and five solo definitions. Each role
specifies a body and `body_age: "Adult"`. Body age is an appearance
category, distinct from a growth stage. See
[SceneZOI's role declarations](https://github.com/acepleiades/SceneZOI/blob/main/docs/authoring.md#scenes-and-participants)
for packs that also specify `growth_steps`.

Compare the [standing pair](../packs/hzoi/scenes/01_standing_idle.json) with
the [solo idle](../packs/hzoi/scenes/solo/solo_standing_idle.json).
The paired roles include `is_lovable: true`. SceneZOI applies inZOI's
`IsLovable` test to paired Suggestive and Explicit scenes based on the
scene rating, regardless of that optional field. A pair that fails the
check can still use compatible General scenes. Solo sessions have no
partner check.

When you test navigation, check both the menu and the final scene.
SceneZOI checks the current roster against the destination and any
intervening transitions. Session restrictions can also hide a link. For
example, a General-only session can reach HZoi's standing idle without
offering its Explicit activities.

Compare the [single-bed hub](../packs/hzoi/scenes/05_single_bed_idle.json) and
[queen-bed hub](../packs/hzoi/scenes/05_queen_bed_idle.json), then open the
[queen-bed activity](../packs/hzoi/scenes/08_queen_bed_female_mounted_sex_kissing.json).
Each scene declares its furniture kind and the support plane of its source
animation. The bed scenes use a 0 cm authored plane. SceneZOI places that plane at the
surface defined by the selected in-game furniture profile. Keep the furniture
kind and the participant roles consistent throughout each branch so players
can navigate and Exit without changing bed or losing their role bindings.

The [manifest](../packs/hzoi.json) adds paths from the framework hubs.
Separate single and queen nodes make their navigation explicit and let them
reuse the same tracks where the motion works on both. Test contact and
clearance in game on the actual furniture.
[Furniture profiles](https://github.com/acepleiades/SceneZOI/blob/main/docs/furniture.md)

## Share tracks across two bed sizes

Follow **HZoi Bed Idle → Sitting Apart → Female All Fours** on a
[single bed](../packs/hzoi/scenes/oare/single/female_all_fours.json) or a
[queen bed](../packs/hzoi/scenes/oare/queen/female_all_fours.json).
Each idle offers the same three activities to an eligible pair. Open the
two files in any row and compare `furniture.kind`, `tracks` and the target
of **Return...**.

| Variation | Single bed | Queen bed | Menu priority | Peak phase |
| --- | --- | --- | --- | --- |
| Rear Sex | [Scene](../packs/hzoi/scenes/oare/single/rear_sex.json) | [Scene](../packs/hzoi/scenes/oare/queen/rear_sex.json) | 3000 | 29/60 |
| Lowered Torso | [Scene](../packs/hzoi/scenes/oare/single/rear_sex_lowered_torso.json) | [Scene](../packs/hzoi/scenes/oare/queen/rear_sex_lowered_torso.json) | 3001 | 28/60 |
| Pulling Arms | [Scene](../packs/hzoi/scenes/oare/single/rear_sex_pulling_arms.json) | [Scene](../packs/hzoi/scenes/oare/queen/rear_sex_pulling_arms.json) | 3002 | 27/60 |

Both files in a row use the same two body tracks. The
[attachment profile](../packs/hzoi/profiles/region_attachment.json) maps
both scene IDs to the same third track. Each **Return...** link leads to
Female All Fours on the selected bed. This gives six scenes from nine
tracks while keeping the two navigation paths separate.

Both hands rest on the waist in the first two variations. Pulling Arms
uses both wrists. Declare one `holding_waist` or `holding_wrist` record
for the pair. A single record covers both sides of the same region.
[Hand Placement](animations.md#hand-placement) adjusts the waist grips.
For Pulling Arms, animate the wrist grips and finger spacing throughout
the loop. The wrist declaration lets add-ons identify the contact.

HZoi includes these tracks, so the scenes omit `hide_if_tracks_missing`.
To check that your pack works without an optional library, start with
SceneZOI and HZoi alone. All three variations should be available on both
bed sizes in a session that allows Explicit scenes for the pair.

## Describe a sofa scene accurately

The [sofa idle](../packs/hzoi/scenes/10_sofa_idle.json) starts from
`scenezoi.sofa_idle`, then links to three activities. Every node in this
branch uses `sofa.pair`, the same two participant roles, and a 44 cm authored
support plane. That is the seat height in the animation's reference scene;
it does not replace the selected sofa profile's measured height.

For each [region hold](https://github.com/acepleiades/SceneZOI/blob/main/docs/scene-metadata.md#holding-a-body-region),
the `actor` supplies the hand and the `target` supplies the contact surface.
Choose the region under the palm. The following scenes use the same roles
for different kinds of contact.

| Scene | Contacts and gaze |
| --- | --- |
| [Idle](../packs/hzoi/scenes/10_sofa_idle.json) | He rests an arm over her right shoulder. Both look at each other. She rests her hands on her own thighs, so `holding_thigh` uses `female` for both the actor and the target. |
| [Handjob](../packs/hzoi/scenes/11_sofa_handjob.json) | The seating and eye contact remain. Her right hand performs the action. His hand holds her waist. |
| [Fellatio](../packs/hzoi/scenes/12_sofa_fellatio.json) | She kneels on the floor to his left. His gaze targets her head and hers targets his pelvis. He supports her head with `holding_head`. Her `holding_testicles` contact goes in the opposite direction. It describes the pose for add-ons without moving her hand. |
| [Rear sex](../packs/hzoi/scenes/13_sofa_rear.json) | She faces away and both actively move. He holds her belly and thigh. Her hand rests on his, so `holding_hand` goes from female to male. Both look toward each other's head. |

For the last scene, two `vaginal_sex` action records share the same anatomical
`actor` and `target`, but use different `performer` values. This tells a
gameplay integration that both participants actively move. Reversing actor
and target would describe a different anatomical action. Tags such as
`on_partner_right`, `hand_on_partner_thigh` and `bouncing`
come from [SceneZOI's shared dictionary](https://github.com/acepleiades/SceneZOI/blob/main/packs/scenezoi/metadata/tags.json).
These are plain shared IDs. SceneZOI supplies their definitions, so other
packs can use them without requiring HZoi. Add new tags to SceneZOI's shared
dictionary and submit a pull request; do not add a tag dictionary to your pack.
Using the same IDs lets gameplay integrations find the same posture or contact across packs.
Use the matching current SceneZOI build with both sofa-pair support and these
shared definitions. The `furniture_pairs` feature flag confirms the former; it does
not establish that an earlier build contains the shared tag dictionary.

Gaze chooses an eye target. It does not repair a head or body pose, so keep
head movement in the animation and test the result from several camera angles.
These reference assets stay in rest pose: their metadata describes the intended
player-pack scenes, not visible motion in the placeholders.

## Offer an optional animation library

Only [Missionary on a queen bed](../packs/hzoi/scenes/09_queen_bed_aal_frontal.json)
and its [single-bed counterpart](../packs/hzoi/scenes/09_single_bed_aal_frontal.json)
reference body tracks from Ace Animations Library (AAL). The
[coverage attachment profile](../packs/hzoi/profiles/region_attachment.json)
maps the corresponding attachment track. With `hide_if_tracks_missing` enabled,
SceneZOI shows each scene and its menu link only when all required tracks load
and match the authored timing. A player without AAL can still use the rest
of HZoi. The reference keeps these paths so you can see the real setup.

Use this pattern whenever players can install a library separately. Test
both configurations after restarting the game. With the library mounted,
check the loop, attachment sync, and Exit. Without it, check the menu and
API search results.
[Optional animation tracks](https://github.com/acepleiades/SceneZOI/blob/main/docs/authoring.md#optional-animation-assets)

## Let each character keep their voice

The [standing rear scene](../packs/hzoi/scenes/04_standing_rear.json)
asks for the `sex` voice context. SceneZOI looks up that context in the
speaking Zoi’s selected set. The player can choose a different voice or
silence that context for the same Zoi across scenes and save files. The
[Mature set](../packs/hzoi/voices/set_megu_hiiragi_mature_sex.json) shows
how continuous clips and named one-shot reactions live together in one set.

Put breathing, speech, and vocal reactions through `voices` and
`task_completion_voices` so the character’s selection and the female or male
voice slider apply. Use `sfx` for contact sounds or props so players can
adjust them independently with the Sound Effects slider. A vocal clip sent
through a sound emitter follows the Sound Effects slider and bypasses
the character’s voice choice.

Give animated facial expressions a context for the same reason. The player’s
chosen expression set supplies the clip. Reserve a fixed facial pose for
places where the shape is part of the scene’s timing or contact.
[HZoi voice examples](voices.md) · [Expression examples](expressions.md)

For overhead dialogue, use SceneZOI's shared speech queue in a gameplay add-on.
HZoi Gameplay uses it for witness reactions and SceneZOI Pregnancy uses it for
protection conversations. The voice sets above describe prerecorded audio
played by the scene.
[SceneZOI session speech](https://github.com/acepleiades/SceneZOI/blob/main/docs/session-speech.md)

## Check first-person playback

Use your own clips or the player pack for this check. Click the eye above
the panel, then right-click and drag to inspect the scene from each role.
Switching the controlled Zoi leaves first person, so click the eye again
for the other participant. Check the neck and shoulders throughout a loop
and after changing outfits or scenes. The viewer's glasses, headphones and
other head accessories should stay out of view and reappear on exit.
[SceneZOI camera controls](https://github.com/acepleiades/SceneZOI/blob/main/docs/playing.md#first-person-view)

## Give task completion a visible or audible result

Follow [SceneZOI’s shared Excitement task](https://github.com/acepleiades/SceneZOI/blob/main/packs/scenezoi/tasks/excitement.json) into the
[standing rear scene](../packs/hzoi/scenes/04_standing_rear.json). SceneZOI
defines the meter and completion event. The HZoi scene decides the rate and
cap for each role, then describes the response to reaching 100%. HZoi uses
SceneZOI’s shared definition under the [task provider rules](scene-tasks.md#how-scenezoi-resolves-shared-task-ids).

- `task_completion_sounds` plays a one-shot effect from the completing Zoi.
  It uses a shared sound set so several scenes can reference the same clip.
- `task_completion_voices` asks the selected voice set for a named response.
  The speaker can be the completing Zoi or the other role. HZoi gives the
  partner reaction priority when two lines would otherwise overlap.
- `movement_timing` marks an animation cycle and its peak phase.
  `completion_responses` uses that timing to slow the shared motion in sync
  and can shake the completing participant’s legs independently. In HZoi the
  male role starts the slowdown and either role can have its own shake.
  The sofa activities retain the standing scenes' timing: one cycle per
  second, peaking at phase `0.5` (frame 30 at 60 fps). A ten-second file
  contains ten cycles; use the cycle timing when synchronizing the response.

A meter can be useful on its own. Add a response when players need to feel
that something happened, and choose one that fits the action. Keep pack
effects on the scenes using them so another pack can share the task without
inheriting your sound or motion. On an autonomous scene, test whether the
desired response can finish before Exit and set a post-completion stay if
the authored presentation needs it.
[Task authoring](scene-tasks.md) · [Procedural completion controls](https://github.com/acepleiades/SceneZOI/blob/main/docs/completion-effects.md)

## Review a pack made with an AI agent

Give the agent the intended roles, contacts, furniture, voice contexts, and
what should happen at completion. Have it point to the corresponding JSON
in this reference and explain how each feature serves your scene. Ask it to
flag any behavior it left out so you can decide whether that was intentional.

Load the pack in game yourself. Change the character’s voice and volume,
then adjust Sound Effects separately. Watch both roles reach completion,
test any caps that should hold a role below 100%, and verify navigation and
Exit. Repeat with each optional library missing. The reference WAVs are
silent, so use your own recordings or the HZoi player pack for listening tests.

## Use these examples for your own scene

Build the scene you intend to make and choose the systems that fit it. For
example, a ported sexual scene can use separate male-genitals geometry in its
rest pose, a chosen voice set for moans, contact SFX, and a task-completion
response without a separate orgasm clip. Each solves a different part of the
encounter; leaving them out should be a decision about the scene.

The reference has rest-pose body tracks and silent audio. Use it to trace JSON
and registration, then test your own clips, contact and audio in game. Follow
[SceneZOI's authoring guide](https://github.com/acepleiades/SceneZOI/blob/main/docs/authoring.md)
for packaging and checks. Ask for authoring help or coordinate shared definitions
in the [OStim/SceneZOI Community Discord server](https://discord.gg/RECvhVaRcU).
