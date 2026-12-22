# Scene tasks and completion effects

Use a task when a scene needs measurable progress, a cap for one role,
or an event another mod can use. HZoi uses
[SceneZOI’s shared Excitement definition](https://github.com/acepleiades/SceneZOI/blob/main/packs/scenezoi/tasks/excitement.json).
Use the same `excitement` ID in your scene to get the shared meter and the
`orgasm` completion event. Keep the rates, caps, and responses on the scene.
The standing handjob scene uses this `tasks` block.

```json
{
  "tasks": {
    "male": {"excitement": {"rate": 1, "cap_percent": 100}},
    "female": {"excitement": {"rate": 0.5, "cap_percent": 50}}
  }
}
```

## How SceneZOI resolves shared task IDs

SceneZOI checks for definitions in this order.

1. The current scene’s content pack, if it defines the task ID.
2. SceneZOI’s shared definition, if it has one.
3. The provider named by the scene in `task_providers`.
4. If no provider is named, the first pack ID alphabetically among the packs
   that define the task.

The pack ID is the internal identifier, independent of load order or the
mod that started the session. If the lookup reaches a named provider and it
is missing, the task is unavailable in that scene. When definitions disagree,
`scenezoi_runtime/mod_inventory.cfg` lists the providers and the fallback winner.

HZoi relies on step 2 for `excitement`. A second pack can still use its
own definition in its own scenes. At a scene change, SceneZOI keeps
each participant’s percentage and completion count and applies the
destination scene’s rules. [SceneZOI task provider rules](https://github.com/acepleiades/SceneZOI/blob/main/docs/scene-tasks.md#choose-which-definition-a-scene-uses)

## Set progress for the scene

The [standing handjob scene](../packs/hzoi/scenes/02_standing_hand_job.json)
lets the male role complete Excitement and caps the female role at 50%.
[Standing Rear](../packs/hzoi/scenes/04_standing_rear.json) lets both roles
reach 100%. The [queen-bed rubbing scene](../packs/hzoi/scenes/oare/queen/lying_rubbing_clitoris.json)
caps the male role at 33% and lets the female role reach 100%. An idle scene
omits the progression rule so accumulated progress can decay. Use an explicit
rate of zero to hold it.

## Attach effects to the scene

[Standing Rear](../packs/hzoi/scenes/04_standing_rear.json) combines three
effects using the same task.

- The male role’s `task_completion_sounds` uses an HZoi
  [sound set](../packs/hzoi.json) and plays from the pelvis. Every HZoi
  activity scene that uses this cue references that set.
- The female role’s selected voice set handles both her own response and
  her reaction to the male completion. The partner reaction has higher
  priority when they coincide. See [voice responses](voices.md#voice-responses).
- `movement_timing` identifies a one-second cycle with a peak at frame 30
  in a 60 fps animation. The male role’s `completion_responses` slows that
  motion for two cycles. His leg shake lasts six seconds and her independent
  shake lasts three seconds. Her completion can shake her legs without
  restarting the shared motion.

The [five positions under Female All Fours](authoring-walkthrough.md#share-tracks-across-two-bed-sizes)
use the same completion responses. Each ten-second loop has ten one-second
cycles. Count frames from the first sample at 60 fps and divide by 60
to get `peak_phase`. The peaks fall 29 frames into the cycle for Rear Sex,
28 for Lowered Torso, 33 for Rear Sex Squatting, 30 for Prone Sex and 27
for Pulling Arms. Keep the same phase on both bed sizes.

Compare the three [shower activities](authoring-walkthrough.md#support-direct-entry-into-a-shower-scene).
All three use one cycle per second with a peak halfway through the cycle.
Shower Handjob and Shower Fellatio cap the female role at 50%.
Shower Rear allows both roles to reach 100%. The same timing can support
different task rules.

The task resets and publishes its completion event independently of the
presentation. Putting effects on each scene lets other packs share the
meter without inheriting HZoi effects. Use a different task ID if a pack
needs to change what the shared task means.
[SceneZOI task schema](https://github.com/acepleiades/SceneZOI/blob/main/docs/scene-tasks.md)

## Route a completion to a one-shot

The [standing solo loop](../packs/hzoi/scenes/solo/solo_standing_masturbation.json)
uses `task_completion_routes` on the female role's Excitement task. Its
[one-shot scene](../packs/hzoi/scenes/solo/solo_standing_masturbation_climax.json)
plays for five seconds and uses `destination` to return to the same loop.
The second variation shares the one-shot track with its own return destination.
Both loops build one point per game second by default. Their
`during_transition: true` setting lets the leg shake continue into the
one-shot while task progress and decay are paused.
Compare the [second loop](../packs/hzoi/scenes/solo/solo_standing_masturbation_variation.json)
with [its return route](../packs/hzoi/scenes/solo/solo_standing_masturbation_variation_climax.json).

## Use the completion in a gameplay add-on

The task event says that a participant reached the goal. Read the current
action and its actor and target to decide what the completion means.
SceneZOI Pregnancy checks for a directed vaginal action and the wearer's
committed Barrier Protection state at that completion. HZoi Gameplay uses
the same shared task to track goals and award encounter outcomes.
[Pregnancy event requirements](https://github.com/acepleiades/SceneZOI-Pregnancy#which-events-can-start-a-pregnancy) ·
[HZoi Gameplay outcome handling](https://github.com/acepleiades/HZoi-Gameplay/blob/main/docs/autonomous-scene-start.md#read-what-actually-happened)
