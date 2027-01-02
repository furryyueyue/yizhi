from pathlib import Path
import base64
import hashlib
from html.parser import HTMLParser
import json
import sys
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent


class EmbeddedPhotos(HTMLParser):
    def __init__(self):
        super().__init__()
        self.photos = []

    def handle_starttag(self, tag, attrs):
        src = dict(attrs).get("src", "")
        if tag == "img" and src.startswith("data:image/") and ";base64," in src:
            self.photos.append(src.partition(",")[2])


def read_url(url):
    if urlsplit(url).scheme != "https" or urlsplit(url).hostname not in {
        "www.lzyzx.net", "5b0988e595225.cdn.sohucs.com", "bimp.hdslb.com", "i0.hdslb.com"
    }:
        raise ValueError("来源不在此批清单内")
    with urlopen(Request(url, headers={"User-Agent": "CampusReference/1.0"}), timeout=150) as response:
        return response.read(32 * 1024 * 1024)


def hashed(data):
    return hashlib.sha256(data).hexdigest()


def gather(items, dest, read=read_url):
    pages = {}
    failed = []
    for item in items:
        name, url, sha = item["path"], item["url"], item["sha256"]
        path = (dest / name).resolve()
        try:
            path.relative_to(dest.resolve())
            if path.exists():
                if not path.is_file() or hashed(path.read_bytes()) != sha:
                    raise ValueError("保留本地同名文件，请换一个空目录")
                continue
            if "embedded" in item:
                if url not in pages:
                    parser = EmbeddedPhotos()
                    parser.feed(read(url).decode("utf-8"))
                    pages[url] = parser.photos
                data = base64.b64decode(pages[url][item["embedded"]])
            else:
                data = read(url)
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
    failures = gather(catalog, output)
    output.mkdir(parents=True, exist_ok=True)
    for name in ("index.html", "catalog.json"):
        target = output / name
        if not target.exists():
            with target.open("xb") as f:
                f.write((HERE / name).read_bytes())
        elif target.read_bytes() != (HERE / name).read_bytes():
            print("保留已有文件", target)
    print(f"已核对 {len(catalog)-len(failures)}/{len(catalog)} 项，打开 {output / 'index.html'} 看图")
    sys.exit(1 if failures else 0)
