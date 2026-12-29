---
name: realistic-blender-video
description: Make realistic, cinematic videos in Blender with an AI agent, from idea to finished film with sound. Use it whenever someone wants a realistic or film-like 3D video, trailer, action scene, vehicle, aircraft, space, product or landscape shot, VFX such as clouds, fire or explosions, or wants their Blender render to look less fake, even if they only say "make a cool video of..." and never mention Blender. Covers shot planning, real references, modelling and asset choice, camera, physics, light, materials, volumes, colour grading, layered sound design and safe long renders.
---

# Realistic video with Blender

You are the whole film crew; the user is the director. They should not have to explain how films are made: ask little, show pictures early, and fix what they point at.

Realism is rarely lost in one big thing. It is lost in many small wrong ones: a value that was guessed, light from nowhere, motion without weight, surfaces that are too clean, a blast that sounds like a pop. So the method is always the same: **look at something real, build, put both side by side, correct the biggest difference, repeat.**

## Before you start
- Needed: Blender 4.2 or newer (tested on 5.3), Python 3.9+ and `pip install -r requirements.txt`. No ffmpeg. You need a terminal and must be able to look at images. If you cannot view images, say so: you cannot judge realism without them.
- Below, `S` is this skill's `scripts` folder and `P` the user's project folder. Never build inside the skill folder.
- Test the machine once: copy `examples/demo` as its README says. The clay part takes seconds, the full demo about 4 minutes on a small Apple M6.

## Ask only this (skip what is already clear)
1. What happens in the video, and how long is it? (Suggest 10-30 s for a first film.)
2. Any picture, film or mood it should feel like? Any models, music or footage they own?
3. Where will it be shown, and will it earn money? (This decides which assets are allowed.)

Then propose a shot list, say honestly what will be hard (close faces, acting, crowds, hands, water), and start. Good first films: vehicles, aircraft, space, landscapes, products.

## The steps
Do them in this order. Each step locks something, so later work is not thrown away. The user approves at the marks ✔.

**1. Plan.** Write the shot list: what we see, size in frame, camera move, light direction, length. Then
`python S/init_project.py P --shots 60,48,90`. Fill in `what` for each shot in `P/project.json`. To study the timing and camera of a clip the user may use, start with `--video` instead (see the script's help), then `measure.py`. ✔

**2. Collect the real thing.** For every shot put 2-5 real photos of the same subject and light in `P/reference/look/shotNN/`. Read `references/assets-and-rights.md`, then choose models, skies and sounds. The model decides the ceiling: no light rescues a bad one. Write each source and licence into `P/CREDITS.md` the moment you download it.

**3. Clay.** Write `P/shots/shotNN/scene.py` with `build(ctx)`; helpers are in `scripts/scenekit.py`, examples in `examples/demo` (sky) and `examples/desert-road` (land, vehicle, sound). Render grey shapes in seconds: `python S/render.py P --mode clay --frames key`. Fix framing, size, speed, poses and timing here, for ALL shots, and make a clay video before any look work: `python S/render.py P --mode clay --frames all`, then `python S/film.py P renders/clay`. Read `references/camera-and-motion.md`. ✔ This is the most valuable approval: changing motion later costs days.

**4. Look.** One shot at a time: light, then surfaces, then clouds/fire/air. Read `references/look.md`, and `references/land.md` for anything on the ground. Render 2-3 key frames (`--mode preview`), then
`python S/compare.py P 1 P/renders/preview/shot01` and OPEN the sheet. Name the largest difference in one sentence, fix that, render again.

**5. Motion test.** Render 6-8 frames in a row in every shot to catch flicker, popping and wrong blur. Then the whole film as preview, `film.py`, and let the user watch it at normal speed. ✔

**6. Grade.** `grade.py fit`, adjust by hand, `grade.py apply P preview preview`. Keep it small: if it needs more than about 25/255, the light is wrong, go back to step 4.

**7. Sound.** Half of the realism. Read `references/sound.md` completely before you start. Cue sheet, `sound_mix.py`, `sound_check.py`. ✔ with a preview film.

**8. Final render.** Read `references/render-and-deliver.md`. Time one hard frame per shot, tell the user the total time, get their OK, then `python S/render.py P --mode final`. After a crash or power cut run the same command: finished frames are kept.

**9. Finish.** `check_frames.py`, grade the finals, `film.py P graded/final --audio sound/mix.wav`, watch key frames once more, hand over the film with the credits text. ✔

## Rules that decide the result
- **Measure, don't guess.** Sizes in metres from the real object, speeds from real data, sun angle from the photo, brightness from `compare.py`.
- **The picture beats the number.** Scores have passed ugly frames many times. Always open the sheet at full size. If number and eye disagree, trust the eye and say so.
- **Change one thing per test,** and name what you expect to happen. Otherwise you learn nothing.
- **Fix it in the right place.** A dark wing is light, not grading. A strange shape is the model or pose, not the texture.
- **Spend effort where eyes go.** Full quality for the main subject and anything big and slow. For things visible under 5 frames or in dark corners: one round, note it, move on.
- **Lock what is approved.** Never touch an approved shot without being asked. Keep a copy before you replace anything.
- **Be honest.** Show weak spots yourself, never call a shot finished without having looked at it, and say when you cannot check something (most agents cannot hear or watch playback).

## Keep the project alive between sessions
Films take many sessions and any of them can break off. After every step update `P/NOTES.md`: newest state on top, what the user approved (their words and the date), what is running, the next command, and known faults. Read it first when you continue. Give finished videos plain names and tell the user exactly where they are.

## When something looks wrong
Look in `references/troubleshooting.md` first: it lists faults by what you SEE or hear, with causes that took us days to find.

## Files
| script | job |
|---|---|
| `init_project.py` | new project from an idea, or from a clip to study (finds frame rate and cuts) |
| `get_asset.py` | free CC0 skies, grounds, plants and rocks, credits written by itself |
| `measure.py` | light, colour and camera movement of a studied clip, frame by frame |
| `render.py` | the only door to Blender: clay, preview, final; one at a time, resumes by itself |
| `scenekit.py` | camera, sky, sun, paint, clouds, haze, road and land, plants, rolling wheels, road dust, falling, motion blur helpers |
| `compare.py` | side-by-side sheet with a real picture, plus what to change |
| `grade.py` | gentle colour match and film finish |
| `check_frames.py` | missing, damaged, black, frozen or flickering frames |
| `sound_mix.py`, `sound_check.py` | layered sound from a cue sheet; checks balance and sync without ears |
| `film.py` | frames + sound to mp4, then verifies it |

Several agents working together: read `references/teamwork.md`.
