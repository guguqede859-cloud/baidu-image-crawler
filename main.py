from __future__ import annotations

import argparse
import mimetypes
import re
import time
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse

import requests


BAIDU_IMAGE_API = "https://image.baidu.com/search/acjson"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0 Safari/537.36"
    ),
    "Referer": "https://image.baidu.com/",
}


def clean_filename(value: str, fallback: str) -> str:
    name = re.sub(r'[\\/:*?"<>|\r\n\t]+', "_", value).strip(" ._")
    return name[:80] or fallback


def guess_extension(url: str, content_type: str | None) -> str:
    if content_type:
        content_type = content_type.split(";", 1)[0].strip().lower()
        extension = mimetypes.guess_extension(content_type)
        if extension:
            return ".jpg" if extension == ".jpe" else extension

    suffix = Path(urlparse(url).path).suffix.lower()
    if suffix in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}:
        return suffix

    return ".jpg"


def fetch_image_urls(keyword: str, limit: int, timeout: float) -> Iterable[str]:
    page_size = 30
    seen: set[str] = set()

    for page_start in range(0, limit * 2, page_size):
        params = {
            "tn": "resultjson_com",
            "logid": "",
            "ipn": "rj",
            "ct": "201326592",
            "is": "",
            "fp": "result",
            "queryWord": keyword,
            "cl": "2",
            "lm": "-1",
            "ie": "utf-8",
            "oe": "utf-8",
            "word": keyword,
            "pn": page_start,
            "rn": page_size,
        }

        response = requests.get(
            BAIDU_IMAGE_API,
            params=params,
            headers=HEADERS,
            timeout=timeout,
        )
        response.raise_for_status()

        payload = response.json()
        for item in payload.get("data", []):
            if not isinstance(item, dict):
                continue

            url = item.get("thumbURL") or item.get("middleURL") or item.get("objURL")
            if not url or url in seen:
                continue

            seen.add(url)
            yield url

            if len(seen) >= limit:
                return


def download_image(url: str, output_dir: Path, index: int, timeout: float) -> Path | None:
    try:
        response = requests.get(url, headers=HEADERS, timeout=timeout, stream=True)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"[skip] {url} ({exc})")
        return None

    content_type = response.headers.get("Content-Type")
    if content_type and not content_type.lower().startswith("image/"):
        print(f"[skip] {url} (not an image: {content_type})")
        return None

    extension = guess_extension(url, content_type)
    filename = f"{index:04d}{extension}"
    path = output_dir / filename

    with path.open("wb") as file:
        for chunk in response.iter_content(chunk_size=1024 * 64):
            if chunk:
                file.write(chunk)

    return path


def crawl(keyword: str, limit: int, output: Path, timeout: float, delay: float) -> int:
    output.mkdir(parents=True, exist_ok=True)

    downloaded = 0
    for url in fetch_image_urls(keyword, limit, timeout):
        if downloaded >= limit:
            break

        path = download_image(url, output, downloaded + 1, timeout)
        if path is None:
            continue

        downloaded += 1
        print(f"[ok] {path}")
        time.sleep(delay)

    return downloaded


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download images from Baidu Image Search.")
    parser.add_argument("keyword", help="search keyword, for example: 猫")
    parser.add_argument("--limit", type=int, default=20, help="number of images to download")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="directory for downloaded images, default: downloads/<keyword>",
    )
    parser.add_argument("--timeout", type=float, default=10.0, help="request timeout seconds")
    parser.add_argument("--delay", type=float, default=0.5, help="delay between downloads")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.limit <= 0:
        raise SystemExit("--limit must be greater than 0")
    if args.delay < 0:
        raise SystemExit("--delay cannot be negative")

    output = args.output
    if output is None:
        output = Path("downloads") / clean_filename(args.keyword, "images")

    total = crawl(args.keyword, args.limit, output, args.timeout, args.delay)
    print(f"Downloaded {total} image(s) to {output.resolve()}")


if __name__ == "__main__":
    main()
