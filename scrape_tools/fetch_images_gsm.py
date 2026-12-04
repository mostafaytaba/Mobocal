"""Download high-res product photos from GSMArena (bigpic) into /scrape/img2."""

from __future__ import annotations

import os

from curl_cffi import requests

CANDIDATES = {
    "samsung-galaxy-s23-ultra": [
        "https://fdn2.gsmarena.com/vv/pics/samsung/samsung-galaxy-s23-ultra-5g-1.jpg",
    ],
    "samsung-galaxy-s24-ultra": [
        "https://fdn2.gsmarena.com/vv/pics/samsung/samsung-galaxy-s24-ultra-5g-sm-s928-1.jpg",
    ],
    "samsung-galaxy-s26-ultra": [
        "https://fdn2.gsmarena.com/vv/pics/samsung/samsung-galaxy-s26-ultra-1.jpg",
    ],
}

OUT_DIR = os.environ.get("IMG_OUT", "/scrape/img2")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    for slug, urls in CANDIDATES.items():
        for url in urls:
            try:
                r = requests.get(url, impersonate="chrome", timeout=30,
                                 headers={"Referer": "https://www.gsmarena.com/"})
                if r.status_code == 200 and len(r.content) > 20000:
                    path = os.path.join(OUT_DIR, f"{slug}.jpg")
                    with open(path, "wb") as fh:
                        fh.write(r.content)
                    print(f"{slug}: OK {len(r.content)} bytes <- {url}")
                    break
                print(f"{slug}: skip {r.status_code} {len(r.content)} {url}")
            except Exception as exc:  # noqa: BLE001
                print(f"{slug}: ERR {url} {exc}")


if __name__ == "__main__":
    main()
