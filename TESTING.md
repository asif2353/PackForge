# Validation

Executed on Windows using Blender **5.2.2 LTS** in a separate background process with factory startup settings.

`tests/smoke.py`: **100 checks passed**. Covers box, bottle and jar creation at scene scale lengths 1 and 0.01; physical width and total height; nondegenerate faces; closed manifold body/cap topology and expected sleeve boundary edges; positive signed volumes; finite in-range UVs; SVG parsing; image material creation; invalid dimension rejection; register/unregister/register cycle.

Compatibility target: Blender 4.2 and later. Versions other than 5.2.2 have not been tested. Automated operator checks do not replace interactive user testing of file dialogs, Undo, F9 or all possible dimension combinations.

`tests/archive.py` additionally checks import from the distributable ZIP, included license, registration, shape creation and round segment limits (12 and 256) at narrow/tall proportions and maximum label fraction. This caught and fixed a single-precision rounding issue at the label fraction upper limit.

`tests/demo.py` creates `examples/packforge-examples.blend` and a rendered preview. Example colors and box bevel are scene styling, not default generator features.

Reproduce from the repository root:

```sh
blender --background --factory-startup --python-exit-code 1 --python tests/smoke.py
blender --background --factory-startup --python-exit-code 1 --python tests/demo.py
```
