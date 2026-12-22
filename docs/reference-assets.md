# Working with the reference assets

For JSON examples, start with the [pack manifest](../packs/hzoi.json) and the
[scene files](../packs/hzoi/scenes/). You can build a new pack using your own
assets with [SceneZOI's authoring tools](https://github.com/acepleiades/SceneZOI/blob/main/docs/authoring.md).

## Build and test the example

Clone [SceneZOI](https://github.com/acepleiades/SceneZOI) next to this
checkout, or provide its path with `--framework`. Use **SceneZOI 1.15.0 or
newer** for HZoi Reference 1.9.0. Check the build output for missing
actions or tags. SceneZOI skips unrecognized entries, so a scene can load
even if a [hand contact](animations.md#hand-placement) is missing.
On Windows, run the following commands from HZoi Reference.

```powershell
python tools/check_reference.py
python tools/build.py --framework "../SceneZOI"
```

The first command checks the included rest-pose animation packages against
their native validation report and verifies every audio sample is silent.
The build stages the pack JSON under the ModKit overlay by default.
For a separate build, point `--project` at a copy of the overlay that
includes its `Meta` folder. An empty directory lacks the version metadata
needed to create a fresh patch. Neither command needs native imports.

### Run the reference checks

Use the same SceneZOI checkout for the build and the tests. Replace both
example paths with your own.

```powershell
python tools/test.py --framework "../SceneZOI" --modkit-root "../inZOIModKit"
```

This runs the silence checks, framework regressions, and reference catalog,
scene, voice, and completion-effect checks using ModKit's Lua library. Use
your own media or the player pack to verify animation contact and sound in
game; this reference has no original motion or recordings. Check optional
tracks with and without their separate library installed. The older
full-session fixture is in `tests/legacy/` for historical comparison.

If Git on Windows reports a filename is too long, clone into a shorter path.
Git for Windows also supports
`git -c core.longpaths=true clone <URL>`.

## Native audio import

Use a separate ModKit-registered project for this example. The native package ID
is `HZoi_660649D8`, the same ID used by the player and production projects.
Do not install the reference over the player pack.

The [ModKit overlay](../modkit/HZoi_660649D8/) includes 83 rest-pose animation
placeholders and 9 supporting native assets. Importing the 702 silent WAVs
brings the working project to the 794 assets listed in the
[asset inventory](../asset-inventory.json).
See the [animation inventory](animations.md) for clip timing.

The command examples below assume a separate ModKit installation in
`../inZOIModKit` and an existing `../Reports` directory. Adjust both paths
for your project. To regenerate the animation placeholders as well, run
the [animation step](#regenerate-the-animation-placeholders) before importing
audio. The generator requires a project without a `Content/Audio` directory.

1. Copy the overlay's `Content` and `SourceAssets` into the separate working
   project. Preserve the asset paths so the supplied JSON can find them.
2. Start with no `Content/Audio` folder in that working project. The importer
   verifies the WAV buffers and requires fresh SoundWaves to keep recoverable
   copies of the original audio out of the reference.
3. Set the project and report paths below and run the commandlet. It recreates
   the SoundWave paths using PCM audio and maximum sample-rate quality.

```powershell
$modkitRoot = (Resolve-Path "../inZOIModKit").Path
$referenceRoot = (Get-Location).Path
$env:SCENEZOI_MOD_PROJECT = "$modkitRoot/inZOIModKit/Mods/HZoi_660649D8"
$env:SCENEZOI_AUDIO_REPORT = Join-Path (Resolve-Path "../Reports").Path "silent-audio.json"

& "$modkitRoot/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" `
  "$modkitRoot/inZOIModKit/inZOIModKit.uproject" `
  -run=pythonscript "-script=$referenceRoot/tools/import_audio.py" -unattended -nop4
```

Keep generated `Content/Audio` local. The checked-in
[audio inventory](../audio-inventory.json) records timing, formats, object paths
and hashes for the silent sources. Run the safety check on the source checkout
before sharing it. For a new pack with its own anatomy attachment, use the
[standalone authoring kit](standalone-anatomy.md).

## Regenerate the animation placeholders

The included AnimSequences are newly generated assets. Their skeleton,
frame rate and duration match the original HZoi tracks, but they have no
bone motion, curves or notifies. Do not copy production animation packages
and erase their visible tracks: old animation data or import metadata may
remain in the package.

Use a separate ModKit project registered as `HZoi_660649D8`, with the
supporting attachment skeleton available at its original path. For a fresh
build, start without a `Content/Animations` folder. For an update, you can
reuse the verified placeholders from this checkout and generate only the
missing clips. Keep `Content/Audio` out of the project during this step.
Never point this command at the production project or the installed player pack.

```powershell
$modkitRoot = (Resolve-Path "../inZOIModKit").Path
$referenceRoot = (Get-Location).Path
$env:HZOI_REFERENCE_PROJECT = "$modkitRoot/inZOIModKit/Mods/HZoi_660649D8"
$env:HZOI_REFERENCE_ANIMATION_REPORT = Join-Path (Resolve-Path "../Reports").Path "animation-placeholder-validation.json"

& "$modkitRoot/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" `
  "$modkitRoot/inZOIModKit/inZOIModKit.uproject" `
  -run=pythonscript "-script=$referenceRoot/tools/generate_animation_placeholders.py" -unattended -nop4
```

The generator reads [the placeholder manifest](../animation-placeholders.json),
creates fresh AnimSequences, and verifies their skeletons, timing and empty
animation data. It refuses existing motion assets; an already-generated
placeholder is reused only after its marker, timing and empty data are verified. The old
`tools/import_animations.py` entry point uses this same generator; it does
not import production FBX files.

When updating this reference, copy only the newly generated animation
packages and their successful validation report into the checkout, update
`reference-assets.json` to the verified hashes, then run
`python tools/check_reference.py`. Keep the 9 supporting asset hashes
unchanged unless you intentionally update one of those assets. Never copy
FBX, Maya or Blender production sources, original animation packages,
original SoundWaves, or backup archives into this repository or its history.
