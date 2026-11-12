#!/usr/bin/env python3
"""
ZeroBand-Restore — Zero-Dependency Unit & Integration Test Suite

Verifies:
  1. Pure-Python ASCII matrix & packed 1-bit bitmask (.zbf) wire encoding
  2. Native PGM (P2 ASCII / P5 binary 8-bit & 16-bit) parsing with comments
  3. Non-square matrix reconstruction through the compiled ./zeroband C binary
  4. End-to-end .zbf binary wire transmission -> C engine decoding -> PSNR/SSIM
  5. Smart Edge-Aware sampling superiority over Uniform Random at 85% dropout
  6. Constant-field edge case (PSNR == 99.99 dB, SSIM == 1.0) and CLI error guards
"""

import os
import subprocess
import sys
import tempfile
import unittest

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_DIR)

import zeroband_cli as zb  # noqa: E402


class TestZeroBandRestore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = os.path.join(REPO_DIR, "zeroband")
        if not (os.path.isfile(cls.engine) and os.access(cls.engine, os.X_OK)):
            subprocess.run(
                ["gcc", "-O3", "-Wall", "zeroband_engine.c", "-o", "zeroband", "-lm"],
                cwd=REPO_DIR,
                check=True,
            )

    def test_ascii_roundtrip(self):
        mat = [[0.0, -1.0, 127.5], [255.0, 42.125, -1.0]]
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "mat.txt")
            zb.write_ascii_matrix(mat, path)
            loaded = zb.read_ascii_matrix(path)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(len(loaded[0]), 3)
            self.assertEqual(loaded[0][1], zb.SENTINEL)
            self.assertAlmostEqual(loaded[1][1], 42.125, places=3)

    def test_zbf_wire_size_and_c_decoding(self):
        # 64x64 diagram wire round-trip
        gt = zb.generate_preset("diagram", size=64)
        degraded, anchors = zb.apply_compression(gt, drop_rate=0.85, mode="smart", seed=42)
        stats = zb.compute_payload_stats(64, 64, anchors)
        self.assertEqual(stats["raw_bytes"], 64 * 64)
        self.assertEqual(stats["bitmask_header_bytes"], 512)
        self.assertEqual(stats["bitmask_bytes"], 4 + 512 + anchors)

        with tempfile.TemporaryDirectory() as tmp:
            zbf_path = os.path.join(tmp, "pkt.zbf")
            rest_path = os.path.join(tmp, "rest.txt")
            written = zb.write_zbf_packet(degraded, zbf_path)
            self.assertEqual(written, stats["bitmask_bytes"])
            self.assertEqual(os.path.getsize(zbf_path), stats["bitmask_bytes"])

            tel = zb.run_c_engine(self.engine, zbf_path, rest_path, tol=1e-3, max_iter=500)
            self.assertEqual(tel["returncode"], 0)
            self.assertIsNotNone(tel["iters"])
            restored = zb.read_ascii_matrix(rest_path)
            metrics = zb.compute_metrics(gt, restored)
            self.assertGreater(metrics["psnr"], 20.0)
            self.assertGreater(metrics["ssim"], 0.92)

        # Non-byte-aligned pixel count (50x50 = 2500 bits -> 313 bitmap bytes)
        gt50 = zb.generate_preset("geometry", size=50)
        deg50, anc50 = zb.apply_compression(gt50, drop_rate=0.85, mode="smart", seed=42)
        stats50 = zb.compute_payload_stats(50, 50, anc50)
        self.assertEqual(stats50["bitmask_header_bytes"], 313)
        with tempfile.TemporaryDirectory() as tmp:
            zbf50 = os.path.join(tmp, "pkt50.zbf")
            rest50 = os.path.join(tmp, "rest50.txt")
            self.assertEqual(zb.write_zbf_packet(deg50, zbf50), stats50["bitmask_bytes"])
            tel50 = zb.run_c_engine(self.engine, zbf50, rest50)
            self.assertEqual(tel50["returncode"], 0)

    def test_pgm_p2_and_p5_loaders(self):
        rows, cols = 20, 32  # intentionally non-square
        pixels = [int((r * 7 + c * 5) % 256) for r in range(rows) for c in range(cols)]

        with tempfile.TemporaryDirectory() as tmp:
            p2 = os.path.join(tmp, "img_p2.pgm")
            p5 = os.path.join(tmp, "img_p5.pgm")
            p5_16 = os.path.join(tmp, "img_p5_16.pgm")

            with open(p2, "w", encoding="ascii") as f:
                f.write(f"P2\n# header comment\n{cols} {rows}\n# maxval comment\n255\n")
                f.write(" ".join(str(p) for p in pixels) + "\n")

            with open(p5, "wb") as f:
                f.write(f"P5\n# binary 8-bit\n{cols} {rows}\n255\n".encode("ascii"))
                f.write(bytes(pixels))

            with open(p5_16, "wb") as f:
                f.write(f"P5\n{cols} {rows}\n65535\n".encode("ascii"))
                for p in pixels:
                    v16 = int(round(p * 65535 / 255))
                    f.write(v16.to_bytes(2, "big"))

            for path in (p2, p5, p5_16):
                loaded = zb.load_grayscale_image(path)
                self.assertEqual(len(loaded), rows)
                self.assertEqual(len(loaded[0]), cols)
                self.assertAlmostEqual(loaded[3][7], float(pixels[3 * cols + 7]), delta=0.05)

    def test_nonsquare_reconstruction_and_ppm_export(self):
        rows, cols = 32, 48
        gt = [[40.0 + 160.0 * (r / (rows - 1)) for c in range(cols)] for r in range(rows)]
        degraded, _ = zb.apply_compression(gt, drop_rate=0.80, mode="uniform", seed=42)

        with tempfile.TemporaryDirectory() as tmp:
            deg_path = os.path.join(tmp, "deg.txt")
            rest_path = os.path.join(tmp, "rest.txt")
            ppm_path = os.path.join(tmp, "cmp.ppm")
            zb.write_ascii_matrix(degraded, deg_path)
            zb.run_c_engine(self.engine, deg_path, rest_path)
            restored = zb.read_ascii_matrix(rest_path)
            metrics = zb.compute_metrics(gt, restored)
            self.assertGreater(metrics["psnr"], 28.0)
            self.assertGreater(metrics["ssim"], 0.98)

            zb.export_comparison(gt, degraded, restored, ppm_path)
            self.assertTrue(os.path.getsize(ppm_path) > 100)
            with open(ppm_path, "rb") as f:
                self.assertTrue(f.read(3) == b"P6\n")

    def test_smart_beats_uniform_on_diagram(self):
        gt = zb.generate_preset("diagram", size=64)
        with tempfile.TemporaryDirectory() as tmp:
            results = {}
            for mode in ("uniform", "smart"):
                deg, _ = zb.apply_compression(gt, drop_rate=0.85, mode=mode, seed=42)
                dpath = os.path.join(tmp, f"{mode}.txt")
                rpath = os.path.join(tmp, f"{mode}_out.txt")
                zb.write_ascii_matrix(deg, dpath)
                zb.run_c_engine(self.engine, dpath, rpath)
                results[mode] = zb.compute_metrics(gt, zb.read_ascii_matrix(rpath))

            self.assertGreater(results["smart"]["psnr"], results["uniform"]["psnr"] + 3.0)
            self.assertGreater(results["smart"]["ssim"], results["uniform"]["ssim"] + 0.10)

    def test_constant_matrix_perfect_metrics(self):
        gt = [[128.0] * 16 for _ in range(16)]
        m = zb.compute_metrics(gt, gt)
        self.assertEqual(m["mse"], 0.0)
        self.assertEqual(m["psnr"], 99.99)
        self.assertAlmostEqual(m["ssim"], 1.0, places=6)

    def test_invalid_cli_flags_rejected(self):
        self.assertEqual(zb.main(["--drop", "1.2"]), 1)
        self.assertEqual(zb.main(["--size", "4"]), 1)
        proc = subprocess.run([self.engine, "--unknown-flag"], capture_output=True)
        self.assertNotEqual(proc.returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
