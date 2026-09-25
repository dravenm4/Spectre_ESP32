# Optional local KiCad 7 runtime. Normally use the Python environment shipped
# with your installed KiCad and set its footprint library location as needed.
if [ -n "${SPECTRE_KICAD_RUNTIME:-}" ]; then
  export LD_LIBRARY_PATH="$SPECTRE_KICAD_RUNTIME/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  export PYTHONPATH="$SPECTRE_KICAD_RUNTIME/usr/lib/python3/dist-packages${PYTHONPATH:+:$PYTHONPATH}"
  export KICAD7_FOOTPRINT_DIR="$SPECTRE_KICAD_RUNTIME/usr/share/kicad/footprints"
  export KICAD7_SYMBOL_DIR="$SPECTRE_KICAD_RUNTIME/usr/share/kicad/symbols"
fi
