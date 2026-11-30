# PackForge

A small, dependency-free Blender add-on for packaging designers. Generate editable boxes, bottles and jars, then place artwork with predictable UV coordinates.

Version 0.1.0 — initial MVP. Intended for Blender 4.2+; see TESTING.md for the versions actually tested. MIT licensed.

## Install

1. [Download packforge-0.1.0.zip](https://github.com/asif2353/PackForge/raw/refs/heads/main/dist/packforge-0.1.0.zip) (the add-on archive, not the full source archive).
2. In Blender, open Edit → Preferences → Add-ons → menu → Install from Disk. Select the ZIP and enable PackForge. If using a source checkout, zip the `packforge` directory, keeping `packforge/__init__.py` inside the ZIP.
3. In the 3D viewport, press N and open the PackForge tab. Use Object Mode.

## Create packaging

Click Create Box, Bottle or Jar. Immediately press F9 to choose dimensions and regenerate using Blender's Adjust Last Operation panel. Values are millimetres, independent of the scene's unit scale. Width means diameter for round packaging. Depth applies only to boxes. Height includes the cap. New packaging appears at the 3D cursor, standing on its base.

Round packaging has separate body, cap and label objects. The cap and label are parented to the body, so moving the body moves the assembly. The label is selected and active after creation. Round Segments controls smoothness. Label / Straight Body controls the sleeve height as a fraction of the straight body area. Its physical label size is shown in the sidebar when selected.

Objects are ordinary editable meshes. F9 is available only while creation remains the last operation; this release does not provide persistent parametric editing of existing objects. Undo works through Blender.

## Apply artwork

Select the label sleeve (or the box), click Load Label Image and choose a PNG, JPEG or TIFF. Switch the viewport to Material Preview to see it. Loading replaces the selected object's material slots. Images remain external files: use File → External Data → Pack Resources before sharing a .blend file.

For bottles and jars, UV U runs once around the circumference with a seam on +X; V runs from bottom to top. Artwork fills the square UV tile, so use an image whose width:height matches the displayed label dimensions to avoid distortion. The sleeve is an open, slightly offset surface intended for an opaque label. Transparency, partial-wrap labels and cap artwork are outside this MVP.

For boxes, select the box and export its UV guide. The six separate islands have equal physical scale, preserving artwork proportions. The islands are ordered left-to-right: Front (-Y), Right (+X), Back (+Y) in the lower row, then Left (-X), Top, Bottom in the upper row (SVG displays the upper row first). Add artwork inside each island in an image editor, hide the guide lines, export a square image and load it onto the box. This is a texture layout, not a folding carton dieline.

Export UV Guide writes a 2048 × 2048 SVG of the active mesh's UVs. It is a square coordinate guide, not a print-sized document. For a sleeve, use the sidebar dimensions to set physical artwork size. Body/cap UVs are basic cylindrical projection with overlapping end caps; use the separate sleeve for print artwork.

## Scope and limitations

- Closed box and closed exterior bottle/jar proxy meshes; separate closed caps and open label sleeves.
- No hollow interior, threads, carton flaps, wall thickness, liquid, bevels, manufacturing tolerances or print bleed.
- No production engineering or regulatory validation. Obtain converter specifications for production packaging.
- Extreme proportions are allowed for concept exploration and may look implausible.
- No network access, telemetry, paid services or additional Python packages.

## Development

Run `blender --background --factory-startup --python-exit-code 1 --python tests/smoke.py` from this repository. Tests create a separate example file; use a background Blender process, not your working scene. See CONTRIBUTING.md.

## Project status and OSS applications

This is a new project. No adoption, downloads, external contributors, merged contributions or community impact are claimed. Creating or publishing this project does not guarantee eligibility for Claude's OSS program. Any application must use verified facts and the program's current requirements. No application is submitted by this project.

## API reference

Mesh and per-corner UV handling follow Blender's official API: https://docs.blender.org/api/current/bpy.types.Mesh.html
