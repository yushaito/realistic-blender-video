# Desert road: 6 seconds, three cameras, with sound
```
python scripts/init_project.py my-road --shots 48,48,48 --fps 24
cp -R examples/desert-road/. my-road/
python scripts/get_asset.py my-road goegap_road --res 8k
python scripts/get_asset.py my-road asphalt_02 gravelly_sand --res 2k
python scripts/get_asset.py my-road searsia_burchellii searsia_lucida othonna_cerarioides dry_branches_medium_01 namaqualand_boulder_02 namaqualand_boulder_03 quiver_tree_01 quiver_tree_02 --res 1k
```
Save by hand: `CarConcept.glb` (link in CREDITS.md) as `my-road/assets/car/car.glb`, and from bigsoundbank.com the sounds 0600 as `assets/sound/acceleration.wav`, 2989 and 3099 as `assets/sound/<number>.flac`. Then:
```
python scripts/render.py my-road --mode clay --frames all
python scripts/render.py my-road --mode final --width 1280 --samples 64
python scripts/grade.py apply my-road final final
python scripts/sound_mix.py my-road
python scripts/film.py my-road graded/final --audio sound/mix.wav
```
About 25-30 minutes of rendering on a small Apple M6. The windows are tinted because nobody sits inside.
