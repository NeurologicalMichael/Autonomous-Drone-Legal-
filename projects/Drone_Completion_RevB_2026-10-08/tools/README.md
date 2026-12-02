# Verification and regeneration helpers

Run from the extracted package root. Use Python 3; frame/fit helpers require cadquery-ocp 7.7.2, numpy, trimesh and shapely. Diagram rendering used PyMuPDF. KiCad export helper expects KiCad 10.0.5 at the standard Windows path. Use a short path for native STEP exports. Host SITL tests require a rebuilt Linux SITL binary at firmware/build-sitl/bin/SITL.elf; run them sequentially. build_release.py uses CMake/Ninja/Ruby on PATH and the documented ARM toolchain location. Runtime/toolchain distributions and historical destructive editing scripts are not bundled. Regenerate exports/manifests after design changes; these helpers do not place orders.

finalize_package.py requires Python 3.12 (junction detection). It audits hashes/HEX/BIN/CAD/source relationships, writes MANIFEST.sha256, and validates all archived CRCs and hashes. It refuses to replace an existing archive. Source runtimes and toolchains must remain outside the archive.
