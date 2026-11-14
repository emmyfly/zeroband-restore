# ZeroBand-Restore Educational Dataset Benchmark

This directory contains standardized benchmark datasets representing visual educational aids for the **Wale Lab NextGen AI Hackathon ("Track 1: AI for Zero-Bandwidth & Localized Learning")**.

In zero-bandwidth and intermittent network environments (e.g., remote schools, field research, emergency edge deployments), transmitting high-resolution graphical textbooks or schematics is prohibitive. ZeroBand-Restore drops **85% of raw pixels** (transmitting only ~15% anchors over a compact 1-bit wire bitmask) and mathematically reconstructs the original educational diagrams offline.

---

## Benchmark Dataset Files

| Filename | Resolution | Format | Domain / Educational Description |
|---|---|---|---|
| [`diagram_64.pgm`](diagram_64.pgm) / [`.png`](diagram_64.png) | 64 × 64 | Netpbm P2 / PNG | Computer Systems: Multi-tier computing architecture with system buses, sub-modules, and central control node. |
| [`diagram_128.pgm`](diagram_128.pgm) / [`.png`](diagram_128.png) | 128 × 128 | Netpbm P2 / PNG | High-Resolution Systems Architecture: Scaled hierarchical module topology with fine bus routing. |
| [`circuit_64.pgm`](circuit_64.pgm) / [`.png`](circuit_64.png) | 64 × 64 | Netpbm P2 / PNG | Electrical Engineering: Integrated Circuit (IC) package, power/ground rails, Manhattan routing, and contact pads. |
| [`geometry_64.pgm`](geometry_64.pgm) / [`.png`](geometry_64.png) | 64 × 64 | Netpbm P2 / PNG | Mathematics / Euclidean Geometry: Concentric circles, inscribed square, and orthogonal/diagonal bisecting vectors. |

---

## Data Specifications & Formats

1. **Netpbm PGM (`P2` ASCII and `P5` Binary):**
   - Pure-Python parser in `zeroband_cli.py` (`load_grayscale_image`) with **zero external dependencies**.
   - Handles arbitrary header comments (`#`), standard whitespace delimiters, and 8-bit (`maxval <= 255`) or 16-bit (`maxval <= 65535`) intensities normalized to $[0.0, 255.0]$.

2. **Standard Web Formats (`PNG`, `JPEG`, `WEBP`):**
   - Loaded via Python `Pillow` or dragged-and-dropped directly into [`index.html`](../index.html) (auto-downsampled and converted to grayscale on an offscreen HTML5 canvas).

3. **C Built-in Synthetic Gradient Diagram:**
   - Compiled directly into [`zeroband_engine.c`](../zeroband_engine.c) for standalone bare-metal verification (`./zeroband --test`).
   - Features 3-pixel-wide structural strokes overlaid onto an isotropic quadratic radial intensity gradient.

---

## How to Test Custom Dataset Files

```bash
# Test 85% dropout reconstruction on the circuit benchmark PGM (pure standard library)
python3 zeroband_cli.py --image dataset/circuit_64.pgm --drop 0.85 --mode smart

# Test 85% dropout reconstruction on the high-res diagram PNG
python3 zeroband_cli.py --image dataset/diagram_128.png --drop 0.85 --mode smart --wire

# Drag-and-drop any .png or .pgm into the live web prototype at:
# https://emmyfly.github.io/zeroband-restore/
```

