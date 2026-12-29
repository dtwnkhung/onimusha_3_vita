#!/usr/bin/env python3
"""Build the "onimusha3" data folder for the PS Vita port from your own PC copy of the game.

    python prepare_data.py "C:\\Games\\Onimusha 3"
    python prepare_data.py "C:\\Games\\Onimusha 3" --out "D:\\vita"

Needs Python 3.8+ and FFmpeg. It only reads the PC game folder and never changes it.
Safe to run again: finished files are kept, and so are your config.ini and saves.
"""
import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MOVIES = ("opening", "syukyaku_eng", "epilogue_eng", "mov408b_000_eng",
          "mov504c", "mov90ba_eng", "mov911e_eng", "mova05a_eng")
# PC version 1.2.0, without the .mpg movies
FOLDERS = {"area": 233, "enemy": 53, "etc": 81, "event": 106, "height": 27, "item": 271, "npc": 59, "pld": 29,
           "sb": 13, "stream": 330, "weapon": 39}
JUNK = {".ds_store", "thumbs.db", "desktop.ini"}
CONFIG = """# Onimusha 3 PS Vita settings
graphics_preset=low
render_scale=100
# 0 = no limit, or 30 / 60
fps_limit=0
show_fps=0
light_mode=1
post_effects=0
bump_mapping=0
shadow_blur=0
widescreen=2
# L+R+SELECT opens the trainer, 0 turns it off
trainer=1
# writes oni3_perf.log for bug reports
telemetry_log=1
"""


class Problem(Exception):
    """Something the user can fix. Shown without a traceback."""


def find_tool(name):
    here = Path(__file__).resolve().parent
    for p in (here / name, here / (name + ".exe")):
        if p.is_file():
            return str(p)
    found = shutil.which(name)
    if not found:
        raise Problem(f"{name} was not found. Install FFmpeg, or put {name} next to this script.")
    return found


def check_ffmpeg(ffmpeg):
    def ask(option):
        return subprocess.run([ffmpeg, "-hide_banner", option], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, check=True).stdout.decode("utf-8", "replace")
    if not re.search(r"\blibx264\b", ask("-encoders")):
        raise Problem("This FFmpeg has no libx264 encoder. Please install a full FFmpeg build.")
    if not re.search(r"^\s*D\S*\s+ipu\s", ask("-demuxers"), re.M):
        raise Problem("This FFmpeg is too old (no IPU support). Please install version 4.4 or newer.")


def child(folder, name):
    """Find an entry without caring about upper or lower case."""
    if folder.is_dir():
        for p in folder.iterdir():
            if p.name.lower() == name.lower():
                return p
    return None


def find_image(game):
    if not game.is_dir():
        raise Problem(f"Folder not found: {game}")
    image = game if game.name.lower() == "image" else child(game, "Image")
    if not image or not child(image, "Area") or not child(image, "movie"):
        raise Problem(f"This does not look like the Onimusha 3 folder: {game}\n"
                      "Choose the folder that contains ONI3.exe and the Image folder.")
    return image


