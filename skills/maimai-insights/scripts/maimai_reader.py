"""Inspect one visible Maimai screen at a time. No persistent storage by default."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET


def adb(*args):
    binary = shutil.which("adb") or str(Path.home() / "Android/Sdk/platform-tools/adb")
    return subprocess.run([binary, *args], check=True, stdout=subprocess.PIPE,
                          timeout=20).stdout


def check_app():
    focus = adb("shell", "dumpsys", "window").decode(errors="replace")
    if not re.search(r"mCurrentFocus=.*\bcom\.taou\.maimai(?:\.\w+)*/", focus):
        raise SystemExit("前台不是脉脉，停止操作")


def read_screen():
    check_app()
    raw = adb("exec-out", "uiautomator", "dump", "/dev/tty")
    start = raw.find(b"<hierarchy")
    if start < 0 or b"</hierarchy>" not in raw:
        raise SystemExit("未得到控件树，请检查手机或使用截图核对")
    root = ET.fromstring(raw[start:raw.index(b"</hierarchy>") + len(b"</hierarchy>")])
    rows = []
    for n in root.iter("node"):
        if not n.get("package", "").startswith("com.taou.maimai"):
            continue
        label = n.get("text") or n.get("content-desc")
        if label:
            rows.append((n.get("bounds"), label))
    if not rows:
        raise SystemExit("页面没有可读文字，请检查截图")
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["read", "down", "up", "shot"], nargs="?", default="read")
    parser.add_argument("--log", type=Path, help="临时 JSONL 文件，每个评论串单独使用")
    args = parser.parse_args()
    check_app()
    if args.action == "shot":
        import sys
        sys.stdout.buffer.write(adb("exec-out", "screencap", "-p"))
        return
    if args.action != "read":
        sizes = re.findall(rb"(\d+)x(\d+)", adb("shell", "wm", "size"))
        width, height = map(int, sizes[-1])
        x = str(width // 2)
        a, b = str(int(height * .77)), str(int(height * .32))
        if args.action == "up":
            a, b = b, a
        check_app()
        adb("shell", "input", "swipe", x, a, x, b, "550")
        time.sleep(.8)
    rows = read_screen()
    digest = hashlib.sha256(json.dumps(rows).encode()).hexdigest()
    if args.log:
        with os.fdopen(os.open(args.log, os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o600), "a+") as f:
            f.seek(0)
            seen = {json.loads(line)["id"] for line in f}
            if digest in seen:
                print("重复屏幕，请核对底部或加载状态")
            else:
                f.write(json.dumps({"id": digest, "rows": rows}, ensure_ascii=False) + "\n")
            print("已记录不同屏幕", len(seen | {digest}))
    for bounds, label in rows:
        print(bounds, label)


if __name__ == "__main__":
    main()
