from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urlsplit
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
RETRY_STATUSES = {429, 500, 502, 503, 504}
WARNING_STATUSES = {400, 401, 403, 429}


class ExternalParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        reference = None
        if tag in ("a", "link"):
            reference = attributes.get("href")
        elif tag in ("img", "script", "iframe", "source", "video", "audio"):
            reference = attributes.get("src")
        if not reference:
            return
        parts = urlsplit(reference)
        if parts.scheme in ("http", "https"):
            self.urls.add(urldefrag(reference)[0])


def collect_urls():
    urls = set()
    for path in sorted(ROOT.glob("*.html")):
        parser = ExternalParser()
        parser.feed(path.read_text(encoding="utf-8"))
        parser.close()
        urls.update(parser.urls)
    return sorted(urls)


def request_status(url):
    command = [
        "curl",
        "-L",
        "--max-time",
        "25",
        "--connect-timeout",
        "10",
        "-A",
        "Mozilla/5.0 (compatible; survenue-link-check/1.0; +https://github.com/ncordier/survenue)",
        "-H",
        "Accept: text/html,application/pdf;q=0.9,*/*;q=0.8",
        "-sS",
        "-o",
        "/dev/null",
        "-w",
        "%{http_code}",
        url,
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    except (subprocess.TimeoutExpired, OSError) as error:
        return None, str(error)
    if result.returncode != 0:
        return None, result.stderr.strip() or f"curl a échoué avec le code {result.returncode}"
    try:
        return int(result.stdout.strip()), None
    except ValueError:
        return None, f"Réponse curl illisible: {result.stdout.strip()}"


def check_url(url):
    last_error = None
    last_status = None
    for attempt in range(3):
        status, error = request_status(url)
        if status is not None and status not in RETRY_STATUSES:
            return url, status, None
        last_status = status
        last_error = error or f"HTTP {status}"
        if attempt < 2:
            time.sleep(2 ** attempt)
    if last_status in WARNING_STATUSES:
        return url, last_status, None
    return url, None, last_error


def main():
    urls = collect_urls()
    if not urls:
        print("ERREUR: aucune URL externe trouvée", file=sys.stderr)
        return 1
    with ThreadPoolExecutor(max_workers=6) as executor:
        results = list(executor.map(check_url, urls))
    failures = 0
    warnings = 0
    for url, status, error in results:
        if error:
            failures += 1
            print(f"ERREUR: {url} — {error}")
        elif status in WARNING_STATUSES:
            warnings += 1
            print(f"ATTENTION: {url} — HTTP {status}, accès à vérifier manuellement")
        elif status is None or status <= 0 or status >= 400:
            failures += 1
            print(f"ERREUR: {url} — HTTP {status}")
        else:
            print(f"OK: {url} — HTTP {status}")
    print(f"{len(urls)} URL vérifiées: {failures} échec(s), {warnings} avertissement(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
