# Several agents
Useful from about 6 shots on, and only if the user agrees (it uses much more of their limit).
- **Split by department, not by shot.** When each agent owned whole shots we got five different skies. Split: measuring, camera, movement, models and people, surfaces, light, clouds and air, effects, grade, sound. One lead merges and is the only one who shows work to the user.
- Order: shape (camera, movement, models) → user approves clay → look → grade → sound. The next group starts on locked work.
- Shared code goes into `P/departments/NN-name.py` with `apply(ctx)`; it runs for every shot after `scene.py`, in name order. Objects get a role (`ctx.tag(obj, "hero")`), others find them with `ctx.role("hero")`, never by name.
- Every agent works in its own copy and hands over only after a before/after sheet. One frame of every other shot must be unchanged.
- One GPU, one render at a time: `render.py` refuses a second one. While waiting, measure and plan.
- Every agent leaves a report: what changed, numbers before and after, what still looks wrong. "Done" without a picture does not count.
