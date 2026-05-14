#!/usr/bin/env python3
"""
sox-cutter.py - Simple audio cutter using SoX
"""

import argparse
import subprocess
import sys
from pathlib import Path


def parse_timestamp(ts: str) -> float:
    """Convert mm:ss, hh:mm:ss, mm:ss.mmm into seconds"""
    ts = ts.strip()
    if not ts:
        raise ValueError("Empty timestamp")

    try:
        if "." in ts:
            time_part, decimal = ts.split(".")
            millis = int((decimal + "000")[:3]) / 1000.0
            parts = [int(x) for x in time_part.split(":")]
        else:
            millis = 0.0
            parts = [int(x) for x in ts.split(":")]

        if len(parts) == 2:  # mm:ss
            return parts[0] * 60 + parts[1] + millis
        elif len(parts) == 3:  # hh:mm:ss
            return parts[0] * 3600 + parts[1] * 60 + parts[2] + millis
        else:
            raise ValueError
    except:
        raise ValueError(f"Invalid timestamp format: {ts}")


def read_cuts() -> list[tuple[float, float]]:
    """Read cut.txt and return list of (start, end) in seconds"""
    cut_file = Path("cut.txt")

    if not cut_file.exists():
        print("❌ cut.txt not found in current directory!")
        sys.exit(1)

    cuts = []
    prev_end = 0.0

    with open(cut_file, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            try:
                if "-" in line and not line.startswith("-"):
                    start_str, end_str = [x.strip() for x in line.split("-", 1)]
                    start = parse_timestamp(start_str)
                    end = parse_timestamp(end_str)
                else:
                    end = parse_timestamp(line)
                    start = prev_end

                if end <= start:
                    print(f"⚠️  Line {line_num}: End time must be after start time")
                    continue

                cuts.append((start, end))
                prev_end = end

            except Exception as e:
                print(f"❌ Error on line {line_num} '{line}': {e}")

    return cuts


def evaluate_cuts(cuts: list):
    """Show duration of each segment without cutting"""
    print(f"{'#':<3} {'Start':<8} {'End':<8} {'Duration':<9} Seconds")
    print("-" * 48)

    total = 0.0
    for i, (start, end) in enumerate(cuts, 1):
        duration = end - start
        total += duration

        start_str = f"{int(start // 60):02d}:{int(start % 60):02d}"
        end_str = f"{int(end // 60):02d}:{int(end % 60):02d}"
        dur_str = f"{int(duration // 60):02d}:{int(duration % 60):02d}"

        print(f"{i:<3} {start_str:<8} {end_str:<8} {dur_str:<9} {duration:.2f}")

    print("-" * 48)
    print(f"Total segments : {len(cuts)}")
    print(
        f"Total duration : {int(total // 60):02d}:{int(total % 60):02d} ({total:.2f} seconds)"
    )


def cut_audio(input_file: Path, cuts: list):
    """Perform the actual cutting"""
    print(f"🎵 Cutting: {input_file.name}")
    print(f"📁 Output folder: {Path.cwd()}\n")

    suffix = input_file.suffix

    for i, (start, end) in enumerate(cuts, 1):
        output_file = f"{i}{suffix}"

        cmd = [
            "sox",
            str(input_file),
            output_file,
            "trim",
            f"{start:.3f}",
            f"={end:.3f}",
        ]

        duration = end - start
        print(f"{i:2d}. {output_file:<12} {start:.2f}s → {end:.2f}s  ({duration:.2f}s)")

        try:
            subprocess.run(cmd, check=True, capture_output=True)
        except FileNotFoundError:
            print("❌ SoX is not installed. Run: sudo apt install sox")
            sys.exit(1)
        except subprocess.CalledProcessError:
            print(f"   ❌ Failed on segment {i}")

    print(f"\n✅ Done! {len(cuts)} files created.")


def main():
    parser = argparse.ArgumentParser(description="SoX Audio Cutter")
    parser.add_argument("input_file", nargs="?", help="Audio file to process")
    parser.add_argument(
        "-e",
        "--evaluate",
        action="store_true",
        help="Only evaluate durations from cut.txt (no cutting)",
    )

    args = parser.parse_args()

    # Evaluate mode
    if args.evaluate:
        cuts = read_cuts()
        if cuts:
            evaluate_cuts(cuts)
        else:
            print("No valid cuts found in cut.txt")
        return

    # Normal cutting mode
    if not args.input_file:
        print("Usage:")
        print("   sox-cutter <audio_file.mp3>")
        print("   sox-cutter -e          (evaluate only)")
        sys.exit(1)

    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"❌ File not found: {input_path}")
        sys.exit(1)

    cuts = read_cuts()
    if not cuts:
        print("⚠️ No valid segments found in cut.txt")
        sys.exit(1)

    cut_audio(input_path, cuts)


if __name__ == "__main__":
    main()
