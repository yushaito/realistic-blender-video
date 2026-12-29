# Camera and motion (clay stage)

## Camera
- Pick a real lens and keep it: 24 mm = big, fast, close; 35-50 mm = natural; 85-200 mm = far away, heavy, compressed. Distance and lens together set the scale: a real plane filmed from the ground is far away on a long lens, never close on a wide one.
- The camera is a person or a machine. It starts late, overshoots a little, corrects. Keep the subject slightly off centre and let it drift; perfect tracking looks like a game.
- Shake: smooth rotation noise, 0.05-0.2 degrees on long lenses, more only when something shakes it. `K.shake`. Never random jumps per frame.
- One idea per shot. Average 1.5-2.5 s in action, 3-5 s for the big moments; long shots need the best animation.
- Lens shift changes where points land. If you project points by hand, include it.

## Weight and speed
- Work in metres, kilograms and seconds. Look up real sizes and speeds and write them into the scene script.
- Falling: `K.fall` (gravity plus air drag), not a hand-made curve. A person falls belly-down at most at about 55 m/s.
- Aircraft bank BEFORE they turn, and the nose follows the flight path. Heavy things turn slowly: watch degrees per frame. Big jumps between frames and a nose that swings left and right make a real jet look like a toy. Give every object one smooth flight (few keys, or one fitted curve). Never fit every frame on its own.
- Check for it with numbers: angle change per frame, and how often the direction reverses. A smooth move reverses 0-2 times per shot.
- Explosions: fast in the first 3-5 frames, then hard braking by the air, then slow rise. Debris keeps the speed of the thing it came from.

## People
The hardest part. Be honest with the user about it.
- Keep people small, turned away, in helmets, in shadow or motion-blurred if the story allows it.
- A suit needs a body inside. Empty sleeves, open trouser legs and gaps at the neck are seen at once. Use a complete human (for example MakeHuman/MPFB, CC0) and let the cloth follow it; close collars so that no camera can look inside.
- Use motion capture (free libraries, or video-to-motion from a clip the user filmed of themselves) and then correct it. Hand-keyed bodies look like dolls.
- Order: hips path, then chest, head, feet and hands contacts, then fingers. Lock contacts in 3D: a hand holds the EDGE of a thing, not the air in front of it, and nothing goes more than 1 cm into something else.
- Head and body never move as one block. Recoil, landing and grabbing travel through the body over several frames.

## What clay proves
Framing, position, size, pose, timing. It proves nothing about light, clouds, fire or blur: make no claim about those from it.
Look at 8 frames spread over every shot including first and last, then at the video. Ask the user to say "what looks wrong", not "is it OK".
