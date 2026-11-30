"""Giao viec dung video cho agent Muse tren muse.ai qua muse-cli.

Buoc 1 (tuy chon): neu thu muc du an co anh do nguoi dung tu cung cap
        (anh-goc.jpg/.png, anh-A.png, anh-B.png...) thi tai len workspace cua agent
        (workspace/claude-inputs/<du-an>/) qua phuong thuc fs.write. Khong co anh thi chi gui chu.
Buoc 2: doc prompt-video.txt (UTF-8), them chi dan dung anh lam khung dau /
        nhan vat tham chieu, gui cho agent, cho ket qua roi tai video ve
        <thu muc>/video.

Cach dung: python gui_muse.py <thu_muc_du_an> [--wait GIAY] [--no-images]
"""
import argparse
import base64
import glob
import json
import os
import re
import subprocess
import sys
import time

# Moi goi tin Noise toi da 65535 byte (gom ca JSON + base64), nen ghi tung khuc 40 KB
# (base64 ~54 KB). Anh 3 MB ~ 75 lan ghi, mat khoang vai chuc giay.
CHUNK = 40 * 1024


def upload_images(proj):
    """Ghi anh-*.png vao workspace cua agent. Tra ve danh sach duong dan workspace/..."""
    from muse_cli import cli as mc  # dung chung cookie / token voi muse-cli

    # anh-goc.* (anh that cua nguoi dung) dung lam chuan khuon mat, dua len dau tien
    goc = [p for p in glob.glob(os.path.join(proj, "anh-goc.*"))
           if re.search(r"\.(jpe?g|png|webp)$", p, re.I)][:1]
    imgs = sorted(glob.glob(os.path.join(proj, "anh-*.png")))
    imgs = [p for p in imgs if not re.search(r"-cu\d*\.png$", p) and not os.path.basename(p).startswith("anh-goc.")]
    imgs = goc + imgs
    if not imgs:
        return []
    slug = re.sub(r"[^a-z0-9-]+", "-", os.path.basename(proj.rstrip("\\/")).lower()).strip("-") or "du-an"
    gw = None
    for attempt in range(2):
        try:
            gw = mc.connect(mc.load_config())
            break
        except Exception as e:  # noqa: BLE001
            if attempt == 0:
                print(f"Chua ket noi duoc Muse ({e.__class__.__name__}). Danh thuc agent va thu lai...")
                subprocess.run([sys.executable, "-m", "muse_cli", "wake"], capture_output=True)
                time.sleep(30)
            else:
                raise
    paths = []
    for p in imgs:
        dest = f"workspace/claude-inputs/{slug}/{os.path.basename(p)}"
        with open(p, "rb") as fh:
            data = fh.read()
        for i in range(0, len(data), CHUNK):
            gw.call_json("fs.write", body={
                "path": dest,
                "data_base64": base64.b64encode(data[i:i + CHUNK]).decode("ascii"),
                "overwrite": i == 0,
                "append": i > 0,
                "create_parent": True,
            }, timeout=120)
        try:
            st = gw.call_json("fs.stat", body={"path": dest})
            size = (st or {}).get("size")
        except Exception:  # noqa: BLE001  (khong kiem tra duoc kich thuoc thi bo qua)
            size = None
        if size is not None and int(size) != len(data):
            raise RuntimeError(f"tai {dest} khong du: {size}/{len(data)} byte")
        print(f"Da tai len Muse: {dest} ({len(data)} byte)")
        paths.append(dest)
    return paths


