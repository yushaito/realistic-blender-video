# Realistic Blender Video
**Tell your AI agent what you want to see. It makes the film in Blender with you.**

An open skill that teaches AI agents how to make realistic, cinematic videos: planning, camera, physics, light, clouds, fire, colour, real sound and safe rendering. It works with any AI agent that can read files, run commands and look at images.

You do not need to know Blender, or how to explain film making. The process and the mistakes to avoid are already in here, learned on a real 31-second action film.

https://github.com/user-attachments/assets/1ba4e47f-2886-458d-bb49-a538b7503cc4

*The 6-second example in this repository, made with this skill. Turn the sound on. [Download the video](examples/desert-road/desert-road.mp4) · [How it was made](examples/desert-road/README.md)*

*Car: "[Car Concept](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept)" by Eric Chadwick / Darmstadt Graphics Group, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), changed. Sky, ground and plants: Poly Haven, CC0. Car sounds: Joseph Sardin, BigSoundBank, CC0. All credits: [CREDITS.md](examples/desert-road/CREDITS.md).*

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

## Useful links
The tools and sites we used while making films with this process. Licences can change and differ per file, so always open the page of the file you download.

| what | link | good for | licence |
|---|---|---|---|
| Software | [Blender](https://www.blender.org/download/) | building and rendering the scenes | free, open source |
| | [Python](https://www.python.org/downloads/) | running the scripts here | free, open source |
| | [Blender manual](https://docs.blender.org/manual/en/latest/) · [Python API](https://docs.blender.org/api/current/) | looking things up | free to read |
| Skies, ground, plants | [Poly Haven](https://polyhaven.com) | HDRI skies, textures, plants, rocks | CC0 |
| 3D models | [Sketchfab](https://sketchfab.com) | vehicles, characters, props (filter "downloadable") | differs per model |
| | [Khronos glTF samples](https://github.com/KhronosGroup/glTF-Sample-Assets) | the car in the example | differs per model |
| | [Project PLATEAU](https://www.mlit.go.jp/plateau/) | real Japanese cities in 3D | read the terms |
| People | [MPFB / MakeHuman](https://static.makehumancommunity.org/mpfb.html) | human bodies inside Blender | CC0 output |
| Clouds | [JangaFX free VDBs](https://jangafx.com/software/embergen/download/free-vdb-animations) | real 3D clouds | read the terms |
| Sounds | [BigSoundBank](https://bigsoundbank.com) | cars, everyday sounds | CC0 |
| | [Red Library, Internet Archive](https://archive.org/details/Red_Library_Explosions) | film explosions and impacts | CC0 |
| | [Freesound](https://freesound.org) | almost any sound (filter CC0) | differs per file |
| | [Wikimedia Commons](https://commons.wikimedia.org) | real recordings | differs per file |
| Music | [Incompetech](https://incompetech.com) | film music by Kevin MacLeod | CC BY, credit needed |

More places and how to judge a model: [assets-and-rights.md](references/assets-and-rights.md).

## Inside
`SKILL.md` the process · `references/` the know-how · `scripts/` the tools · `examples/demo` a small test film without downloads (about 4 minutes on a small Apple M6) · `examples/desert-road` a car on a road, with sound

Tested on macOS with Blender 5.3. Windows and Linux should work, but have not been tested yet: reports are welcome.

## Licence
MIT for everything in this repository. The car in the example video and picture is CC BY 4.0. Models, music and sounds you download have their own licences.
