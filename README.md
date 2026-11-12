# ZeroBand-Restore

**Wale Lab NextGen AI Hackathon — Track 1: "AI for Zero-Bandwidth & Localized Learning"**  
**Repository:** [https://github.com/emmyfly/zeroband-restore](https://github.com/emmyfly/zeroband-restore)  
**Live Interactive Web Prototype:** [https://emmyfly.github.io/zeroband-restore/](https://emmyfly.github.io/zeroband-restore/)

> Reconstructing 85%-dropped visual educational payloads completely offline on low-power edge devices using pure C99 and browser-native fixed-point mathematics — **zero cloud inference, zero neural weights, zero external dependencies.**

---

## 🏆 Hackathon Submission Criteria Quick Access

| # | Hackathon Criterion | Direct Access / Verification Link | Description & Highlights |
|:---:|---|---|---|
| **1** | **Repository Link** | [**`github.com/emmyfly/zeroband-restore`**](https://github.com/emmyfly/zeroband-restore) | Main public repository with all source code, tests, wire protocol, and docs. |
| **2** | **README File** | [**`README.md`**](README.md) | Exhaustive documentation: Banach space contraction proof, bitmask protocol, benchmarks, and reproduction steps. |
| **3** | **Source Code** | • [`zeroband_engine.c`](zeroband_engine.c) (Pure C99 solver)<br>• [`zeroband_cli.py`](zeroband_cli.py) (Python CLI & `.zbf` serializer)<br>• [`index.html`](index.html) (Client-side Canvas workbench)<br>• [`tests/test_zeroband.py`](tests/test_zeroband.py) (Automated test suite) | Clean, modular, production-grade code with **zero external dependencies**. Full parity between C, Python, and JavaScript. |
| **4** | **Instructions** | [**Quickstart Instructions**](#quickstart-instructions) | Step-by-step commands to build with `gcc`, run one-command demo (`./run_demo.sh`), execute test suite, and launch the web UI. |
| **5** | **Demo Evidence & Video** | • 🌐 **[Live Working Prototype](https://emmyfly.github.io/zeroband-restore/)**<br>• 🎬 **[Demo Video (`demo_video.mp4`)](assets/demo_video.mp4)**<br>• 🖼️ **[Live Convergence Animation (`.gif`)](assets/demo_convergence.gif)**<br>• 🖥️ ANSI Split-Screen Terminal Showcase (`./run_demo.sh`) | Visual evidence in four forms: interactive browser app, recorded MP4 video, animated convergence GIF, and terminal telemetry UI. |
| **6** | **Dataset Sources** | [`dataset/`](dataset/) & [**Dataset Documentation**](dataset/README.md) | Standard educational STEM visual aids (`diagram`, `circuit`, `geometry`), PGM (`P2`/`P5`), PNGs, and synthetic C gradient test patterns. |
| **7** | **Environment Configurations** | [**Environment Configurations**](#environment-configurations) | Detailed specs: GCC 9+ (`-O3 -Wall -lm`), Python 3.8+, modern browser, Linux/macOS/WSL. Zero pip packages required; automated GitHub Actions CI. |
| **8** | **Ease of Accessibility** | Instant 1-click execution in browser or 1-command build in terminal; runs offline on air-gapped low-power hardware (Raspberry Pi, old laptops). | Evaluators can test with zero installation via GitHub Pages or clone and run in seconds. |

---

## 🎬 Live Convergence Demo & Visual Evidence

Judges can watch the Banach fixed-point contraction converge in real time below (or interact with the live solver at [https://emmyfly.github.io/zeroband-restore/](https://emmyfly.github.io/zeroband-restore/)):

![ZeroBand Live Convergence Demo](assets/demo_convergence.gif)

*Figure: Side-by-side reconstruction across successive Gauss–Seidel SOR iterations. Left: Ground Truth educational diagram. Middle: Zero-bandwidth transmitted wire payload (85% dropped pixels marked in red, 15% surviving anchors). Right: Banach fixed-point reconstruction converging to **20.76 dB PSNR / 0.9447 SSIM**.*

- 🎬 **MP4 Video File:** Available directly in the repository at [`assets/demo_video.mp4`](assets/demo_video.mp4).
- 🌐 **Interactive Web Workbench:** Hosted live at [https://emmyfly.github.io/zeroband-restore/](https://emmyfly.github.io/zeroband-restore/).

---

## 1. System Architecture

ZeroBand-Restore decomposes transmission and reconstruction into a **Zero-Bandwidth Edge Encoder** (intelligent feature-aware sampling and 1-bit wire bitmask packaging) and an **Offline Anisotropic Contraction Decoder** (pure C99 numerical engine with live ANSI telemetry):

```
┌─────────────────────────────────┐      Packed 1-Bit Wire Packet (.zbf)       ┌─────────────────────────────────┐
│     Sender / Low-BW Teacher     │ ─────────────────────────────────────────► │      Offline Edge Learner       │
│     zeroband_cli.py             │       72.41% Raw Payload Eliminated        │      ./zeroband (C Engine)      │
│  • STEM Presets & PGM/PNG Load  │                                            │  • Two-Pass IDW Basin Seed      │
│  • Smart Edge-Aware Sampling    │                                            │  • Perona-Malik Conduction g(∇I)│
│  • 1-Bit Bitmask Serializer     │                                            │  • Gauss-Seidel SOR (ω = 1.25)  │
│  • SSIM / PSNR & 3-Panel Export │ ◄───────────────────────────────────────── │  • Real-Time ANSI Telemetry UI  │
└─────────────────────────────────┘           Reconstructed ASCII/PGM          └─────────────────────────────────┘
```

### Source Code Organization

| File | Language | Purpose & Functionality |
|---|---|---|
| [`zeroband_engine.c`](zeroband_engine.c) | C99 | Core numerical solver. Bare-metal Two-Pass IDW, Perona–Malik conduction tensor, Gauss–Seidel SOR with $[0, 255]$ projection, `.zbf` binary decoder, and `--live` split-screen ANSI dashboard. |
| [`zeroband_cli.py`](zeroband_cli.py) | Python 3 | Orchestration CLI. Educational diagram generators, pure-Python Netpbm PGM (`P2`/`P5`) and PIL loader, Smart Edge-Aware sampler, wire packet serializer (`.zbf`), and SSIM/PSNR evaluator. |
| [`index.html`](index.html) | HTML5 / JS | Self-contained client-side web application. Mirrors exact numerical pipeline in JavaScript `Float32Array`/`Uint8Array` with 3-canvas workbench, interactive dropout slider, and file drag-and-drop. |
| [`run_demo.sh`](run_demo.sh) | Bash | Automated showcase script. Compiles C engine, runs live split-screen terminal animation, executes multi-preset benchmark suite, and validates visual artifacts. |
| [`tests/test_zeroband.py`](tests/test_zeroband.py) | Python 3 | 7 automated unit and regression tests (wire roundtrip, non-square matrices, PGM loaders, mathematical bounds, and smart mode validation). |
| [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | YAML | Continuous Integration pipeline running on every commit across GCC and Python environments. |

---

## 2. Zero-Bandwidth Bitmask Wire Protocol

Transmitting an uncompressed $R \times C$ 8-bit grayscale educational diagram requires $R \cdot C$ bytes. At an 85% dropout rate ($15\%$ surviving anchors), ZeroBand-Restore implements two compact wire encodings:

```
Uncompressed 64x64 Raw Frame: 4,096 Bytes
═════════════════════════════════════════════════════════════════════════════════════════

1. Sparse Coordinate Tuple Packet: 1,846 Bytes (54.93% Bandwidth Eliminated)
┌───────────────┬────────────────────────────────────────────────────────────────────────┐
│ 4-Byte Header │ N_anchors × 3 Bytes (row uint8, col uint8, value uint8)               │
└───────────────┴────────────────────────────────────────────────────────────────────────┘

2. Packed 1-Bit Occupancy Bitmask Stream (.zbf): 1,130 Bytes (72.41% Bandwidth Eliminated)
┌───────────────┬──────────────────────────────────┬─────────────────────────────────────┐
│ 4-Byte Header │ ceil(R * C / 8) Bytes Bitmask    │ N_anchors × 1 Byte Values           │
│ [rows, cols]  │ (12.5% fixed occupancy bitmap)   │ (~15.0% contiguous uint8 stream)    │
└───────────────┴──────────────────────────────────┴─────────────────────────────────────┘
```

- **Wire Savings:** For a standard $64 \times 64$ educational diagram, raw size is $4096\text{ B}$. The packed bitmask packet requires only **1130 bytes** ($4\text{ B}$ header $+$ $512\text{ B}$ bitmask $+$ $614\text{ B}$ values), eliminating **72.41%** of the raw wire payload.
- **Native C & JS Decoding:** The `.zbf` wire stream is decoded directly into memory in both `zeroband_engine.c` and `index.html` with zero external decompression libraries.

---

## 3. Mathematical Formulation & Contraction Proof

Let $\Omega = \{0,\dots,R-1\} \times \{0,\dots,C-1\}$ be the pixel lattice, $\mathcal{A} \subset \Omega$ be the set of surviving transmitted anchor pixels ($\mathcal{A} \neq \emptyset$), and $\mathcal{M} = \Omega \setminus \mathcal{A}$ be the missing pixels marked `-1.0`.

### Step 1: Two-Pass Inverse Distance Weighting (IDW) Basin Seeding
To place the initial iterate $X^{(0)}$ inside the contraction basin, missing pixels $(r, c) \in \mathcal{M}$ are initialized via two successive IDW passes ($hw = 12$ for global gap filling, then $hw = 4$ for local structural sharpening, with $p = 2$):

$$X^{(0)}_{r,c} = \frac{\displaystyle\sum_{(u,v) \in \mathcal{A} \cap \mathcal{W}_{hw}(r,c)} \frac{I_{u,v}}{d((r,c),(u,v))^p}}{\displaystyle\sum_{(u,v) \in \mathcal{A} \cap \mathcal{W}_{hw}(r,c)} \frac{1}{d((r,c),(u,v))^p}}, \qquad d((r,c),(u,v)) = \sqrt{(r-u)^2 + (c-v)^2}$$

### Step 2: Perona–Malik Anisotropic Conduction Weights
Across the 8-connected neighborhood $\{n(i,j,d)\}_{d=0}^{7}$, directional gradients $|\nabla I|_d = |X_{i,j} - X_{n(i,j,d)}|$ modulate diffusion via the edge-stopping conduction coefficient ($K = 25.0$):

$$g(\nabla I)_d = \frac{1}{1 + \left(\dfrac{|\nabla I|_d}{K}\right)^2}$$

- **Flat visual regions** ($|\nabla I|_d \ll K$): $g_d \approx 1 \implies$ isotropic smoothing across gaps.
- **Structural diagram strokes** ($|\nabla I|_d \gg K$): $g_d \approx 0 \implies$ diffusion across edge boundaries is arrested, preserving line sharpness.

### Step 3: $\ell_\infty$ Banach Space Contraction Proof
Directional weights are normalized over valid in-bounds neighbors:

$$w_{i,j,d} = \frac{g_{i,j,d}}{\displaystyle\sum_{d' \in \mathcal{N}_{\text{valid}}(i,j)} g_{i,j,d'}} \quad \Longrightarrow \quad \sum_{d} w_{i,j,d} = 1, \quad w_{i,j,d} > 0$$

Consider the fixed-point operator $T : \mathbb{R}^{|\mathcal{M}|} \to \mathbb{R}^{|\mathcal{M}|}$ on the missing-pixel subspace with anchor pixels held strictly constant ($X_{u,v} = I_{u,v}$ for all $(u,v) \in \mathcal{A}$). For any two missing-pixel configurations $X, Y \in \mathbb{R}^{|\mathcal{M}|}$:

$$|(T X)_{i,j} - (T Y)_{i,j}| = \left|\sum_{n(i,j,d) \in \mathcal{M}} w_{i,j,d}\big(X_{n(i,j,d)} - Y_{n(i,j,d)}\big)\right| \le \left(\sum_{n(i,j,d) \in \mathcal{M}} w_{i,j,d}\right) \|X - Y\|_\infty$$

1. For every missing pixel $(i,j) \in \mathcal{M}$ adjacent to at least one anchor, $\sum_{n \in \mathcal{M}} w_{i,j,d} = 1 - \sum_{n \in \mathcal{A}} w_{i,j,d} < 1$.
2. Because the 8-connected lattice is connected and $\mathcal{A} \neq \emptyset$, the operator over $D \le \max(R, C)$ Gauss–Seidel sweeps satisfies $\|T^D(X) - T^D(Y)\|_\infty \le \rho \|X - Y\|_\infty$ with $\rho < 1$.
3. By the **Banach Fixed-Point Theorem** on the complete metric space $(\mathbb{R}^{|\mathcal{M}|}, \|\cdot\|_\infty)$, $T$ admits a **unique fixed point** and converges geometrically from any initialization.

### Step 4: Successive Over-Relaxation (SOR) with Convex Projection
Corrections propagate immediately in-place using over-relaxation parameter $\omega = 1.25$, projected onto valid intensity bounds $[0, 255]$:

$$X^{(k+1)}_{i,j} = \text{clamp}_{[0,255]}\!\left((1 - \omega) X^{(k)}_{i,j} + \omega \sum_{d=0}^{7} w_{i,j,d}\, X_{n(i,j,d)}\right)$$

Sweeps terminate deterministically when $\|X^{(k+1)} - X^{(k)}\|_\infty < 10^{-3}$.

---

## 4. Empirical Benchmarks (Verified `./run_demo.sh --ci`)

All benchmarks below were executed on the compiled `-O3` C binary at an **85% target pixel dropout** (`seed=42`, `tol=1e-3`, `max_iter=500`):

### Built-in C Engine Self-Test (`./zeroband --test`)
- **Geometry:** $32 \times 32$ synthetic diagram with 3-pixel-wide strokes over a smooth radial gradient ($885 / 1024$ pixels dropped = **86.4% dropout**).
- **Result:** Converged in **82** iterations (`‖err‖_∞ = 9.307861e-04`, **12.45 ms**), **RMSE = 18.2913**, **PSNR = 22.8859 dB**.

### Multi-Preset Comparison: Uniform vs. Smart Edge-Aware Sampling

| Preset & Resolution | Sampling Mode | Dropout Rate | Raw Size | Tuple Packet (Savings) | Bitmask Stream (Savings) | PSNR (dB) | Global SSIM | RMSE | MAE | Iterations | C Solve Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `diagram (64×64)` | `uniform` | 85.64% | 4096 B | 1768 B (56.8%) | 1104 B (**73.05%**) | 15.2847 | 0.7812 | 43.8839 | 19.2329 | 406 | 181.8 ms |
| `diagram (64×64)` | `smart` | 85.01% | 4096 B | 1846 B (54.9%) | 1130 B (**72.41%**) | **20.7604** (`+5.48`) | **0.9447** (`+0.1636`) | **23.3626** | **9.8181** | **297** | **117.1 ms** |
| `diagram (128×128)` | `uniform` | 85.22% | 16384 B | 7270 B (55.6%) | 4474 B (**72.69%**) | 20.1204 | 0.9359 | 25.1489 | 7.7470 | 116 | 202.0 ms |
| `diagram (128×128)` | `smart` | 85.00% | 16384 B | 7378 B (55.0%) | 4510 B (**72.47%**) | **26.2953** (`+6.17`) | **0.9848** (`+0.0489`) | **12.3531** | **2.4040** | 136 | 237.3 ms |
| `circuit (64×64)` | `uniform` | 85.64% | 4096 B | 1768 B (56.8%) | 1104 B (**73.05%**) | 12.8514 | 0.6407 | 58.0725 | 27.7425 | 311 | 132.0 ms |
| `circuit (64×64)` | `smart` | 85.01% | 4096 B | 1846 B (54.9%) | 1130 B (**72.41%**) | **15.1112** (`+2.26`) | **0.8083** (`+0.1676`) | **44.7691** | **19.1938** | 500 | 208.6 ms |
| `geometry (64×64)` | `uniform` | 85.64% | 4096 B | 1768 B (56.8%) | 1104 B (**73.05%**) | 15.9621 | 0.8150 | 40.5917 | 19.3722 | 444 | 188.0 ms |
| `geometry (64×64)` | `smart` | 85.01% | 4096 B | 1846 B (54.9%) | 1130 B (**72.41%**) | **19.2933** (`+3.33`) | **0.9204** (`+0.1054`) | **27.6615** | **11.9718** | **256** | **112.1 ms** |

---

## 5. Dataset Sources & Educational Benchmarks

All test datasets are stored in [`dataset/`](dataset/) with documentation in [`dataset/README.md`](dataset/README.md):

1. **Procedural STEM Visual Aids:**
   - **`diagram` (Systems Architecture):** Hierarchical compute modules, control buses, and central node (simulating CS/engineering visual courseware).
   - **`circuit` (Electrical Engineering):** Integrated Circuit (IC) die, power/ground rails, Manhattan traces, and solder pad terminals.
   - **`geometry` (Euclidean Geometry):** Inscribed polygons, concentric circles, and intersecting bisecting diagonal vectors.
2. **Standard File Formats:**
   - **Netpbm PGM (`P2` ASCII / `P5` Binary):** Zero-dependency pure-Python parser handles arbitrary header comments and 8-bit/16-bit depths.
   - **PNG / JPEG / WebP:** Handled via Python Pillow or browser drag-and-drop into `index.html`.
3. **Synthetic Numerical Benchmark:**
   - Standalone C self-test pattern with 3-pixel-wide strokes over quadratic radial intensity gradient.

---

## 6. Quickstart Instructions

### Option A: One-Command Live Showcase (Recommended)
```bash
# Clone the repository
git clone https://github.com/emmyfly/zeroband-restore.git
cd zeroband-restore

# Run interactive showcase with live ANSI split-screen telemetry
chmod +x run_demo.sh
./run_demo.sh

# Run fast CI verification (skips terminal animation delay)
./run_demo.sh --ci
```

### Option B: Run Automated Unit Tests
```bash
# Execute 7 comprehensive regression tests
python3 -m unittest discover -s tests -v
```

### Option C: Interactive Browser Prototype
- Open `https://emmyfly.github.io/zeroband-restore/` in any modern browser.
- Or open the local file directly: `firefox index.html` / `google-chrome index.html`.
- Drag and drop any image, toggle between Smart and Uniform mode, adjust the dropout slider from 50% to 95%, and download `.zbf` packets or 3-panel comparison PNGs.

### Option D: Manual Compilation & CLI Usage
```bash
# Compile bare-metal C engine with -O3 optimizations
gcc -O3 -Wall zeroband_engine.c -o zeroband -lm

# Reconstruct a 64x64 diagram with live split-screen ANSI animation
python3 zeroband_cli.py --preset diagram --size 64 --drop 0.85 --mode smart --wire --live

# Benchmark Smart vs Uniform sampling on a 128x128 circuit schematic
python3 zeroband_cli.py --preset circuit --size 128 --drop 0.85 --benchmark

# Reconstruct a custom dataset file (Netpbm PGM or PNG)
python3 zeroband_cli.py --image dataset/circuit_64.pgm --drop 0.85 --mode smart
```

---

## 7. Environment Configurations

| Layer | Specification | Verified Versions | Notes |
|---|---|---|---|
| **Operating System** | Linux, macOS, Windows (WSL2 / MinGW) | Ubuntu 22.04 / 24.04 LTS, macOS Sequoia, Debian 12 | POSIX terminal APIs (`ioctl`, `TIOCGWINSZ`) auto-fallback cleanly on non-TTY environments. |
| **C Compiler** | GCC 9.0+ or Clang 10+ | GCC 14.3.0 (`gcc -O3 -Wall zeroband_engine.c -o zeroband -lm`) | Standard C99. Standard library only (`stdio.h`, `stdlib.h`, `string.h`, `math.h`, `time.h`, `unistd.h`). |
| **Python Runtime** | Python 3.8+ | Python 3.8, 3.10, 3.12, 3.14 | **Zero mandatory third-party pip dependencies.** Pure standard library (`math`, `random`, `struct`, `subprocess`, `time`). Optional: `Pillow` for PNG export. |
| **Web Environment** | Evergreen HTML5 Web Browsers | Chrome 120+, Firefox 125+, Safari 17+, Edge 120+ | **Zero CDN / npm dependencies.** Vanilla JS TypedArrays (`Float32Array`, `Uint8Array`) and HTML5 2D Canvas. |
| **CI Automation** | GitHub Actions | `ubuntu-latest` | Automated workflow (`.github/workflows/ci.yml`) compiles C engine, runs test suite, and verifies `./run_demo.sh --ci`. |
| **Hardware Footprint** | Low-power edge devices (Raspberry Pi, legacy laptops) | x86_64, ARM64 | Memory consumption < 4 MB RAM; solve times < 250 ms on single-core CPU. |

---

## 8. Visual Evidence Artifacts

Each run outputs high-resolution 3-panel comparison images:
- [`comparison_smart.png`](comparison_smart.png) (Smart Edge-Aware Mode: Ground Truth \| 15% Wire Payload \| Reconstructed Diagram)
- [`comparison_uniform.png`](comparison_uniform.png) (Uniform Dropout Mode)
- [`assets/demo_convergence.gif`](assets/demo_convergence.gif) (Animated step-by-step Gauss–Seidel SOR convergence)
- [`assets/demo_video.mp4`](assets/demo_video.mp4) (H.264 video demonstration)
