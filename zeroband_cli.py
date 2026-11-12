#!/usr/bin/env python3
"""
ZeroBand-Restore — Stage 3: Zero-Dependency Python Orchestration & Visual Benchmark CLI

Theme: AI for Zero-Bandwidth & Localized Learning

Bridges educational diagram generators and real grayscale images (PGM P2/P5 in
pure Python, plus optional Pillow support for PNG/JPEG) with the compiled
./zeroband C anisotropic contraction engine.

Zero external dependencies required (uses Python 3 standard library only:
argparse, math, os, random, re, struct, subprocess, time; optional PIL).
"""

import argparse
import math
import os
import random
import re
import struct
import subprocess
import sys
import time

try:
    from PIL import Image  # optional: enables PNG/JPEG input & comparison.png
    HAS_PIL = True
except ImportError:
    Image = None
    HAS_PIL = False

SENTINEL = -1.0


# =============================================================================
# 1. Strict C-Engine ASCII Matrix Contract
# =============================================================================

def clamp_pixel(val):
    """Clamp a float pixel value to [0.0, 255.0]."""
    if val < 0.0:
        return 0.0
    if val > 255.0:
        return 255.0
    return float(val)


def write_ascii_matrix(matrix, path):
    """
    Write a 2-D float matrix in the exact ./zeroband ASCII format:
      Line 1: ROWS COLS
      Next ROWS lines: COLS space-separated floats (0.0..255.0, or -1.0 sentinel).
    """
    rows = len(matrix)
    cols = len(matrix[0]) if rows > 0 else 0
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"{rows} {cols}\n")
        for row in matrix:
            line = " ".join(
                "-1.0000" if v == SENTINEL else f"{clamp_pixel(v):.4f}"
                for v in row
            )
            f.write(line + "\n")


def read_ascii_matrix(path):
    """Read an ASCII matrix exported by ./zeroband."""
    with open(path, "r", encoding="utf-8") as f:
        tokens = f.read().split()
    if len(tokens) < 2:
        raise ValueError(f"Invalid matrix file '{path}': missing header.")
    rows = int(tokens[0])
    cols = int(tokens[1])
    expected = rows * cols
    vals = [float(t) for t in tokens[2:]]
    if len(vals) != expected:
        raise ValueError(
            f"Matrix '{path}' expected {expected} values, got {len(vals)}."
        )
    return [vals[r * cols:(r + 1) * cols] for r in range(rows)]


