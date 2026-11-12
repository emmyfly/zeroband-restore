# ZeroBand-Restore

**Wale Lab NextGen AI Hackathon — Track 1: "AI for Zero-Bandwidth & Localized Learning"**

> Reconstructing 85%-dropped visual educational payloads completely offline on low-power edge devices using pure C99 and browser-native fixed-point mathematics — **zero cloud inference, zero neural weights, zero external dependencies.**

---

## Interactive Web Prototype (`index.html`)

Open **[`index.html`](index.html)** directly in any browser (or via GitHub Pages) to test the full solver **100% client-side with zero CDN or backend dependencies**:

- **Exact Typed-Array Numerical Port:** Mirrors [`zeroband_engine.c`](zeroband_engine.c) and [`zeroband_cli.py`](zeroband_cli.py) in `Float32Array` and `Uint8Array` — Two-Pass IDW initialization (`hw=12 → hw=4`, $p=2$), Perona–Malik edge-stopping conduction ($K = 25.0$), and Gauss–Seidel SOR ($\omega = 1.25$) until $\|X^{(k+1)} - X^{(k)}\|_\infty < 10^{-3}$.
- **3-Canvas Live Workbench:** Watch the **Ground Truth Matrix**, **Zero-Bandwidth Wire Payload** (dropped `-1.0` sentinels highlighted in dim crimson red), and **Banach Fixed-Point Reconstruction** converge live frame-by-frame or run synchronously via **Instant Solve**.
- **Interactive Experiments:** Switch between `Diagram (128×128)`, `Diagram (64×64)`, `Circuit (64×64)`, `Geometry (64×64)`, or drag-and-drop any custom image, toggle **Smart Edge-Aware** vs. **Uniform Random** sampling, adjust dropout (`50%–95%`), and inspect live **~72.5% Packed Bitmask Wire Savings**, **PSNR**, **SSIM**, and **Smart vs. Uniform Δ**.

---

## 1. System Architecture

ZeroBand-Restore splits transmission into a **Zero-Bandwidth Edge Encoder** (Python orchestration / sampling) and an **Offline Anisotropic Contraction Decoder** (pure C99 engine with real-time ANSI telemetry).

```
┌────────────────────────────┐      ~27.5% Bitmask Wire Packet      ┌────────────────────────────┐
│  Sender / Low-BW Teacher   │ ───────────────────────────────────► │   Offline Edge Learner     │
│  zeroband_cli.py           │   72.4%–73.1% Raw Bytes Eliminated   │   ./zeroband (C Engine)    │
│  • Presets & PGM/PNG Load  │                                      │  • Two-Pass IDW Basin Init │
│  • Uniform / Smart Edge    │                                      │  • Perona-Malik Weights    │
│  • Wire Payload Accounting │                                      │  • Gauss-Seidel SOR (ω=1.25│
│  • SSIM / PSNR & 3-Panel   │ ◄─────────────────────────────────── │  • --live Split-Screen UI  │
└────────────────────────────┘      Reconstructed ASCII Matrix      └────────────────────────────┘
```

### Repository Layout

| File | Role |
|---|---|
| [`index.html`](index.html) | Self-contained zero-dependency HTML5 Canvas + vanilla JS port for interactive client-side reconstruction & GitHub Pages hosting |
| [`zeroband_engine.c`](zeroband_engine.c) | Pure-C numerical reconstruction kernel + `--live` ANSI split-screen telemetry UI |
| [`zeroband_cli.py`](zeroband_cli.py) | Zero-dependency Python 3 orchestrator (educational presets, PGM/PIL loader, Smart Edge-Aware sampler, SSIM/PSNR evaluator, 3-panel PPM/PNG exporter) |
| [`run_demo.sh`](run_demo.sh) | One-command build, live/CI showcase, multi-preset benchmark, and artifact verifier |
| [`README.md`](README.md) | Architecture, wire protocol, mathematical proofs, and verified judge benchmarks |

---

## 2. Zero-Bandwidth Bitmask Wire Protocol

Sending an uncompressed $R \times C$ 8-bit grayscale educational diagram requires $R \cdot C$ bytes. At an 85% dropout rate ($15\%$ surviving anchors), ZeroBand-Restore evaluates two compact wire encodings:

1. **Sparse Coordinate Tuple Framing (~55% saved):**
   - `4`-byte dimension header (`uint16 rows`, `uint16 cols`)
   - $N_{\text{anchors}} \times 3$ bytes (`uint8 r`, `uint8 c`, `uint8 value` for matrices $\le 256 \times 256$)
   - For $64 \times 64$ ($4096\text{ B}$ raw, $614$ anchors): $4 + 614 \times 3 = 1846\text{ B}$ (**54.93% saved**)

