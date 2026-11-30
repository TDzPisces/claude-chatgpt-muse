"""Giao viec dung video cho agent Muse tren muse.ai qua muse-cli.

Doc prompt-video.txt (UTF-8) trong thu muc du an, gui cho agent, cho ket qua
roi tai file agent tao ra vao <thu muc>/video. Dung list doi so cua Python nen
khong bi loi ngoac kep / dau tieng Viet nhu khi goi tu PowerShell 5.1.

Cach dung: python gui_muse.py <thu_muc_du_an> [--wait GIAY]
"""
import argparse
import json
import os
import subprocess
import sys
import time


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--wait", type=int, default=900)
    ap.add_argument("--prompt", default="prompt-video.txt")
    a = ap.parse_args()

    proj = os.path.abspath(a.dir)
    prompt_file = os.path.join(proj, a.prompt)
    if not os.path.isfile(prompt_file):
        print(f"LOI: khong co {prompt_file}")
        return 1
    with open(prompt_file, encoding="utf-8") as f:
        text = f.read().strip()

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
            if not os.path.exists(dst):
                os.replace(files[0], dst)
            print(f"\nVIDEO: {dst}")
        else:
            print("\nKHONG CO FILE VIDEO NAO DUOC TRA VE - doc phan 'reply' o tren.")
    except (ValueError, KeyError):
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
