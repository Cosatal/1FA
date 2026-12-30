# Rivet, the 1FA mascot

A robot pig pilot in red and black, modelled and rendered in 3D with Blender (Cycles).

| File | What it is |
|---|---|
| `rivet-front.png`, `rivet-back.png` | Full-size renders, waving pose (1000 px wide, transparent background) |
| `rivet-fly.png` | Flying pose, for the top of the dashboard home |
| `rivet-peek.png` | Hands on a ledge, for peeking over a frame (the page crops it at the hands) |
| `../../src/dashboard/public/mascot/rivet-*.webp` | The same, 800 px wide, for the dashboard |
| `rivet.py` | The Blender script that builds and renders Rivet |

## Rendering again

The script needs only Blender's Python module (`bpy`), no Blender install:

```bash
python3 -m venv bvenv && bvenv/bin/pip install bpy
bvenv/bin/python docs/mascot/rivet.py rivet-front.png 128 1000 front
bvenv/bin/python docs/mascot/rivet.py rivet-back.png 128 1000 back
bvenv/bin/python docs/mascot/rivet.py rivet-fly.png 96 1000 front fly
bvenv/bin/python docs/mascot/rivet.py rivet-peek.png 96 1000 front peek
```

Arguments: output file, samples (16 for a quick test), width in pixels, view (`front` or `back`), pose (`wave`, `fly` or `peek`).
The badge text uses `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf` (package `fonts-dejavu-core`).
