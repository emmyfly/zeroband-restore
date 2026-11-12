#!/usr/bin/env bash
# ==============================================================================
# ZeroBand-Restore — One-Command Hackathon Showcase & CI Verification Script
# Theme: AI for Zero-Bandwidth & Localized Learning (Wale University Hackathon)
#
# Usage:
#   ./run_demo.sh        # Interactive demo with live ANSI split-screen animation
#   ./run_demo.sh --ci   # Fast non-interactive CI mode (skips usleep animation)
# ==============================================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

CI_MODE=0
for arg in "$@"; do
    case "$arg" in
        --ci)
            CI_MODE=1
            ;;
        -h|--help)
            echo "Usage: $0 [--ci]"
            echo "  --ci    Skip live animation delay (usleep) for instant verification."
            exit 0
            ;;
        *)
            echo "Unknown argument: $arg" >&2
            echo "Usage: $0 [--ci]" >&2
            exit 1
            ;;
    esac
done

# ANSI styling
C_RST="\033[0m"
C_BOLD="\033[1m"
C_CYN="\033[36m"
C_GRN="\033[32m"
C_YEL="\033[33m"

banner() {
    local title="$1"
    printf "\n${C_BOLD}${C_CYN}══════════════════════════════════════════════════════════════════════════════${C_RST}\n"
    printf "${C_BOLD}${C_YEL}  %s${C_RST}\n" "$title"
    printf "${C_BOLD}${C_CYN}══════════════════════════════════════════════════════════════════════════════${C_RST}\n\n"
}

# ==============================================================================
# Stage 1: C Engine Compilation & Self-Test
# ==============================================================================
banner "STAGE 1/4: C Engine Compilation & Self-Test"
echo "Compiling zeroband_engine.c with gcc -O3 -Wall..."
gcc -O3 -Wall zeroband_engine.c -o zeroband -lm
printf "${C_GRN}✓ Compiled ./zeroband cleanly (zero errors).${C_RST}\n\n"

./zeroband --test

# ==============================================================================
# Stage 2: Live Split-Screen ANSI Reconstruction (64x64 Smart Mode)
# ==============================================================================
banner "STAGE 2/4: Split-Screen ANSI Reconstruction (64x64, 85% Dropout, Smart Mode, .zbf Wire)"
if [ "$CI_MODE" -eq 1 ]; then
    echo "[--ci] Skipping --live usleep animation delay for fast verification..."
    python3 zeroband_cli.py --preset diagram --size 64 --drop 0.85 --mode smart --wire
else
    python3 zeroband_cli.py --preset diagram --size 64 --drop 0.85 --mode smart --wire --live
fi

# ==============================================================================
# Stage 3: Multi-Preset Uniform vs. Smart Benchmark Table
# ==============================================================================
banner "STAGE 3/4: Multi-Preset Uniform vs. Smart Benchmark (85% Dropout)"
python3 zeroband_cli.py --preset circuit  --size 64  --drop 0.85 --benchmark
python3 zeroband_cli.py --preset geometry --size 64  --drop 0.85 --benchmark
python3 zeroband_cli.py --preset diagram  --size 128 --drop 0.85 --benchmark
python3 zeroband_cli.py --preset diagram  --size 64  --drop 0.85 --benchmark

# ==============================================================================
# Stage 4: Artifact Verification
# ==============================================================================
banner "STAGE 4/4: Output & Visual Comparison Artifact Verification"

REQUIRED_FILES=(
    "zeroband"
    "cli_packet.zbf"
    "test_degraded.txt"
    "test_restored.txt"
    "comparison_uniform.ppm"
    "comparison_smart.ppm"
    "comparison_uniform.png"
    "comparison_smart.png"
)

for f in "${REQUIRED_FILES[@]}"; do
    if [ ! -s "$f" ]; then
        printf "Error: expected non-empty artifact '%s' was not generated.\n" "$f" >&2
        exit 1
    fi
done

python3 - <<'EOF'
import os
try:
    from PIL import Image
    has_pil = True
except ImportError:
    has_pil = False

artifacts = [
    "comparison_uniform.png",
    "comparison_smart.png",
    "comparison_uniform.ppm",
    "comparison_smart.ppm",
]
for path in artifacts:
    size_kb = os.path.getsize(path) / 1024.0
    dims = ""
    if has_pil:
        with Image.open(path) as im:
            dims = f" | {im.width}x{im.height} {im.mode}"
    print(f"  ✓ {path:<24s} ({size_kb:6.1f} KB{dims})")
print(f"  ✓ {'cli_packet.zbf':<24s} ({os.path.getsize('cli_packet.zbf'):6d} bytes packed 1-bit wire packet)")
EOF

echo ""
echo "Running automated unit & integration tests..."
python3 -m unittest discover -s tests -v

printf "\n${C_BOLD}${C_GRN}✓ ZeroBand-Restore showcase verification passed cleanly.${C_RST}\n"

