"""Turns the animation videos in media/ into the scroll frames in frames/.

    python3 src/make_frames.py            # all videos
    python3 src/make_frames.py af3ds      # just one

Run src/build.py afterwards so the pages pick up the new frame counts.
"""
import glob, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# name: (frames per second, width, height, trim to seconds or None)
CFG = {
    "s32": (18, 720, 960, None), "opal": (18, 720, 960, 3.4), "duo": (18, 720, 960, None), "dcs": (18, 720, 960, None),
    "af3ds": (12, 800, 800, None), "5ags": (12, 800, 800, None), "adc44": (12, 800, 800, None),
    "etglass": (12, 800, 800, None), "etplate": (12, 800, 800, None), "ht25": (12, 800, 800, None),
}
for name in (sys.argv[1:] or CFG):
    src = f"{ROOT}/media/{name}.mp4"
    if not os.path.exists(src):
        print("no video for", name); continue
    fps, w, h, trim = CFG[name]
    out = f"{ROOT}/frames/{name}"
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(out + "/*.jpg"): os.remove(f)
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", src] + (["-t", str(trim)] if trim else []) + [
        "-vf", f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}", "-q:v", "4", out + "/%03d.jpg"]
    subprocess.run(cmd, check=True)
    print(name, len(glob.glob(out + "/*.jpg")), "frames")
