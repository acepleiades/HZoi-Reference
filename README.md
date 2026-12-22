# HZoi Reference

**Looking for the mod?** [Download the free HZoi player ZIP](https://www.patreon.com/skyrimaceanimations/posts/hzoi-public-174452155). [Get SceneZOI](https://acepleiades.github.io/SceneZOI/).

**HZoi Reference** is the authoring edition of **HZoi 1.9.0**. Use
[SceneZOI 1.15.0 or newer](https://github.com/acepleiades/SceneZOI/releases/tag/v1.15.0)
to build and validate the examples. The [Hand Placement guide](docs/animations.md#hand-placement)
shows how to declare holds for different body shapes and outfits.

Explore all 55 scene definitions across the standing, solo, single-bed,
queen-bed, sofa and shower booth branches. The repository supplies 83 rest-pose
AnimSequences, 9 supporting ModKit assets and silent replacements
for all 702 audio sources.

For authoring help and collaboration, join the
[OStim/SceneZOI Community Discord server](https://discord.gg/RECvhVaRcU).

## Learn from the pack

- Follow the [authoring walkthrough](docs/authoring-walkthrough.md) to connect
  furniture, character voices, and task completion in your scene. It
  explains why each feature is used and what to test in your own pack.
- Open the [pack manifest](packs/hzoi.json) and [scene files](packs/hzoi/scenes/).
  Each scene has its own file. The manifest adds paths from SceneZOI’s
  standing, female solo, single-bed, queen-bed, sofa and shower booth hubs.
- Compare [participant and navigation rules](docs/authoring-walkthrough.md#match-the-furniture-and-the-roster)
  to see why a General idle can open even when some destinations are unavailable.
- Follow the [female solo hub](packs/hzoi/scenes/solo/solo_standing_idle.json)
  and [a solo loop](packs/hzoi/scenes/solo/solo_standing_masturbation.json)
  to see how task completion plays a one-shot and returns to the chosen loop.
- Follow **HZoi Bed Idle → Sitting Apart → Female All Fours** to compare
  [five positions on two bed sizes](docs/authoring-walkthrough.md#share-tracks-across-two-bed-sizes).
  HZoi provides three positions. Ace Animations Library (AAL) 1.1.0 adds
  **Rear Sex Squatting** and **Prone Sex**.
- See how [optional tracks](docs/authoring-walkthrough.md#offer-an-optional-animation-library)
  let players with an earlier AAL release choose **Missionary** under
  **Spread Legs Female** while the two newer positions stay hidden.
- Compare the [sofa idle](packs/hzoi/scenes/10_sofa_idle.json) and
  [sofa activity](packs/hzoi/scenes/13_sofa_rear.json) for a 44 cm authored
  support plane, role-specific gaze, hands resting on the same Zoi and
  one hand resting on a partner's hand.
- See how the [shower scenes](docs/authoring-walkthrough.md#support-direct-entry-into-a-shower-scene)
  keep swimwear and accessories when a gameplay mod starts an activity directly.
- For more detail, see [voices](docs/voices.md), [expressions](docs/expressions.md),
  [shared scene tasks and definition precedence](docs/scene-tasks.md), and the
  [animation inventory](docs/animations.md).
- For attachments for male genitals on different bodies, see
  [SceneZOI coverage patches](https://github.com/acepleiades/SceneZOI/blob/main/docs/coverage-patches.md). The shared framework profile keeps the stock default
  and selects the fitted patch for the exact ZoiBits body mesh.

For your own pack’s starting files and schema, use the
[SceneZOI authoring guide](https://github.com/acepleiades/SceneZOI/blob/main/docs/authoring.md).
HZoi supplies data and media. SceneZOI handles playback, effects, and cleanup.

## See how gameplay add-ons use these scenes

- **HZoi Gameplay** uses the authored roles, actions and Excitement goals
  to start staged encounters from native invitations.
  [Start request and stage selection](https://github.com/acepleiades/HZoi-Gameplay/blob/main/docs/autonomous-scene-start.md)
- **SceneZOI Barrier Protection** registers a condom-equipped attachment
  that keeps the original scene's attachment track when the skeleton matches.
  [Replacement variant](https://github.com/acepleiades/SceneZOI-Barrier-Protection/blob/main/packs/barrier/latex.json)
- **SceneZOI Pregnancy** checks the current action, task completion and
  committed protection state for the affected pair before an attempt can
  qualify. [Pregnancy event requirements](https://github.com/acepleiades/SceneZOI-Pregnancy#which-events-can-start-a-pregnancy)

For play with these add-ons, install the actual HZoi player ZIP and follow
each add-on's requirements. This checkout is for inspecting the authoring
examples and their asset paths.

## Build or inspect the example

You can read the JSON directly. Follow the
[setup and checks](docs/reference-assets.md) to build or open the assets in
ModKit. Use a separate project environment because the reference uses the
same native ID as the player pack. The silent WAVs retain the original
formats and durations. The importer builds fresh SoundWaves from them.
The animation placeholders keep the original paths, skeletons, frame rates,
and durations, but hold the skeleton's reference pose throughout. They let
you inspect declarations and test asset loading; use your own animations or
the player pack to review motion and contact.

## Rights and attribution

The separately distributed original HZoi motion has an
[animation-only license](HZOI-ANIMATION-LICENSE.txt) for SceneZOI and genuine
GPL-compliant forks. Its [rights inventory](ANIMATION-RIGHTS.json) preserves
existing GPL grants and keeps third-party assets separate. Read the
[reuse guide](docs/animation-rights.md). The rest-pose placeholders in this
repository contain none of that motion and are outside those restrictions.

This repository has no repository-wide license. For your own mod, use assets
you made or have permission to distribute. The framework is GPL-licensed in
its own repository. The anatomy mesh is credited to
**Free Blender Model - The Vagrant by Ryan Reos** and remains subject to its
own license. See [credits](CREDITS.txt).

The original voices and sound effects are proprietary. Obtain a license from
their creators to redistribute them or reference the installed player pack
as a dependency. [Using HZoi resources through a dependency](https://github.com/acepleiades/SceneZOI/blob/main/docs/authoring.md#reuse-hzoi-resources-through-a-dependency)