2. **Packed 1-Bit Occupancy Bitmask Stream (~72.5% saved):**
   ```
   ┌──────────────────┬───────────────────────────────────┬────────────────────────────────────┐
   │  4 B Header      │  ceil(R * C / 8) B Bitmask        │  N_anchors * 1 B Value Stream      │
   │  [rows, cols]    │  (12.5% fixed occupancy bitmap)   │  (~15.0% contiguous uint8 pixels)  │
   └──────────────────┴───────────────────────────────────┴────────────────────────────────────┘
   ```
   - **Occupancy Bitmask:** $\lceil R \cdot C / 8 \rceil$ bytes ($12.5\%$ of raw size; `1` = transmitted anchor, `0` = missing pixel).
   - **Contiguous Anchor Stream:** $N_{\text{anchors}}$ `uint8` intensity values scanned in row-major order where bit $k = 1$.
   - For $64 \times 64$ ($4096\text{ B}$ raw, $614$ anchors): $4 + 512 + 614 = \mathbf{1130\text{ B}}$ (**72.41% wire bandwidth eliminated**; **73.05%** at $588$ uniform anchors).

---

## 3. Mathematical Formulation & Contraction Proof

Let $\Omega = \{0,\dots,R-1\} \times \{0,\dots,C-1\}$ be the pixel lattice, $\mathcal{A} \subset \Omega$ be the set of surviving known anchor pixels ($\mathcal{A} \neq \emptyset$), and $\mathcal{M} = \Omega \setminus \mathcal{A}$ be the missing pixels marked `-1.0`.

### Step 1: Two-Pass Inverse Distance Weighting (IDW) Initialization
To place the initial iterate $X^{(0)}$ inside the contraction basin before solving, each missing pixel $(r, c) \in \mathcal{M}$ is seeded via two IDW passes ($hw = 12$ for global gap filling, then $hw = 4$ for local edge sharpening, with $p = 2$):

$$X^{(0)}_{r,c} = \frac{\displaystyle\sum_{(u,v) \in \mathcal{A} \cap \mathcal{W}_{hw}(r,c)} \frac{I_{u,v}}{d((r,c),(u,v))^p}}{\displaystyle\sum_{(u,v) \in \mathcal{A} \cap \mathcal{W}_{hw}(r,c)} \frac{1}{d((r,c),(u,v))^p}}, \qquad d((r,c),(u,v)) = \sqrt{(r-u)^2 + (c-v)^2}$$

### Step 2: Perona–Malik Anisotropic Conduction Weights
Across the 8-connected neighborhood $\{n(i,j,d)\}_{d=0}^{7}$, directional gradients $|\nabla I|_d = |X_{i,j} - X_{n(i,j,d)}|$ modulate diffusion via the edge-stopping conduction coefficient ($K = 25.0$):

$$g(\nabla I)_d = \frac{1}{1 + \left(\dfrac{|\nabla I|_d}{K}\right)^2}$$

- **Flat regions** ($|\nabla I|_d \ll K$): $g_d \approx 1 \implies$ smooth interpolation across gaps.
- **Structural edges** ($|\nabla I|_d \gg K$): $g_d \approx 0 \implies$ diffusion is blocked across sharp strokes.

### Step 3: $\ell_\infty$ Banach Space Contraction Proof
Directional weights are normalized over valid in-bounds neighbors $d$:

$$w_{i,j,d} = \frac{g_{i,j,d}}{\displaystyle\sum_{d' \in \mathcal{N}_{\text{valid}}(i,j)} g_{i,j,d'}} \quad \Longrightarrow \quad \sum_{d} w_{i,j,d} = 1, \quad w_{i,j,d} > 0$$

Consider the fixed-point operator $T : \mathbb{R}^{|\mathcal{M}|} \to \mathbb{R}^{|\mathcal{M}|}$ on the missing-pixel subspace with anchors $(u, v) \in \mathcal{A}$ held fixed ($X_{u,v} = I_{u,v}$). For any two missing-pixel states $X, Y \in \mathbb{R}^{|\mathcal{M}|}$:

$$|(T X)_{i,j} - (T Y)_{i,j}| = \left|\sum_{n(i,j,d) \in \mathcal{M}} w_{i,j,d}\big(X_{n(i,j,d)} - Y_{n(i,j,d)}\big)\right| \le \left(\sum_{n(i,j,d) \in \mathcal{M}} w_{i,j,d}\right) \|X - Y\|_\infty$$

1. For every missing pixel $(i,j) \in \mathcal{M}$ adjacent to an anchor, $\sum_{n \in \mathcal{M}} w_{i,j,d} = 1 - \sum_{n \in \mathcal{A}} w_{i,j,d} < 1$.
2. Because the 8-connected lattice is connected and $\mathcal{A} \neq \emptyset$, over at most $D \le \max(R, C)$ Gauss–Seidel sweeps every missing pixel couples to $\mathcal{A}$, giving $\|T^D(X) - T^D(Y)\|_\infty \le \rho \|X - Y\|_\infty$ with $\rho < 1$.
3. By the **Banach Fixed-Point Theorem** on the complete metric space $(\mathbb{R}^{|\mathcal{M}|}, \|\cdot\|_\infty)$, $T$ admits a **unique fixed point** and converges geometrically from any initialization.

### Step 4: Gauss–Seidel Successive Over-Relaxation (SOR)
Corrections propagate immediately in-place using $\omega = 1.25$, followed by $[0, 255]$ clamping:

