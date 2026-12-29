# Realistic Blender Video
**Tell your AI agent what you want to see. It makes the film in Blender with you.**

An open skill that teaches AI agents how to make realistic, cinematic videos: planning, camera, physics, light, clouds, fire, colour, real sound and safe rendering. It works with any AI agent that can read files, run commands and look at images.

You do not need to know Blender, or how to explain film making. The process and the mistakes to avoid are already in here, learned on a real 31-second action film.

![Desert road frame](examples/desert-road/desert-road.jpg)
*One frame of the 6-second example in this repository. Car: "Car Concept" by Eric Chadwick / Darmstadt Graphics Group, CC BY 4.0, changed. Sky, ground and plants: Poly Haven, CC0. All credits: `examples/desert-road/CREDITS.md`.*

## Start
1. Install [Blender](https://www.blender.org/download/) (4.2 or newer) and Python 3.9 or newer.
2. Download this repository and run `pip install -r requirements.txt`.
3. Open your AI agent in the folder and say, for example:

> Read SKILL.md. I want a realistic 15-second video of an old truck driving through a desert storm.

If your agent supports skills, put this folder into its skills folder and simply ask for a video.

## What you do, what the AI does
| you | the AI |
|---|---|
| say what you want to see | plans the shots, finds real references |
| choose between models | builds scene, camera, movement, light |
| look at early versions and say what looks wrong | compares with real pictures and corrects |
| say yes before long renders | renders, grades, mixes sound, checks every frame |

## Be realistic about realistic
- It is not one click. Expect rounds: a good 10 seconds takes a day or two, a big action film weeks.
- The 3D model matters most. Free ones can be very good; look for them carefully.
- Vehicles, aircraft, space, landscapes and products work best. Close faces, acting and crowds are still hard. Forests, city streets, snow and water have no ready tools yet.
- A GPU or an Apple M-series chip helps a lot.
- Check licences. The skill keeps a credits list, but you are responsible for what you publish.

## Inside
`SKILL.md` the process · `references/` the know-how · `scripts/` the tools · `examples/demo` a small test film without downloads (about 4 minutes on a small Apple M6) · `examples/desert-road` a car on a road, with sound

Tested on macOS with Blender 5.3. Windows and Linux should work, but have not been tested yet: reports are welcome.

## Licence
MIT for everything in this repository. The car in the example picture is CC BY 4.0. Models, music and sounds you download have their own licences.