def replace_file(dst, write):
    """Write next to the target first, so a cancelled run never leaves a broken file."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    try:
        write(tmp)
        os.replace(tmp, dst)
    finally:
        if tmp.exists():
            tmp.unlink()


def list_files(root):
    return sorted(p for p in root.rglob("*") if p.is_file() and p.name.lower() not in JUNK
                  and not p.name.endswith(".part"))


def copy_image(image, dst):
    files = [p for p in list_files(image) if p.suffix.lower() != ".mpg"]
    need = sum(p.stat().st_size for p in files) + 400 * 1024 * 1024
    counts = {}
    todo = []
    for p in files:
        rel = p.relative_to(image)
        counts[rel.parts[0].lower()] = counts.get(rel.parts[0].lower(), 0) + 1
        out = dst / rel
        if out.is_file() and out.stat().st_size == p.stat().st_size and int(out.stat().st_mtime) == int(p.stat().st_mtime):
            need -= p.stat().st_size
        else:
            todo.append((p, out))
    free = shutil.disk_usage(dst.parent).free
    if free < need:
        raise Problem(f"Not enough free space: about {need >> 20} MB needed, {free >> 20} MB free.")
    for i, (p, out) in enumerate(todo, 1):
        replace_file(out, lambda tmp, p=p: shutil.copy2(p, tmp))
        if i % 200 == 0 or i == len(todo):
            print(f"      {i}/{len(todo)} files", flush=True)
    odd = [f"{k}: {counts.get(k, 0)} files, expected {n}" for k, n in FOLDERS.items() if counts.get(k, 0) != n]
    return len(files), odd


def probe(ffprobe, path):
    out = subprocess.run([ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
                         stdout=subprocess.PIPE, check=True).stdout
    info = json.loads(out.decode("utf-8", "replace"))
    codecs = {s.get("codec_type"): s for s in info["streams"]}
    return codecs, float(info["format"]["duration"])


def movie_ok(ffprobe, path, seconds):
    try:
        codecs, length = probe(ffprobe, path)
        video, audio = codecs["video"], codecs["audio"]
        return (video["codec_name"] == "h264" and video["pix_fmt"] == "yuv420p"
                and audio["codec_name"] == "aac" and abs(length - seconds) < 2)
    except (subprocess.CalledProcessError, KeyError, ValueError):
        return False


def convert_movie(ffmpeg, ffprobe, src, dst):
    seconds = probe(ffprobe, src)[1]
    if dst.is_file() and movie_ok(ffprobe, dst, seconds):
        return

    def write(tmp):
        subprocess.run([
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(src),
            "-map", "0:v:0", "-map", "0:a:0",
            "-vf", "scale='min(960,iw)':'min(544,ih)':force_original_aspect_ratio=decrease"
                   ":force_divisible_by=2:flags=lanczos",
            "-r", "30000/1001", "-c:v", "libx264", "-profile:v", "baseline", "-level", "3.1",
            "-preset", "medium", "-pix_fmt", "yuv420p", "-crf", "20", "-maxrate", "2500k",
            "-bufsize", "5000k", "-g", "60", "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
            "-ac", "2", "-movflags", "+faststart", "-f", "mp4", str(tmp)],
            stdin=subprocess.DEVNULL, check=True)
    replace_file(dst, write)
    if not movie_ok(ffprobe, dst, seconds):
        raise Problem(f"The converted movie is not valid: {dst.name}")


def find_movies(src_dir):
    sources = {name: child(src_dir, name + ".mpg") for name in MOVIES}
    missing = [name + ".mpg" for name, p in sources.items() if p is None]
    if missing:
        raise Problem("These movies are missing from Image/movie: " + ", ".join(missing) +
                      "\nThe port needs the English PC version.")
    return sources


def convert_movies(ffmpeg, ffprobe, sources, dst_dir):
    dst_dir.mkdir(exist_ok=True)

    def one(name):
        convert_movie(ffmpeg, ffprobe, sources[name], dst_dir / (name + ".mp4"))
        print(f"      {name}.mp4", flush=True)
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(one, name) for name in MOVIES]
        try:
            for job in jobs:
                job.result()
        except BaseException:
            for job in jobs:
                job.cancel()
            raise


def unpack_cpk(data, start):
    """The game's LZSS archive entry (CPK0 / CPK2)."""
    packed, size = struct.unpack_from("<II", data, start + 4)
    src, end = start + 16, start + packed
    if packed < 16 or end > len(data):
        raise Problem("A game archive is cut short. Your game files may be damaged.")
    ring, pos, out, flags = bytearray(4096), 0xFEE, bytearray(), 0
    while src < end and len(out) < size:
        flags >>= 1
        if not flags & 0x100:
            flags = data[src] | 0xFF00
            src += 1
        if flags & 1:
            chunk = data[src:src + 1]
            src += 1
            for b in chunk:
                out.append(b)
                ring[pos] = b
                pos = (pos + 1) & 0xFFF
        else:
            low, high = data[src], data[src + 1]
            src += 2
            at = low | ((high & 0xF0) << 4)
            for _ in range((high & 0x0F) + 3):
                b = ring[at]
                at = (at + 1) & 0xFFF
                out.append(b)
                ring[pos] = b
                pos = (pos + 1) & 0xFFF
    if len(out) != size:
        raise Problem("A game archive could not be unpacked. Your game files may be damaged.")
    return bytes(out)


def still_images(data, ffmpeg, dst_dir):
    for match in re.finditer(b"ipum", data):
        start = match.start()
        if start + 16 > len(data):
            continue
        size, w, h, frames = struct.unpack_from("<IHHI", data, start + 4)
        if frames != 1 or not (0 < w <= 1024 and 0 < h <= 1024) or size < 8:
            continue
        frame = data[start:start + size + 8]
        if len(frame) != size + 8:
            raise Problem("A background image is cut short. Your game files may be damaged.")
        dst = dst_dir / f"{zlib.crc32(frame):08x}.png"
        if not dst.exists():
            png = subprocess.run([ffmpeg, "-loglevel", "fatal", "-f", "ipu", "-i", "pipe:0", "-frames:v", "1",
                                  "-pix_fmt", "rgb24", "-c:v", "png", "-f", "image2pipe", "pipe:1"],
                                 input=frame, stdout=subprocess.PIPE, check=True).stdout
            if png[:4] != b"\x89PNG" or struct.unpack_from(">II", png, 16) != (w, h):
                raise Problem(f"FFmpeg could not decode background {dst.name}")
            replace_file(dst, lambda tmp: tmp.write_bytes(png))
        yield dst.name


