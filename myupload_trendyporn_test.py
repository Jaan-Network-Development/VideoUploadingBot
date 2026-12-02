"""TEMPORARY test: send only trendyporn videos (tp-*.mp4 in the downloads folder) to myupload.

python myupload_trendyporn_test.py            upload every tp-* video that has a download_url
python myupload_trendyporn_test.py --limit 1  only the first one (good for a first try)
python myupload_trendyporn_test.py --watch    keep scanning every 2 min for new downloads

Never deletes anything and never touches the other sources' videos.
"""
import sys
import time

import common
import config
import myupload

PREFIX = "tp-"
WATCH_INTERVAL_S = 2 * 60


def run_once(limit=None):
    folder = config.SOURCES["hqporner"]["videos_dir"]   # the downloader's flat 'downloads' folder
    videos = [v for v in common.queue(folder, include_uploaded=True) if v.name.startswith(PREFIX)]
    print(f"{len(videos)} trendyporn videos in {folder}")
    done = 0
    for v in videos:
        if limit and done >= limit:
            break
        if not common._meta(v).get("download_url"):
            print(f"skip {v.name}: no download_url in the .json (downloaded before the change)")
            continue
        print(f"[trendyporn] {v.name}")
        link = myupload.ensure_link(v)
        print(f"  -> {link}")
        done += bool(link)
    print(f"done, {done} uploaded")


def main(limit=None, watch=False):
    if not myupload.enabled():
        raise SystemExit("myupload disabled: set MYUPLOAD_API_KEY in .env")
    while True:
        try:
            run_once(limit)
        except Exception as e:  # noqa: BLE001
            print(f"pass failed: {e!r:.300}", flush=True)
        if not watch:
            return
        print(f"sleeping {WATCH_INTERVAL_S // 60} min ...", flush=True)
        time.sleep(WATCH_INTERVAL_S)


if __name__ == "__main__":
    args = sys.argv[1:]
    main(int(args[args.index("--limit") + 1]) if "--limit" in args else None, "--watch" in args)