def image_instructions(paths):
    goc = [p for p in paths if os.path.basename(p).startswith("anh-goc.")]
    frames = [p for p in paths if p not in goc]
    lines = ["", "REFERENCE IMAGES (already in your workspace):"]
    if goc:
        lines.append(f"- {goc[0]}: a REAL PHOTO of the main character (the user, who consents). "
                     "This is the IDENTITY reference: the face in every frame of the video must be this exact "
                     "person (face shape, eyes, nose, mouth, glasses, hairline, age). Do not beautify, "
                     "slim, age or change them.")
    for i, p in enumerate(frames):
        role = "the FIRST shot / start frame" if i == 0 else f"shot {i + 1} / its start frame"
        lines.append(f"- {p}: key frame for {role} (provided by the user).")
    if len(frames) >= 2:
        lines += [
            "",
            "HOW TO BUILD IT (identity lock):",
            "- Generate EACH shot as its own image-to-video clip that starts from its key frame above, "
            "then join the clips with the white flash / transition described in the script.",
            "- Do NOT morph or interpolate the face between shots; the transition is a flash cut, "
            "not a face morph.",
            "- Keep the face clearly visible and consistent; avoid extreme close-ups or big face distortions "
            "while the character talks or moves.",
        ]
    lines.append("You MUST use these image files as visual references, not just the text description. "
                 "In your reply, say which image you used for which shot. If your video tool cannot take an "
                 "image reference, say so clearly.")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--wait", type=int, default=900)
    ap.add_argument("--prompt", default="prompt-video.txt")
    ap.add_argument("--no-images", action="store_true", help="khong tai anh len, chi gui chu")
    a = ap.parse_args()

    proj = os.path.abspath(a.dir)
    prompt_file = os.path.join(proj, a.prompt)
    if not os.path.isfile(prompt_file):
        print(f"LOI: khong co {prompt_file}")
        return 1
    with open(prompt_file, encoding="utf-8") as f:
        text = f.read().strip()

    if not a.no_images:
        try:
            paths = upload_images(proj)
        except Exception as e:  # noqa: BLE001
            print(f"LOI khi tai anh len Muse: {e}")
            print("Chay lai voi --no-images neu muon gui chi bang chu.")
            return 1
        if paths:
            text += "\n" + image_instructions(paths)
        else:
            print("Khong co anh-*.png trong thu muc du an -> chi gui chu.")

    out = os.path.join(proj, "video")
    os.makedirs(out, exist_ok=True)

    env = dict(os.environ, PYTHONIOENCODING="utf-8")

    def muse(*args):
        return subprocess.run([sys.executable, "-m", "muse_cli", *args], capture_output=True,
                              text=True, encoding="utf-8", errors="replace", env=env)

    send = ("send", text, "--wait", str(a.wait), "--download", out)
    r = muse(*send)
    if r.returncode != 0 and ("502" in r.stderr or "503" in r.stderr or "WebSocket" in r.stderr):
        # May ao cua agent dang ngu / may chu tam loi: danh thuc roi thu lai mot lan
        print("Muse chua san sang (loi may chu). Dang danh thuc agent va thu lai...")
        muse("wake")
        time.sleep(30)
        r = muse(*send)

    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        err = r.stderr
        sys.stdout.write(err[-1500:])
        if "auth error" in err.lower() or "no cookies" in err.lower():
            print("\nGOI Y: phien muse.ai het han hoac chua dang nhap -> chay dang-nhap-muse.ps1")
        elif "502" in err or "503" in err or "WebSocket" in err:
            print("\nGOI Y: may chu muse.ai dang loi hoac agent chua thuc. Mo https://muse.ai, "
                  "doi agent san sang roi chay lai.")
        return r.returncode

    # Doi ten video dau tien thanh ten de nho
    try:
        data = json.loads(r.stdout)
        files = [d["file"] for d in data.get("downloads", []) if d["file"].lower().endswith(".mp4")]
        if files:
            name = os.path.basename(proj.rstrip("\\/")) + ".mp4"
            dst = os.path.join(out, name)
            if os.path.exists(dst):  # giu ban cu: <ten>-cu1.mp4, -cu2.mp4 ...
                n = 1
                while os.path.exists(os.path.join(out, f"{name[:-4]}-cu{n}.mp4")):
                    n += 1
                os.replace(dst, os.path.join(out, f"{name[:-4]}-cu{n}.mp4"))
            os.replace(files[0], dst)
            print(f"\nVIDEO: {dst}")
        else:
            print("\nKHONG CO FILE VIDEO NAO DUOC TRA VE - doc phan 'reply' o tren.")
    except (ValueError, KeyError):
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
