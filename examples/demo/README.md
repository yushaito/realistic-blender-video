# Demo: 40 frames, no downloads
```
python scripts/init_project.py my-demo --shots 24,16 --width 960 --height 540
cp -R examples/demo/shots/. my-demo/shots/
python scripts/render.py my-demo --mode clay
python scripts/render.py my-demo --mode preview --frames 12,32
python scripts/render.py my-demo --mode preview --frames all
python scripts/film.py my-demo renders/preview
```
A craft made of simple shapes over a sea of modelled clouds. It shows the tools and the light, not the limit of what you can reach: that needs a good model and real sky photos.
