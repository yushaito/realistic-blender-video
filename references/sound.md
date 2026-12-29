# Sound
You probably cannot hear. Then say that openly, work with real recordings, measure, and let the user listen on headphones AND a phone.

## Real recordings, in layers
Synthesized blasts sound like a small pop. In our film they had 96-98 % of their energy below 150 Hz: on a phone nearly nothing was left, and the music was louder. The user heard "something small". Real recordings have their body at 80-1200 Hz.

One big explosion = 6-8 layers starting on the same frame:
| layer | gives | how |
|---|---|---|
| crack | size and closeness | synth "crack", 10-30 ms |
| punch | the hit | one dry close recording |
| body x 2-3 | weight, width | different real explosions, `wide`, rate 0.75-0.95 |
| sub | chest pressure | synth "sub", 75 → 30 Hz |
| tearing metal, glass, debris | WHAT blew up | recordings, 50-300 ms later |
| fire roar | the after-life | recording, long fade |
| echo | the open air | bus "echo" 0.1-0.2 |
Shape: hit hard for 0.1 s, fall 5 dB in 0.35 s, then a long tail. A flat wall of noise for two seconds has no power; look at the waveform.
Weapon: crack + real gun or cannon + back-blast + projectile whoosh that travels (`pan_to`) + hit at the target.
Vehicles: real recordings, louder as they come, pitch falling as they pass. Keep wind, cloth, breathing and small clicks: quiet detail makes loud moments big.

## Put it on the frame
Open the frames round every hit and note the first frame where the flash or contact is visible. Use `frame` in the cue sheet. Recordings have a quiet start: `align` puts the energy on the picture. Every new cut to a bigger view of the same blast gets its own hit. Far events may come late on purpose, but then clearly (sound needs 3 s per km); 0.2 s late just feels broken.

## Music and effects
There is no official ratio. What works:
- Decide per moment who leads. Action: effects about 5-7 dB above music. Quiet or inside shots: music leads a little.
- One loudest moment in the whole film. Turn others down instead of turning it up.
- Take the music away 0.1-0.2 s before the big hit, keep it out during the hit, bring it back under the tail. Near silence makes the hit big.
- Let music make room by frequency band (`duck`) rather than pumping up and down as a whole.
- Choose the start point in the song so that its change falls on a cut.
- Online: about -14 LUFS, peak -1 dB.

## Check
`python S/sound_check.py P --at 624,643`
- above 150 Hz: effects should lead clearly at every hit; that is what phones play;
- the steepest rise within 40 ms of the picture;
- the hit 12-20 dB above what came right before.
Then draw waveform or spectrogram and look: clear steps at the hits, falling tails, no wall.

Sources: `assets-and-rights.md`.