$$X^{(k+1)}_{i,j} = \text{clamp}_{[0,255]}\!\left((1 - \omega) X^{(k)}_{i,j} + \omega \sum_{d=0}^{7} w_{i,j,d}\, X_{n(i,j,d)}\right)$$

Sweeps terminate when $\|X^{(k+1)} - X^{(k)}\|_\infty = \max_{i,j} |X^{(k+1)}_{i,j} - X^{(k)}_{i,j}| < \varepsilon_{\text{tol}}$ (default `1e-3`).

---

## 4. Verified Benchmarks (`./run_demo.sh --ci`)

All results below were verified on the compiled `-O3` binary at **85% target pixel dropout** (`seed=42`, `tol=1e-3`, `max_iter=500`):

### Built-in C Engine Self-Test (`./zeroband --test`)
- **Geometry:** `32×32` synthetic diagram with 3-pixel-wide strokes over a smooth radial gradient (`885 / 1024` pixels dropped = `86.4%`)
- **Result:** Converged in **82** iterations (`‖err‖_∞ = 9.307861e-04`, **12.450 ms**), **RMSE = 18.2913**, **PSNR = 22.8859 dB**

### Multi-Preset Comparison: `--mode uniform` vs. `--mode smart` (Edge-Aware Sampling)

| Preset & Size | Mode | Drop Rate | Raw (B) | Tuple Packet (Saved) | Bitmask Stream (Saved) | PSNR (dB) | Global SSIM | RMSE | MAE | Iters | C Time (ms) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `diagram (64×64)` | `uniform` | 85.64% | 4096 | 1768 B (56.84%) | 1104 B (**73.05%**) | 15.2847 | 0.7812 | 43.8839 | 19.2329 | 406 | 181.865 |
| `diagram (64×64)` | `smart` | 85.01% | 4096 | 1846 B (54.93%) | 1130 B (**72.41%**) | **20.7604** (`+5.4757`) | **0.9447** (`+0.1636`) | **23.3626** | **9.8181** | **297** | **117.131** |
| `diagram (128×128)` | `uniform` | 85.22% | 16384 | 7270 B (55.63%) | 4474 B (**72.69%**) | 20.1204 | 0.9359 | 25.1489 | 7.7470 | 116 | 202.047 |
| `diagram (128×128)` | `smart` | 85.00% | 16384 | 7378 B (54.97%) | 4510 B (**72.47%**) | **26.2953** (`+6.1749`) | **0.9848** (`+0.0489`) | **12.3531** | **2.4040** | 136 | 237.291 |
| `circuit (64×64)` | `uniform` | 85.64% | 4096 | 1768 B (56.84%) | 1104 B (**73.05%**) | 12.8514 | 0.6407 | 58.0725 | 27.7425 | 311 | 131.997 |
| `circuit (64×64)` | `smart` | 85.01% | 4096 | 1846 B (54.93%) | 1130 B (**72.41%**) | **15.1112** (`+2.2598`) | **0.8083** (`+0.1676`) | **44.7691** | **19.1938** | 500 | 208.568 |
| `geometry (64×64)` | `uniform` | 85.64% | 4096 | 1768 B (56.84%) | 1104 B (**73.05%**) | 15.9621 | 0.8150 | 40.5917 | 19.3722 | 444 | 188.009 |
| `geometry (64×64)` | `smart` | 85.01% | 4096 | 1846 B (54.93%) | 1130 B (**72.41%**) | **19.2933** (`+3.3312`) | **0.9204** (`+0.1054`) | **27.6615** | **11.9718** | **256** | **112.139** |

---

## 5. Reproducing the Demo & Viewing Visual Comparisons

### One-Command Full Showcase
```bash
# Interactive showcase with real-time split-screen ANSI convergence animation
./run_demo.sh

# Instant non-interactive CI verification (skips 25ms/frame animation delay)
./run_demo.sh --ci
```

### Custom CLI Usage
```bash
# Live ANSI animation on a 64x64 educational diagram using the real .zbf binary wire packet (1130 bytes)
python3 zeroband_cli.py --preset diagram --size 64 --drop 0.85 --mode smart --wire --live

# Compare uniform vs. smart on a 128x128 circuit schematic
python3 zeroband_cli.py --preset circuit --size 128 --drop 0.85 --benchmark

# Reconstruct a packed 1-bit bitmask binary .zbf packet directly in the C engine
./zeroband --input cli_packet.zbf --output restored.txt

# Reconstruct an external grayscale image (native PGM P2/P5 or PNG/JPEG with Pillow)
python3 zeroband_cli.py --image sample.pgm --drop 0.85 --mode smart
```

### Generated 3-Panel Visual Comparisons
Each run exports side-by-side 3-panel comparisons (**Ground Truth** | **15% Sparse Payload with red dropped pixels** | **ZeroBand Reconstructed Output**):
- [`comparison_uniform.png`](comparison_uniform.png) / [`comparison_uniform.ppm`](comparison_uniform.ppm) (`776×256` RGB)
- [`comparison_smart.png`](comparison_smart.png) / [`comparison_smart.ppm`](comparison_smart.ppm) (`776×256` RGB)

