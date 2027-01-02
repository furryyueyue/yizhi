"""Download this set of campus references. Requires Python 3.9+."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import json
import sys

BASE = "https://raw.githubusercontent.com/furryyueyue/yizhi/main/research/assets/%E5%AE%9E%E6%8B%8D%E7%B4%A0%E6%9D%90/%E9%AB%98%E6%B8%85%E8%A1%A5%E5%85%85/"
CHECKS = {
    "README.md": "d140f4a524d367e18ab99ccdeb2f08e1a331d3e2c77ac9a01312173afe40d9ab",
    "catalog.json": "3f2f14e9bdc1cc600a8a0fdfdfae8d311fd91ff91616f0a6950fcb664cd0d77e",
    "index.html": "336204803ae7f4f5ab71604459c259521e5acfd9aefa241fdab7d119024df046"
}


def fetch(name, expected, dest):
    path = (dest / name).resolve()
    path.relative_to(dest)
    if path.exists():
        if path.is_file() and sha256(path.read_bytes()).hexdigest() == expected:
            return
        raise ValueError("目标位置已有不同内容，已保留，请另选目录")
    with urlopen(BASE + name, timeout=120) as response:
        raw = response.read(32 * 1024 * 1024)
    if sha256(raw).hexdigest() != expected:
        raise ValueError("文件校验失败，请核对 GitHub 上的版本")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(raw)


def main():
    dest = (Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.home() / "Yizhi-HD").resolve()
    for name, expected in CHECKS.items():
        fetch(name, expected, dest)
    catalog = json.loads((dest / "catalog.json").read_text(encoding="utf-8"))
    failed = []
    for item in catalog["files"]:
        try:
            fetch(item["path"], item["sha256"], dest)
        except (OSError, ValueError) as exc:
            print(item["path"], exc, file=sys.stderr)
            failed.append(item["path"])
    if failed:
        sys.exit(f"尚有 {len(failed)} 个文件未完成。重新运行可补齐。")
    print(f"已核对 {len(catalog['files'])} 个媒体文件。打开 {dest / 'index.html'} 查看。")


if __name__ == "__main__":
    main()
