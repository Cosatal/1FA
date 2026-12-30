# Rivet, the 1FA mascot

A robot pig pilot in red and black, modelled and rendered in 3D with Blender (Cycles).

| File | What it is |
|---|---|
| `rivet-front.png`, `rivet-back.png` | Full-size renders (1000 px wide, transparent background) |
| `../../src/dashboard/public/mascot/rivet-*.webp` | The same, 800 px wide, for the dashboard |
| `rivet.py` | The Blender script that builds and renders Rivet |

## Rendering again

The script needs only Blender's Python module (`bpy`), no Blender install:

```bash
python3 -m venv bvenv && bvenv/bin/pip install bpy
bvenv/bin/python docs/mascot/rivet.py rivet-front.png 128 1000 front
bvenv/bin/python docs/mascot/rivet.py rivet-back.png 128 1000 back
```

Arguments: output file, samples (16 for a quick test), width in pixels, view (`front` or `back`).
The badge text uses `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf` (package `fonts-dejavu-core`).
