# Troubleshooting: what you see → what it was

| you see or hear | usual cause and fix |
|---|---|
| looks like a game or toy | wrong scale, too wide lens, perfect tracking, no haze, too clean, motion too fast. Check size in metres first |
| looks like a miniature | depth of field too strong for the distance; blur off |
| fast objects smear, double or vanish | parents and constraints blended wrongly inside the shutter. Put them in `ctx.hero` (re-keyed at shutter open, middle, close) |
| only the first or last frame of a shot is smeared | curved keys brake at the ends, so camera and object drift apart during the exposure. Use `K.key`, or `K.straight(obj)` after your own keys, and key one frame beyond both ends |
| object wobbles or swings its nose | every frame fitted alone. One smooth curve per object; count direction reversals |
| person looks like a doll | no body in the suit, head and chest move as one, no weight shift. See camera-and-motion |
| imported model lies on its side or stands on end | its own rotation was overwritten; animate an empty above it |
| plants are black | no light through the leaves (`leaf=.4` in `K.sources`) |
| far hills are blocky | sky photo too small for the lens; take 8k or 16k |
| object floats | no contact shadow or bounce light; its light comes from another side than the scene's |
| bright outline round an object | grading through a mask that is as large as the object; use a smaller core |
| cloud like cotton wool | noise only; model spheres in three sizes |
| cloud like grey fog | too many bounces, light from behind the camera, or the camera is inside it |
| cloud with a straight edge | volume box or card ends in view; enlarge it |
| explosion like orange balls | no dark veins, one centre only, no flash light on the surroundings |
| flicker between frames | changing seed, simulation not baked, low samples. Render 8 frames in a row |
| first frame of a batch is different | something is computed from the first rendered frame (cloth fit, particles). Always start at the same fixed frame or bake |
| film darker or greyer than the frames | view transform applied twice; encode with Standard |
| a fix shows no effect | you render another copy than the one you edit, or old output. Use a new `--out` folder and read the log |
| good score, bad picture | wrong mask or averages over a changing shot. Trust the eye, fit per frame |
| grade looked fine, now it is wrong | it was fitted before the light changed. Fit again last |
| Blender says finished but frames are missing | error in the script; the log in `renders/logs` has the reason |
| Blender 5: `action.fcurves` missing | use `action.layers[].strips[].channelbags[].fcurves` |
| green specks in mirrored smoke | negative scale on volumes; rotate instead |
| explosion sounds small | almost only bass, music louder above 150 Hz, late, or no silence before it. See sound |
| music fights the engines | both live at 200-2000 Hz; let the music duck there, or choose another song |

## When you are stuck
After two failed tries on the same fault, stop turning values. Render the parts alone (only light, only cloud, flat grey material) and find out which one causes it. Ask what the real thing does there. If a method cannot give the look, change the method, not the numbers.
