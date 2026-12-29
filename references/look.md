# Look: light, surfaces, clouds, fire, air, grade

Order matters: **light → surfaces → volumes → grade.** Judging a material in wrong light makes you fix the wrong thing. Judge raw renders, before any grade.

## Light
- Start from the photo: where is the sun, how hard are the shadow edges, how bright is the shadow side compared with the lit side, what colour is each? Copy these four before adding anything.
- A real sky photo (HDRI, for example from Poly Haven, CC0) beats every gradient. Turn it so that its sun and your sun light agree.
- One strong source with a reason. Then fill from sky and ground, usually weaker than you think. Add a rim light only if something in the scene could cause it.
- Small lamps close to a subject look like a studio. Outdoors use a sun (angle 0.53 degrees; larger under haze).
- Give the bright and dark sides different colours (warm sun, blue shadow). Real blacks are slightly lifted and tinted, rarely 0.
- Lamps meant for one object: use light linking, so they do not leak onto everything.
- Contact: every object standing on or passing near another needs its shadow and its bounce light. A missing contact shadow makes things float.

## Surfaces
- Nothing is evenly clean, sharp or flat. Vary ROUGHNESS first (fingerprints, streaks, dust), then colour a little, then tiny bumps. `K.paint` is a start.
- Wear goes where hands, wind and water go: edges, leading edges, around hinges, below openings. Random dirt looks random.
- Bevel edges; a perfectly sharp edge never catches light. Panel lines, screws and seams give scale. Check their size in millimetres.
- Speckles at 640 px can be a preview effect. Before you hunt it, render that frame once at full size.

## Clouds
- **Shape first, noise last.** Pile up spheres in three sizes (big body, half-size lobes, small buds) for the cauliflower form, flat underside, then tear the edges with small noise. Noise alone gives cotton wool. `K.cloud` does this; `K.cloud_copy` fills a sky cheaply.
- Volume bounces: about 2 = dark, dramatic; 4-8 = natural; 20 = bright, fluffy, slow. Low sun from the side shows form; light from behind the camera flattens it.
- Clouds need depth in layers: near wisps passing the lens, middle clouds with form, a far pale bank, and haze between them. When the camera moves, layers must slide against each other.
- Far, still clouds can be baked once to cards. A flat card seen from the side or in a turning shot gives itself away.
- Thin passing mist is a volume or a soft card with a noise edge. Never put the camera inside a dense cloud unless the shot wants a white-out.

## Fire, smoke, explosions
- Use real simulations: free VDB sequences, or Blender's gas solver (resolution 64 to test, 128-256 final). Glowing balls never look like fire.
- Time line: white flash 1-3 frames that lights EVERYTHING nearby → orange fire broken by dark smoke veins → fire dies in 0.5-1.5 s → dark smoke that rises, slows and thins. Fire that stays bright too long looks small.
- Several overlapping blasts of different size and start (2-8 frames apart), turned differently, read as one big ragged explosion. One round ball looks like a toy.
- Add in this order: burning pieces with smoke trails, dark debris in many sizes, sparks (streaks through motion blur, thin, falling), heat glow on nearby surfaces, camera shake 1-3 frames later.
- Engines: the fire comes from INSIDE the nozzle and shoots out. A lit disc in front of it looks glued on.

## Air
Haze is the cheapest scale there is: far things are paler, bluer and lower in contrast. Start `K.haze` very thin; compare the contrast of near and far with the photo.

## Motion blur and lens
- Real shutters blur. 180 degrees (0.5) is normal film, action is often shot shorter (0.05-0.2). `params.json` {"shutter": 0.1}. Put fast objects in `ctx.hero` so the blur follows the true path.
- Depth of field needs real scale. Big landscapes and aircraft far away are entirely sharp; blur there makes them look like miniatures.

## Grade (last 10 %)
Vignette, soft curve, tint of shadows and lights, faint bloom on true highlights, 0.4-0.7 px softness, very light grain. Real footage is softer than a render. Keep highlights of fire and sun from turning into flat white areas. Interpolate changes over a shot; never step.
Post work with masks leaves bright outlines round objects: apply it only well inside the mask, or fix it in the scene.
