"""Recreate the ten-second score and mix in a new, independent directory.

Run at repository or extracted audio bundle root. See docs/06-sound.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = json.loads((ROOT / "src/audio/inputs.json").read_text(encoding="utf-8"))


def sha256(file: Path) -> str:
    digest = hashlib.sha256()
    with file.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, default=ROOT / "assets", help="assets directory in the Audio package")
    parser.add_argument("--out", type=Path, required=True, help="a NEW folder for the rebuild (about 200 MB)")
    parser.add_argument("--check", action="store_true", help="also require the exact original PCM file hash")
    opts = parser.parse_args()
    source = opts.assets.resolve()
    dest = opts.out.resolve()
    if dest.exists() or dest.is_relative_to(source) or opts.out.is_symlink():
        parser.error("Use a new output path outside the input assets.")
    # Only known audio inputs are read. No Python code from the asset directory is run.
    ready = []
    for relative, fingerprint in EXPECTED["assets"].items():
        src = source / relative
        if not src.resolve().is_relative_to(source) or not src.is_file() or src.is_symlink() or sha256(src) != fingerprint:
            parser.error(f"Missing or changed asset: {relative}. Check the Audio package.")
        ready.append((src, relative))
    if sys.flags.optimize:
        parser.error("Do not disable checks with -O.")
    import numpy as np
    from scipy.io import wavfile
    import imageio_ffmpeg
    imageio_ffmpeg.get_ffmpeg_exe()
    dest.mkdir(parents=True)
    for folder in ("sound", "production", "src"):
        (dest / folder).mkdir()
    for src, name in ready:
        target = dest / "assets" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target)
        if sha256(target) != EXPECTED["assets"][name]:
            raise ValueError(f"Changed during copy: {name}")
    for name in ("sound", "foley", "orchestra", "score", "mix"):
        shutil.copyfile(ROOT / "src/audio" / f"{name}.py", dest / "src" / f"{name}.py")
    env = dict(os.environ, ONE_TAKE_AUDIO_WORK="1", PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    for name in ("sound", "foley", "score", "mix"):
        print(f"→ {name}", flush=True)
        subprocess.run([sys.executable, str(dest / "src" / f"{name}.py")], cwd=dest, env=env, check=True)

    def read(name):
        hz, arr = wavfile.read(dest / "sound" / name)
        if hz != 48000 or arr.shape != (480000, 2) or not np.isfinite(arr).all():
            raise ValueError(f"Bad audio: {name}")
        return arr.astype(float) / (2147483647 if arr.dtype.kind == "i" else 1.0)

    mix = read("Film_48k.wav")
    stems = sum(read(f"Prints/{name}.wav") for name in ("Music", "Ambience", "Details"))
    error = float(np.max(np.abs(mix-stems)))
    if error > 1.0e-7 or np.max(np.abs(mix)) >= 1.0:
        raise ValueError("The printed stems do not reconstruct the mix or the master clips.")
    digest = sha256(dest / "sound/Film_48k.wav")
    same = digest == EXPECTED["reference_mix_sha256"]
    report = dict(sha256=digest, exact_reference_match=same, max_abs_stem_error=error,
                  hz=48000, samples_per_channel=len(mix), channels=2)
    (dest / "rebuild.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(report)
    if opts.check and not same:
        raise SystemExit("Different bytes. Check edits, platform, library and FFmpeg versions. Outputs preserved.")


if __name__ == "__main__":
    main()
