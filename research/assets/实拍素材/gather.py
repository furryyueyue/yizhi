from pathlib import Path
import hashlib
import json
import sys
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent


BASE = "https://raw.githubusercontent.com/furryyueyue/yizhi/main/research/assets/%E5%AE%9E%E6%8B%8D%E7%B4%A0%E6%9D%90/"


def read_url(url):
    if not url.startswith(BASE) or ".." in urlsplit(url).path.split("/"):
        raise ValueError("来源不在此批清单内")
    with urlopen(Request(url, headers={"User-Agent": "CampusReference/1.0"}), timeout=150) as response:
        return response.read(32 * 1024 * 1024)


def hashed(data):
    return hashlib.sha256(data).hexdigest()


def gather(items, dest, read=read_url):
    failed = []
    for item in items:
        name, url, sha = item["path"], BASE + item["path"], item["sha256"]
        path = (dest / name).resolve()
        try:
            path.relative_to(dest.resolve())
            if path.exists():
                if not path.is_file() or hashed(path.read_bytes()) != sha:
                    raise ValueError("保留本地同名文件，请换一个空目录")
                continue
            local = HERE / name
            data = local.read_bytes() if local.is_file() else read(url)
            if hashed(data) != sha:
                raise ValueError("内容校验未通过，请查看来源页")
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(data)
            print("已保存", name)
        except Exception as exc:
            failed.append(name)
            print(name, exc, item["source"], file=sys.stderr)
    return failed


if __name__ == "__main__":
    output = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.home() / "YizhiReference"
    catalog = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
    if output.resolve().is_relative_to(HERE):
        sys.exit("请选择素材清单目录以外的私人文件夹")
    media = catalog + [dict(row["video"], source=row["source"]) for row in catalog if "video" in row]
    failures = gather(media, output)
    saved = len(media) - len(failures)
    output.mkdir(parents=True, exist_ok=True)
    for name in ("index.html", "catalog.json"):
        target = output / name
        if not target.exists():
            with target.open("xb") as f:
                f.write((HERE / name).read_bytes())
        elif target.read_bytes() != (HERE / name).read_bytes():
            failures.append(name)
            print("保留已有文件", target)
    print(f"已核对 {saved}/{len(media)} 项，打开 {output / 'index.html'} 看图")
    sys.exit(1 if failures else 0)
