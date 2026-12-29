# Rendering and delivery

## Before the long render
1. The user has approved the preview film WITH sound. Rendering takes hours; opinions come first.
2. Render the hardest frame of every shot at final settings (`--mode final --frames 212 --shots 4 --out timing`) and multiply. The first frame of a batch is slower. Tell the user separately: time to build, time to render.
3. Samples: denoising makes 64-128 enough for most shots; 256-512 for dark interiors, clouds in front of the camera and fine detail. Set `"samples"` per shot in `project.json`. Very low values (about 12) can survive in soft cloud shots but check hair-thin lines, dark noise and flicker.
4. Set `batch` per shot (30-60 frames). Fresh starts free memory.
5. Disk space for frames, power plugged in, sleep off (macOS: `caffeinate -ims`; Windows: power settings), no other GPU work.

## Running
Start in the background and look at `renders/progress.log`. Stop cleanly with a file named `STOP` in the project. After a crash or power cut: `check_frames.py P renders/final` decodes every frame completely; delete only frames it calls damaged; run the same render command again. Never re-render good frames.
Batches must match each other: seeds are fixed, but simulations and cloth must come from ONE cache baked before the render. If the first frame of a batch looks different from the last of the one before, that is the reason.
Cloud render: make a folder that needs nothing from your disk, test it from another place, and get the user's OK for service, price and upload. Never upload on your own.

## After
1. `check_frames.py P renders/final --against renders/preview`: nothing missing, no jumps; frames with a large difference deserve a look.
2. `grade.py apply P final final`, `film.py P graded/final --audio sound/mix.wav`. `film.py` uses the Standard view transform on purpose: any other changes the finished colours again.
3. Look at three frames per shot on a labelled sheet and at 100 % crops of low-sample shots.
4. Hand over: film, where it is, what is not perfect, credits text. Uploading is the user's decision.

Honest expectation: our 31-second film with 14 shots took about two weeks of sessions, most of it for people and clouds, and about 5.5 hours of final render on a small Apple M6. A 10-second film with one good model can be done in a day or two.