def convert_backgrounds(ffmpeg, image, dst_dir):
    dst_dir.mkdir(exist_ok=True)
    names = set()
    for path in list_files(image):
        if path.suffix.lower() != ".ldt":
            continue
        data = path.read_bytes()
        if b"ipum" not in data:
            continue
        names.update(still_images(data, ffmpeg, dst_dir))
        # The first token of a packed entry is stored as is, so the signature is visible.
        for match in re.finditer(rb"CPK[02].{13}ipum", data, re.S):
            names.update(still_images(unpack_cpk(data, match.start()), ffmpeg, dst_dir))
    return len(names)


def write_file_list(out):
    rows = {}
    for top in ("Image", "movie_vita", "ipu", "save"):
        for p in list_files(out / top):
            rel = p.relative_to(out).as_posix()
            if rel.lower() in rows:
                raise Problem(f"Two files differ only in upper and lower case: {rel}")
            rows[rel.lower()] = f"{rel.lower()}\t{rel}\t{p.stat().st_size}\n"
    text = "# ONI3 VFS case-insensitive manifest: lower_path<TAB>actual_path<TAB>size_bytes\n"
    text += "".join(rows[k] for k in sorted(rows))
    replace_file(out / "vfs_manifest.txt", lambda tmp: tmp.write_bytes(text.encode("utf-8")))


def build(game, parent):
    image = find_image(game)
    movies = find_movies(child(image, "movie"))
    ffmpeg, ffprobe = find_tool("ffmpeg"), find_tool("ffprobe")
    check_ffmpeg(ffmpeg)
    out = parent / "onimusha3"
    root = image.parent.resolve()
    if out == root or root in out.parents or out in root.parents:
        raise Problem("Choose an output folder outside the PC game folder (use --out).")
    for name in ("Image", "save", "shader_cache"):
        (out / name).mkdir(parents=True, exist_ok=True)

    print(f"Game files : {image}\nVita folder: {out}\n")
    print("[1/4] Copying game files", flush=True)
    count, odd = copy_image(image, out / "Image")
    print("[2/4] Converting movies (this takes a few minutes)", flush=True)
    convert_movies(ffmpeg, ffprobe, movies, out / "movie_vita")
    print("[3/4] Converting background images", flush=True)
    stills = convert_backgrounds(ffmpeg, out / "Image", out / "ipu")
    if not stills:
        raise Problem("No background images were found. Your game files may be incomplete.")
    print("[4/4] Writing settings and file list", flush=True)
    if not (out / "config.ini").exists():
        replace_file(out / "config.ini", lambda tmp: tmp.write_bytes(CONFIG.encode("utf-8")))
    write_file_list(out)

    size = sum(p.stat().st_size for p in list_files(out))
    print(f"\nDone: {count} game files, {len(MOVIES)} movies, {stills} backgrounds, {size >> 20} MB.")
    if odd:
        print("\nWARNING: your game files do not match the version this port was made for (PC 1.2.0):")
        print("  " + "\n  ".join(odd) + "\nThe game may not work correctly.")
    print(f'Copy the whole folder "{out}" to ux0:data/ on your Vita.')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("game", nargs="?", help="PC game folder, the one with ONI3.exe in it")
    ap.add_argument("--out", default=".", help='where to create the "onimusha3" folder (default: here)')
    a = ap.parse_args()
    asked = not a.game
    code = 0
    try:
        game = a.game or input("Path of your Onimusha 3 PC folder: ").strip().strip('"')
        if not game:
            raise Problem("No folder given.")
        build(Path(game).expanduser().resolve(), Path(a.out).expanduser().resolve())
    except Problem as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        code = 1
    except subprocess.CalledProcessError as e:
        print(f"\nERROR: {Path(str(e.cmd[0])).name} failed (code {e.returncode}).", file=sys.stderr)
        code = 1
    except OSError as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        code = 1
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled. Run it again to continue.", file=sys.stderr)
        code = 1
    if asked and sys.stdin.isatty():
        input("\nPress Enter to close.")
    return code


if __name__ == "__main__":
    sys.exit(main())
