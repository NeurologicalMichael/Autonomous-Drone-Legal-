# Rebuilding this mechanical revision

The delivered STEP, STLs, Blender scene and offline HTML viewer are already
built. No tool installation is needed to use the HTML viewer in a modern browser.

Source build environment used Python3.12 with OCP7.7.2, numpy, trimesh, scipy,
requests and PyMuPDF; Blender5.2.2LTS; optional PrusaSlicer2.8.1; and the pinned
Three/esbuild distributions in `viewer_build/dependencies.json`. The scripts
derive the project root from their own location. Price collection and rebuilding
the viewer dependencies require internet; viewing the finished model does not.

Build order:

1. Run `rebuild_geometry.py` with the OCP-enabled Python. The existing component
   STEP files and baseline CAD are inputs. Repeated runs do not repeat the receiver
   or BEC translations, which are recorded in the assembly metadata.
2. Run Blender in background with `render_open_wired.py` to build the scene,
   seven views and GLB. Mesh positions retain source dimensions; only units change.
3. Load the saved `presentation/Drone_Open_Wired.blend` in background and run
   `finish_presentation_views.py` for the lit underside and independently framed
   uncropped explosion. It restores the assembled editable scene afterward.
4. Run `build_documentation.py` and `build_viewer.py`. The documentation script
   reads the previously delivered8OctoberRevB package at its recorded Windows
   path; adjust that path if relocating this project. Bundling requires running
   `setup_viewer_dependencies.py` first when its build dependencies are absent.
5. Run `validate_exports.py`, reopen Blender with `verify_blend.py`, and run
   `verify_viewer.cjs` using Node/Playwright. Its runtime path is specific to this PC.
6. Run `package_open_wired.py`; it requires successful audits, source hashes,
   viewer checks and framing evidence before creating the two delivery ZIPs.

`slice_accessory_estimates.py` uses the recorded local PrusaSlicer executable
for mass estimates. Its temporary G-code is not a printer-ready deliverable.
The new-part operation plan is editable JSON plus OCP source; a new native
parametric Fusion F3D was not generated. Import the colored STEP for editing in
Fusion, and preserve the original native frame history separately.
