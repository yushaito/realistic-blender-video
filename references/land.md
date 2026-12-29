# Land: roads, ground, plants, vehicles, dust

Tested on one film: a car on a desert road at sunset. City streets, forests, snow and water have no ready tools yet; use the same method and tell the user it is new ground.

## Order that worked
1. **Sky photo first.** `get_asset.py --find "sunset road" --type hdris`, then look at the pictures. Choose one taken in the kind of place you build: its far hills and its light then fit your ground for free. Take 8k or more when a lens over 80 mm looks at it, or the hills turn into pixels.
2. **Know where the light comes from.** `K.hdri_sun(file)` finds the sun, `K.hdri_dir(u, v, turn)` gives directions. Turn the sky until the sun stands BEHIND or beside the subject. Low light from behind makes dust glow, edges shine and shadows run towards the camera; light from behind the camera makes everything flat.
3. **Ground and road:** `K.road_land(...)` returns the surface and a height function `H(x, y)`. Put everything on the ground with `H`.
4. **Plants and stones:** `K.sources` once, then `K.scatter` with `K.clumps`. Several kinds, many sizes, groups with bare ground between them; small twigs and pebbles close to the camera do more than another hundred bushes far away.
5. **Leaves need light through them** (`leaf=.4`). Without it, plants against the sun are black.
6. **Vehicle, dust,** then the camera moves of your shots.

## Vehicles
- Never animate an imported object itself: it often carries a hidden rotation, and the first key wipes it out (our car stood on its tail). Put empties above it: `Car` (path) → `Ride` (small bounce) → model. Wheels hang on `Car`, not on `Ride`.
- `K.wheel` makes wheels roll at exactly the driven distance and straightens steered ones. Brake calipers must not turn.
- **Measure the tyre contact:** lowest tyre point minus road height, for all four wheels. Roads are arched, so tilt the car with them. Aim for 0 to 5 mm into the road.
- Bounce: 1-2 cm and under half a degree, faster and smaller on good roads.
- Real cars are dusty near the ground: `K.dusty`. Nobody at the wheel? Tint the glass, or the empty seat is seen at once.
- Remove brand logos and number plates.

## Dust
`K.dust_trail` is born behind the wheels, slows, grows and rises. Start it 3 seconds before the first picture. Thin is better than thick: things behind it should still be visible. Clean asphalt makes little dust, sandy edges a lot.

## Camera ideas for vehicles
- Long lens, low, at the roadside: the car hangs in the heat and grows slowly.
- Beside the front wheel at the same speed, slowly drifting: ground and background race, the car stays sharp.
- Standing still while it passes: turn after it slightly late (about one frame). More than that cuts off the nose.
- Shutter .35 at 24 pictures per second keeps the car readable and the ground fast.

## Sound for vehicles
Engine (a real acceleration, pitch by `rate`), tyres and wind as a bed, one real pass-by placed so that its loudest moment is the moment of passing, quiet air outside. Change the mix with every cut: far and thin, close and full, silence before the pass. Slow sounds use `--pass` in `sound_check.py`, not `--at`.

## People on land
No ready tool. Read `camera-and-motion.md`; keep them far away, turned away or as silhouettes, and say honestly that close people are the weakest part.