def write_zbf_packet(matrix, path):
    """
    Serialize a sparse matrix to the packed 1-bit occupancy bitmask (.zbf) wire format:
      - 4-byte little-endian header: uint16 rows, uint16 cols
      - ceil(rows * cols / 8)-byte occupancy bitmap (LSB-first per byte)
      - contiguous uint8 stream of surviving anchor intensities (rounded to [0, 255])
    """
    rows = len(matrix)
    cols = len(matrix[0]) if rows > 0 else 0
    total = rows * cols
    bitmap = bytearray((total + 7) // 8)
    values = bytearray()

    idx = 0
    for row in matrix:
        for v in row:
            if v != SENTINEL:
                bitmap[idx >> 3] |= (1 << (idx & 7))
                values.append(int(round(clamp_pixel(v))))
            idx += 1

    with open(path, "wb") as f:
        f.write(struct.pack("<HH", rows, cols))
        f.write(bitmap)
        f.write(values)
    return 4 + len(bitmap) + len(values)


# =============================================================================
# 2. Educational Diagram Generators & Image Loaders (PGM P2/P5 + optional PIL)
# =============================================================================

def _draw_thick_segment(mat, r0, c0, r1, c1, thickness, val):
    """Draw an anti-aliased / thick line segment into mat (in-place)."""
    rows = len(mat)
    cols = len(mat[0])
    dr = r1 - r0
    dc = c1 - c0
    len2 = dr * dr + dc * dc
    half_t = thickness * 0.5

    r_min = max(0, int(math.floor(min(r0, r1) - half_t - 1)))
    r_max = min(rows - 1, int(math.ceil(max(r0, r1) + half_t + 1)))
    c_min = max(0, int(math.floor(min(c0, c1) - half_t - 1)))
    c_max = min(cols - 1, int(math.ceil(max(c0, c1) + half_t + 1)))

    for r in range(r_min, r_max + 1):
        for c in range(c_min, c_max + 1):
            if len2 <= 1e-9:
                dist = math.hypot(r - r0, c - c0)
            else:
                t = ((r - r0) * dr + (c - c0) * dc) / len2
                t = max(0.0, min(1.0, t))
                proj_r = r0 + t * dr
                proj_c = c0 + t * dc
                dist = math.hypot(r - proj_r, c - proj_c)
            if dist <= half_t:
                mat[r][c] = float(val)


def _draw_rect_border(mat, r0, c0, r1, c1, thickness, val, fill_val=None):
    """Draw a thick rectangle border (and optional fill) into mat."""
    rows = len(mat)
    cols = len(mat[0])
    if fill_val is not None:
        for r in range(max(0, r0), min(rows, r1 + 1)):
            for c in range(max(0, c0), min(cols, c1 + 1)):
                mat[r][c] = float(fill_val)
    _draw_thick_segment(mat, r0, c0, r0, c1, thickness, val)
    _draw_thick_segment(mat, r1, c0, r1, c1, thickness, val)
    _draw_thick_segment(mat, r0, c0, r1, c0, thickness, val)
    _draw_thick_segment(mat, r0, c1, r1, c1, thickness, val)


def _draw_circle(mat, cr, cc, radius, thickness, val, fill_val=None):
    """Draw a thick circle ring (and optional fill) into mat."""
    rows = len(mat)
    cols = len(mat[0])
    half_t = thickness * 0.5
    for r in range(rows):
        for c in range(cols):
            d = math.hypot(r - cr, c - cc)
            if fill_val is not None and d < radius - half_t:
                mat[r][c] = float(fill_val)
            if abs(d - radius) <= half_t:
                mat[r][c] = float(val)


def generate_preset(preset, size=64):
    """
    Generate a size x size high-contrast educational diagram with thick
    structural strokes over a smooth background gradient.
    """
    n = size
    s = n / 64.0  # scale relative to 64x64 reference
    stroke = max(3.0, 3.0 * s)

    # Layer 0: Smooth background gradient (40 -> 105)
    mat = [
        [
            40.0 + 65.0 * (r + c) / max(1, 2 * (n - 1))
            for c in range(n)
        ]
        for r in range(n)
    ]

    if preset == "diagram":
        # Educational Block Flow Diagram:
        # Three interconnected module blocks + central bus + circular hub
        _draw_rect_border(
            mat, int(8 * s), int(6 * s), int(24 * s), int(26 * s),
            stroke, 225.0, fill_val=155.0
        )
        _draw_rect_border(
            mat, int(8 * s), int(38 * s), int(24 * s), int(58 * s),
            stroke, 225.0, fill_val=155.0
        )
        _draw_rect_border(
            mat, int(40 * s), int(18 * s), int(56 * s), int(46 * s),
            stroke, 240.0, fill_val=175.0
        )
        # Connecting arrows / buses
        _draw_thick_segment(mat, int(16 * s), int(26 * s), int(16 * s), int(38 * s), stroke, 245.0)
        _draw_thick_segment(mat, int(16 * s), int(16 * s), int(40 * s), int(26 * s), stroke, 235.0)
        _draw_thick_segment(mat, int(16 * s), int(48 * s), int(40 * s), int(38 * s), stroke, 235.0)
        # Central data node
        _draw_circle(mat, 32 * s, 32 * s, 7 * s, stroke, 250.0, fill_val=200.0)

    elif preset == "circuit":
        # Educational Logic / PCB Schematic:
        # Power & ground rails, central IC package, pins, and Manhattan traces
        _draw_thick_segment(mat, int(6 * s), int(4 * s), int(6 * s), int(59 * s), stroke, 220.0)
        _draw_thick_segment(mat, int(57 * s), int(4 * s), int(57 * s), int(59 * s), stroke, 200.0)
        # Central IC block
        _draw_rect_border(
            mat, int(20 * s), int(20 * s), int(44 * s), int(44 * s),
            stroke, 240.0, fill_val=150.0
        )
        # Inner core die
        _draw_rect_border(
            mat, int(27 * s), int(27 * s), int(37 * s), int(37 * s),
            max(2.0, 2.0 * s), 255.0, fill_val=210.0
        )
        # Horizontal pins & Manhattan traces
        for py in (25, 32, 39):
            _draw_thick_segment(mat, int(py * s), int(6 * s), int(py * s), int(20 * s), stroke, 230.0)
            _draw_thick_segment(mat, int(py * s), int(44 * s), int(py * s), int(58 * s), stroke, 230.0)
        # Vertical taps to rails
        _draw_thick_segment(mat, int(6 * s), int(32 * s), int(20 * s), int(32 * s), stroke, 235.0)
        _draw_thick_segment(mat, int(44 * s), int(32 * s), int(57 * s), int(32 * s), stroke, 215.0)
        # Terminal pads
        _draw_circle(mat, 25 * s, 8 * s, 3.5 * s, stroke, 250.0, fill_val=250.0)
        _draw_circle(mat, 39 * s, 56 * s, 3.5 * s, stroke, 250.0, fill_val=250.0)

    elif preset == "geometry":
        # Educational Euclidean Geometry Diagram:
        # Inscribed square, circumscribed circle, and thick bisecting diagonals
        _draw_circle(mat, 31.5 * s, 31.5 * s, 24 * s, stroke, 235.0, fill_val=120.0)
        _draw_rect_border(
            mat, int(14 * s), int(14 * s), int(49 * s), int(49 * s),
            stroke, 215.0, fill_val=155.0
        )
        _draw_thick_segment(mat, int(14 * s), int(14 * s), int(49 * s), int(49 * s), stroke, 250.0)
        _draw_thick_segment(mat, int(14 * s), int(49 * s), int(49 * s), int(14 * s), stroke, 250.0)
        _draw_circle(mat, 31.5 * s, 31.5 * s, 6 * s, stroke, 255.0, fill_val=220.0)

    else:
        raise ValueError(f"Unknown preset '{preset}'.")

    return mat


def _read_pgm_pure(path):
    """
    Pure-Python PGM (P2 ASCII / P5 binary) grayscale image parser.
    Handles arbitrary '#' comments in the header and 8-bit or 16-bit maxval.
    """
    with open(path, "rb") as f:
        raw = f.read()

    pos = 0
    length = len(raw)

    def next_token():
        nonlocal pos
        while pos < length:
            b = raw[pos:pos + 1]
            if b in b" \t\r\n":
                pos += 1
            elif b == b"#":
                while pos < length and raw[pos:pos + 1] != b"\n":
                    pos += 1
            else:
                break
        if pos >= length:
            return None
        start = pos
        while pos < length and raw[pos:pos + 1] not in b" \t\r\n#":
            pos += 1
        return raw[start:pos].decode("ascii")

    magic = next_token()
    if magic not in ("P2", "P5"):
        raise ValueError(f"Unsupported PGM magic '{magic}' in '{path}'.")

    cols = int(next_token())
    rows = int(next_token())
    maxval = int(next_token())
    if cols <= 0 or rows <= 0 or maxval <= 0:
        raise ValueError(f"Invalid PGM dimensions/maxval in '{path}'.")

    scale = 255.0 / float(maxval)

    if magic == "P2":
        vals = []
        for _ in range(rows * cols):
            tok = next_token()
            if tok is None:
                raise ValueError(f"Unexpected EOF in P2 PGM '{path}'.")
            vals.append(float(tok) * scale)
        return [vals[r * cols:(r + 1) * cols] for r in range(rows)]

    # P5 binary: exactly one whitespace byte separates header from raster payload
    if pos < length and raw[pos:pos + 1] in b" \t\r\n":
        pos += 1

    count = rows * cols
    if maxval < 256:
        if pos + count > length:
            raise ValueError(f"Truncated P5 PGM payload in '{path}'.")
        vals = struct.unpack(f"{count}B", raw[pos:pos + count])
    else:
        if pos + 2 * count > length:
            raise ValueError(f"Truncated 16-bit P5 PGM payload in '{path}'.")
        vals = struct.unpack(f">{count}H", raw[pos:pos + 2 * count])

    return [
        [vals[r * cols + c] * scale for c in range(cols)]
        for r in range(rows)
    ]


def load_grayscale_image(path):
    """
    Load a grayscale image from disk:
      - .pgm (P2 / P5) parsed natively in pure Python.
      - Any other format (PNG/JPEG/etc.) loaded via Pillow if available.
    """
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pgm":
        return _read_pgm_pure(path)

    if HAS_PIL:
        img = Image.open(path).convert("L")
        cols, rows = img.size
        pixels = list(img.getdata())
        return [
            [float(pixels[r * cols + c]) for c in range(cols)]
            for r in range(rows)
        ]

    # Fallback: try PGM parser anyway in case file has non-standard extension
    try:
        return _read_pgm_pure(path)
    except Exception as exc:
        raise RuntimeError(
            f"Cannot load '{path}': native pure-Python loader supports PGM (P2/P5); "
            f"install Pillow (PIL) for PNG/JPEG images. ({exc})"
        ) from exc


# =============================================================================
# 3. Zero-Bandwidth Compression Modes & Payload Calculator
# =============================================================================

def _compute_gradient_map(gt):
    """Compute local central-difference gradient magnitude |∇I(r, c)|."""
    rows = len(gt)
    cols = len(gt[0])
    grad = [[0.0] * cols for _ in range(rows)]
    for r in range(rows):
        rm = max(0, r - 1)
        rp = min(rows - 1, r + 1)
        for c in range(cols):
            cm = max(0, c - 1)
            cp = min(cols - 1, c + 1)
            gx = gt[r][cp] - gt[r][cm]
            gy = gt[rp][c] - gt[rm][c]
            grad[r][c] = math.hypot(gx, gy)
    return grad


def apply_compression(gt, drop_rate=0.85, mode="uniform", seed=42):
    """
    Degrade ground truth into a sparse Zero-Bandwidth payload:
      - uniform: standard random dropout across all pixels (seed=42).
      - smart  : Edge-Aware Localized Sampling allocating 50% of the surviving
                 pixel budget to high-gradient structural edges and 50% to
                 uniform background anchors.
    """
    rows = len(gt)
    cols = len(gt[0])
    total = rows * cols
    rng = random.Random(seed)

    degraded = [[SENTINEL] * cols for _ in range(rows)]
    anchors = 0

    if mode == "uniform":
        for r in range(rows):
            for c in range(cols):
                if rng.random() >= drop_rate:
                    degraded[r][c] = gt[r][c]
                    anchors += 1
        # Guarantee at least 1 anchor on pathological drop rates
        if anchors == 0 and total > 0:
            degraded[0][0] = gt[0][0]
            anchors = 1
        return degraded, anchors

    if mode == "smart":
        budget = max(1, int(round(total * (1.0 - drop_rate))))
        edge_budget = budget // 2
        uniform_budget = budget - edge_budget

        grad = _compute_gradient_map(gt)
        # Rank all coordinates by gradient magnitude with tiny jitter to
        # distribute anchors evenly along equal-magnitude strokes/edges.
        coords = [
            (grad[r][c] + rng.uniform(0.0, 1e-3), r, c)
            for r in range(rows)
            for c in range(cols)
        ]
        coords.sort(key=lambda item: item[0], reverse=True)

        # Select edge anchors from top gradient band (top 2x edge_budget pool
        # or all nonzero-gradient pixels) to cover all structural boundaries.
        nonzero_edges = [item for item in coords if item[0] > 5.0]
        pool_size = min(len(coords), max(edge_budget, min(len(nonzero_edges), edge_budget * 2)))
        edge_pool = coords[:pool_size]
        chosen_edges = rng.sample(edge_pool, min(edge_budget, len(edge_pool)))

        selected = set()
        for _, r, c in chosen_edges:
            selected.add((r, c))
            degraded[r][c] = gt[r][c]

        # Remaining budget goes uniformly across all unselected pixels
        remaining = [
            (r, c)
            for r in range(rows)
            for c in range(cols)
            if (r, c) not in selected
        ]
        need_uniform = min(len(remaining), budget - len(selected))
        for r, c in rng.sample(remaining, need_uniform):
            selected.add((r, c))
            degraded[r][c] = gt[r][c]

        anchors = len(selected)
        return degraded, anchors

    raise ValueError(f"Unknown compression mode '{mode}'.")


def compute_payload_stats(rows, cols, num_anchors):
    """
    Calculate raw uncompressed matrix size vs. two sparse wire representations:
      1. Sparse Coordinate Tuples:
           4-byte header (uint16 rows, uint16 cols) +
           num_anchors * (coord_bytes + 1 uint8 value),
           where coord_bytes = 2 (uint8 r, uint8 c) for <=256x256, else 4.
      2. Packed 1-Bit Occupancy Bitmask Stream:
           4-byte header (uint16 rows, uint16 cols) +
           ceil(rows * cols / 8) occupancy bitmask bytes (12.5% overhead) +
           num_anchors contiguous uint8 anchor values (~15% at 85% dropout).
    """
    total_pixels = rows * cols
    raw_bytes = total_pixels
    coord_bytes = 2 if (rows <= 256 and cols <= 256) else 4
    bytes_per_anchor = coord_bytes + 1
    sparse_bytes = 4 + num_anchors * bytes_per_anchor
    bw_saved_pct = 100.0 * (1.0 - (sparse_bytes / raw_bytes)) if raw_bytes > 0 else 0.0

    bitmask_header_bytes = (total_pixels + 7) // 8
    bitmask_bytes = 4 + bitmask_header_bytes + num_anchors
    bitmask_bw_saved_pct = 100.0 * (1.0 - (bitmask_bytes / raw_bytes)) if raw_bytes > 0 else 0.0

    pixel_drop_pct = 100.0 * (1.0 - (num_anchors / total_pixels)) if total_pixels > 0 else 0.0
    return {
        "raw_bytes": raw_bytes,
        "sparse_bytes": sparse_bytes,
        "bytes_per_anchor": bytes_per_anchor,
        "bw_saved_pct": bw_saved_pct,
        "bitmask_header_bytes": bitmask_header_bytes,
        "bitmask_bytes": bitmask_bytes,
        "bitmask_bw_saved_pct": bitmask_bw_saved_pct,
        "pixel_drop_pct": pixel_drop_pct,
    }


# =============================================================================
# 4. C-Engine Execution Bridge
# =============================================================================

def resolve_engine_path(engine_arg):
    """Locate the compiled ./zeroband binary."""
    if os.path.isfile(engine_arg) and os.access(engine_arg, os.X_OK):
        return engine_arg
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(script_dir, os.path.basename(engine_arg))
    if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
        return candidate
    raise FileNotFoundError(
        f"Compiled C engine '{engine_arg}' not found or not executable. "
        "Compile with: gcc -O3 -Wall zeroband_engine.c -o zeroband -lm"
    )


def run_c_engine(engine_path, in_path, out_path, tol=1e-3, max_iter=500, live=False):
    """
    Invoke ./zeroband via subprocess.run and capture execution telemetry.
    In --live mode, stdout passes straight through to render the ANSI UI.
    """
    cmd = [
        engine_path,
        "--input", in_path,
        "--output", out_path,
        "--tol", str(tol),
        "--max-iter", str(max_iter),
    ]
    if live:
        cmd.append("--live")

    t0 = time.perf_counter()
    if live:
        proc = subprocess.run(cmd, check=True)
        stdout_text = ""
    else:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
        stdout_text = proc.stdout
    wall_ms = (time.perf_counter() - t0) * 1000.0

    # Parse iterations, final error norm, and C-reported solver runtime if printed
    iters = None
    final_err = None
    c_runtime_ms = None

    m_iter = re.search(r"Iterations\s*:\s*(\d+)", stdout_text)
    if m_iter:
        iters = int(m_iter.group(1))
    m_err = re.search(r"‖err‖_∞\s*:\s*([0-9eE.+\-]+)", stdout_text)
    if m_err:
        final_err = float(m_err.group(1))
    m_rt = re.search(r"Runtime\s*:\s*([0-9.]+)\s*ms", stdout_text)
    if m_rt:
        c_runtime_ms = float(m_rt.group(1))

    return {
        "returncode": proc.returncode,
        "wall_ms": wall_ms,
        "c_runtime_ms": c_runtime_ms if c_runtime_ms is not None else wall_ms,
        "iters": iters,
        "final_err": final_err,
        "stdout": stdout_text,
    }


# =============================================================================
# 5. Full Validation Metrics (MSE, RMSE, MAE, PSNR, Global SSIM)
# =============================================================================

def compute_metrics(gt, restored):
    """
    Compute MSE, RMSE, MAE, PSNR (dB), and global SSIM between two matrices.
    """
    rows = len(gt)
    cols = len(gt[0])
    n = rows * cols

    sse = 0.0
    sae = 0.0
    sum_x = 0.0
    sum_y = 0.0

    for r in range(rows):
        for c in range(cols):
            x = gt[r][c]
            y = restored[r][c]
            d = y - x
            sse += d * d
            sae += abs(d)
            sum_x += x
            sum_y += y

    mse = sse / n
    rmse = math.sqrt(mse)
    mae = sae / n
    psnr = 99.99 if rmse < 1e-10 else 20.0 * math.log10(255.0 / rmse)

    # Pure-Python global SSIM
    mu_x = sum_x / n
    mu_y = sum_y / n
    var_x = 0.0
    var_y = 0.0
    cov_xy = 0.0
    for r in range(rows):
        for c in range(cols):
            dx = gt[r][c] - mu_x
            dy = restored[r][c] - mu_y
            var_x += dx * dx
            var_y += dy * dy
            cov_xy += dx * dy

    denom_n = max(1, n - 1)
    var_x /= denom_n
    var_y /= denom_n
    cov_xy /= denom_n

    c1 = (0.01 * 255.0) ** 2
    c2 = (0.03 * 255.0) ** 2
    num = (2.0 * mu_x * mu_y + c1) * (2.0 * cov_xy + c2)
    den = (mu_x * mu_x + mu_y * mu_y + c1) * (var_x + var_y + c2)
    ssim = num / den if den > 0.0 else 1.0

    return {
        "mse": mse,
        "rmse": rmse,
        "mae": mae,
        "psnr": psnr,
        "ssim": ssim,
    }


# =============================================================================
# 6. Visual 3-Panel Comparison Export (comparison.ppm + optional comparison.png)
# =============================================================================

def export_comparison(gt, degraded, restored, ppm_path, png_path=None):
    """
    Export a side-by-side 3-panel RGB comparison image:
      Left   : Ground Truth
      Center : Sparse Transmitted Payload (missing sentinel pixels in red)
      Right  : ZeroBand Reconstructed Output
    Automatically upscales small matrices (nearest-neighbor) for crisp viewing,
    and writes comparison.png via Pillow if available.
    """
    rows = len(gt)
    cols = len(gt[0])
    scale = max(1, min(6, 256 // max(rows, cols)))
    gap = 4  # cyan/dark divider width in output pixels

    out_h = rows * scale
    panel_w = cols * scale
    out_w = panel_w * 3 + gap * 2

    rgb_bytes = bytearray(out_w * out_h * 3)

    def put_px(px_r, px_c, r_val, g_val, b_val):
        idx = (px_r * out_w + px_c) * 3
        rgb_bytes[idx] = r_val
        rgb_bytes[idx + 1] = g_val
        rgb_bytes[idx + 2] = b_val

    for r in range(rows):
        for c in range(cols):
            g_v = int(round(clamp_pixel(gt[r][c])))
            r_v = int(round(clamp_pixel(restored[r][c])))
            d_raw = degraded[r][c]
            if d_raw == SENTINEL:
                d_rgb = (185, 32, 32)  # red marker for dropped zero-bandwidth pixels
            else:
                dv = int(round(clamp_pixel(d_raw)))
                d_rgb = (dv, dv, dv)

            for sr in range(scale):
                pr = r * scale + sr
                for sc in range(scale):
                    pc0 = c * scale + sc
                    # Panel 1: Ground Truth
                    put_px(pr, pc0, g_v, g_v, g_v)
                    # Panel 2: Sparse Transmitted Payload
                    put_px(pr, panel_w + gap + pc0, d_rgb[0], d_rgb[1], d_rgb[2])
                    # Panel 3: Reconstructed Output
                    put_px(pr, (panel_w + gap) * 2 + pc0, r_v, r_v, r_v)

    # Divider bars (subtle teal/cyan border between panels)
    for pr in range(out_h):
        for gc in range(gap):
            put_px(pr, panel_w + gc, 40, 140, 170)
            put_px(pr, panel_w * 2 + gap + gc, 40, 140, 170)

    # Write P6 binary PPM (pure standard library)
    with open(ppm_path, "wb") as f:
        header = f"P6\n{out_w} {out_h}\n255\n".encode("ascii")
        f.write(header)
        f.write(rgb_bytes)

    exported = [ppm_path]
    if HAS_PIL and png_path:
        img = Image.frombytes("RGB", (out_w, out_h), bytes(rgb_bytes))
        img.save(png_path)
        exported.append(png_path)

    return exported


# =============================================================================
# 7. Pipeline Runner & Comparative Benchmark
# =============================================================================

def run_single(args, mode_override=None, live_override=None, label=None):
    """Run one end-to-end compression -> C reconstruction -> metrics pass."""
    mode = mode_override if mode_override is not None else args.mode
    live = live_override if live_override is not None else args.live

    if args.image:
        gt = load_grayscale_image(args.image)
        source_name = os.path.basename(args.image)
    else:
        gt = generate_preset(args.preset, size=args.size)
        source_name = f"preset:{args.preset} ({args.size}x{args.size})"

    rows = len(gt)
    cols = len(gt[0])

    degraded, anchors = apply_compression(
        gt, drop_rate=args.drop, mode=mode, seed=args.seed
    )
    payload = compute_payload_stats(rows, cols, anchors)

    os.makedirs(args.out_dir, exist_ok=True)
    suffix = f"_{label}" if label else ""
    rest_path = os.path.join(args.out_dir, f"cli_restored{suffix}.txt")
    if getattr(args, "wire", False):
        deg_path = os.path.join(args.out_dir, f"cli_packet{suffix}.zbf")
        written_bytes = write_zbf_packet(degraded, deg_path)
        assert written_bytes == payload["bitmask_bytes"], (
            f"ZBF byte mismatch: {written_bytes} != {payload['bitmask_bytes']}"
        )
    else:
        deg_path = os.path.join(args.out_dir, f"cli_degraded{suffix}.txt")
        write_ascii_matrix(degraded, deg_path)

    engine_path = resolve_engine_path(args.engine)
    telemetry = run_c_engine(
        engine_path,
        deg_path,
        rest_path,
        tol=args.tol,
        max_iter=args.max_iter,
        live=live,
    )

    restored = read_ascii_matrix(rest_path)
    metrics = compute_metrics(gt, restored)

    ppm_path = os.path.join(args.out_dir, f"comparison{suffix}.ppm")
    png_path = os.path.join(args.out_dir, f"comparison{suffix}.png")
    exported_imgs = export_comparison(gt, degraded, restored, ppm_path, png_path)

    return {
        "source": source_name,
        "rows": rows,
        "cols": cols,
        "mode": mode,
        "anchors": anchors,
        "payload": payload,
        "telemetry": telemetry,
        "metrics": metrics,
        "exported_imgs": exported_imgs,
        "deg_path": deg_path,
        "rest_path": rest_path,
    }


def print_single_report(res):
    """Print detailed report for a single pipeline execution."""
    p = res["payload"]
    t = res["telemetry"]
    m = res["metrics"]
    print("\n" + "=" * 68)
    print(f"  ZeroBand-Restore Report  |  {res['source']}  |  mode={res['mode']}")
    print("=" * 68)
    print(f"  Dimensions          : {res['rows']} x {res['cols']} ({p['raw_bytes']} pixels)")
    print(f"  Surviving Anchors   : {res['anchors']} ({100.0 - p['pixel_drop_pct']:.1f}% retained, "
          f"{p['pixel_drop_pct']:.1f}% dropped)")
    print(f"  Raw Matrix Size     : {p['raw_bytes']} bytes")
    print(f"  Sparse Tuple Packet : {p['sparse_bytes']} bytes ({p['bytes_per_anchor']} B/anchor + 4B hdr) "
          f"-> {p['bw_saved_pct']:.2f}% saved")
    print(f"  Packed Bitmask Strm : {p['bitmask_bytes']} bytes ({p['bitmask_header_bytes']}B mask + "
          f"{res['anchors']}B vals + 4B hdr) -> {p['bitmask_bw_saved_pct']:.2f}% saved")
    if t["iters"] is not None:
        print(f"  C-Engine Iterations : {t['iters']}")
    if t["final_err"] is not None:
        print(f"  Final Error Norm    : {t['final_err']:.6e}")
    print(f"  Solver Runtime      : {t['c_runtime_ms']:.3f} ms (wall: {t['wall_ms']:.3f} ms)")
    print("-" * 68)
    print(f"  MSE                 : {m['mse']:.4f}")
    print(f"  RMSE                : {m['rmse']:.4f}")
    print(f"  MAE                 : {m['mae']:.4f}")
    print(f"  PSNR                : {m['psnr']:.4f} dB")
    print(f"  Global SSIM         : {m['ssim']:.4f}")
    print("-" * 68)
    print(f"  Engine Input        : {res['deg_path']}")
    print(f"  Visual Exports      : {', '.join(res['exported_imgs'])}")
    print("=" * 68)


def print_benchmark_table(res_u, res_s):
    """Print comparative table for --mode uniform vs --mode smart."""
    mu, ms = res_u["metrics"], res_s["metrics"]
    pu, ps = res_u["payload"], res_s["payload"]
    tu, ts = res_u["telemetry"], res_s["telemetry"]

    print("\n" + "╔" + "═" * 74 + "╗")
    print("║" + f"  ZeroBand-Restore Benchmark: uniform vs. smart ({res_u['source']})".ljust(74) + "║")
    print("╠" + "═" * 24 + "╤" + "═" * 24 + "╤" + "═" * 24 + "╣")
    print(f"║ {'Metric':<22} │ {'--mode uniform':<22} │ {'--mode smart (Edge)':<22} ║")
    print("╠" + "═" * 24 + "╪" + "═" * 24 + "╪" + "═" * 24 + "╣")
    print(f"║ {'Pixel Drop Rate':<22} │ {pu['pixel_drop_pct']:>21.2f}% │ {ps['pixel_drop_pct']:>21.2f}% ║")
    print(f"║ {'Raw Payload (bytes)':<22} │ {pu['raw_bytes']:>22d} │ {ps['raw_bytes']:>22d} ║")
    print(f"║ {'Sparse Tuple (bytes)':<22} │ {pu['sparse_bytes']:>22d} │ {ps['sparse_bytes']:>22d} ║")
    print(f"║ {'Tuple BW Saved':<22} │ {pu['bw_saved_pct']:>21.2f}% │ {ps['bw_saved_pct']:>21.2f}% ║")
    print(f"║ {'Bitmask Stream (bytes)':<22} │ {pu['bitmask_bytes']:>22d} │ {ps['bitmask_bytes']:>22d} ║")
    print(f"║ {'Bitmask BW Saved':<22} │ {pu['bitmask_bw_saved_pct']:>21.2f}% │ {ps['bitmask_bw_saved_pct']:>21.2f}% ║")
    print(f"║ {'PSNR (dB)':<22} │ {mu['psnr']:>19.4f} dB │ {ms['psnr']:>19.4f} dB ║")
    print(f"║ {'Global SSIM':<22} │ {mu['ssim']:>22.4f} │ {ms['ssim']:>22.4f} ║")
    print(f"║ {'RMSE':<22} │ {mu['rmse']:>22.4f} │ {ms['rmse']:>22.4f} ║")
    print(f"║ {'MAE':<22} │ {mu['mae']:>22.4f} │ {ms['mae']:>22.4f} ║")
    iu = str(tu['iters']) if tu['iters'] is not None else "N/A"
    is_ = str(ts['iters']) if ts['iters'] is not None else "N/A"
    print(f"║ {'SOR Iterations':<22} │ {iu:>22} │ {is_:>22} ║")
    print(f"║ {'C Runtime (ms)':<22} │ {tu['c_runtime_ms']:>19.3f} ms │ {ts['c_runtime_ms']:>19.3f} ms ║")
    print("╚" + "═" * 24 + "╧" + "═" * 24 + "╧" + "═" * 24 + "╝")
    delta_psnr = ms["psnr"] - mu["psnr"]
    delta_ssim = ms["ssim"] - mu["ssim"]
    print(f"  Smart Edge-Aware Gain: {delta_psnr:+.4f} dB PSNR | {delta_ssim:+.4f} SSIM\n")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="ZeroBand-Restore Stage 3 Python Orchestration & Benchmark CLI"
    )
    src = parser.add_mutually_exclusive_group()
    src.add_argument(
        "--preset",
        choices=["diagram", "circuit", "geometry"],
        default="diagram",
        help="Built-in educational diagram generator (default: diagram).",
    )
    src.add_argument(
        "--image",
        type=str,
        default=None,
        help="Path to input grayscale image (PGM P2/P5 native; PNG/JPEG via PIL).",
    )
    parser.add_argument(
        "--size",
        type=int,
        default=64,
        help="Square dimension for --preset generators (e.g., 64 or 128; default: 64).",
    )
    parser.add_argument(
        "--drop",
        type=float,
        default=0.85,
        help="Fraction of pixels dropped in (0, 1) (default: 0.85).",
    )
    parser.add_argument(
        "--mode",
        choices=["uniform", "smart"],
        default="uniform",
        help="Zero-bandwidth sampling strategy (default: uniform).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="PRNG seed for reproducible sampling (default: 42).",
    )
    parser.add_argument(
        "--tol",
        type=float,
        default=1e-3,
        help="Fixed-point infinity-norm stopping tolerance (default: 1e-3).",
    )
    parser.add_argument(
        "--max-iter",
        type=int,
        default=500,
        help="Maximum Gauss-Seidel SOR iterations (default: 500).",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Enable live split-screen ANSI telemetry in ./zeroband.",
    )
    parser.add_argument(
        "--wire",
        action="store_true",
        help="Transmit sparse payload as real packed 1-bit bitmask binary (.zbf) to ./zeroband.",
    )
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Benchmark --mode uniform vs. --mode smart and print comparative table.",
    )
    parser.add_argument(
        "--engine",
        type=str,
        default="./zeroband",
        help="Path to compiled zeroband C binary (default: ./zeroband).",
    )
    parser.add_argument(
        "--out-dir",
        type=str,
        default=".",
        help="Directory for generated ASCII matrices and comparison images.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    if not (0.0 < args.drop < 1.0):
        print("Error: --drop must be strictly between 0.0 and 1.0.", file=sys.stderr)
        return 1
    if args.size < 8:
        print("Error: --size must be >= 8.", file=sys.stderr)
        return 1

    if args.benchmark:
        res_u = run_single(args, mode_override="uniform", live_override=False, label="uniform")
        res_s = run_single(args, mode_override="smart", live_override=False, label="smart")
        print_benchmark_table(res_u, res_s)
        print(f"  Exports: {', '.join(res_u['exported_imgs'])} | {', '.join(res_s['exported_imgs'])}")
        return 0

    res = run_single(args)
    print_single_report(res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
