from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import sys

ROOT = Path(__file__).resolve().parents[1]


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.references = []
        self.ids = []
        self.images = []
        self.lang = None
        self.title_count = 0
        self.h1_count = 0
        self.main_ids = []
        self.skip_targets = []
        self.current_count = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "html":
            self.lang = attributes.get("lang")
        if tag == "title":
            self.title_count += 1
        if tag == "h1":
            self.h1_count += 1
        if tag == "main":
            self.main_ids.append(attributes.get("id"))
        if "id" in attributes:
            self.ids.append(attributes["id"])
        if "aria-current" in attributes:
            self.current_count += 1
        if tag in ("a", "link") and "href" in attributes:
            self.references.append((tag, "href", attributes["href"]))
        if tag in ("img", "script", "iframe", "source", "video", "audio") and "src" in attributes:
            self.references.append((tag, "src", attributes["src"]))
        if tag == "img":
            self.images.append(attributes)
        if tag == "a" and "skip-link" in attributes.get("class", "").split():
            self.skip_targets.append(attributes.get("href"))


def read_html(path):
    raw = path.read_bytes()
    for encoding in ("utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Impossible de décoder {path}")


def main():
    paths = sorted(
        path for path in ROOT.rglob("*")
        if path.is_file() and path.suffix.lower() in (".html", ".htm")
    )
    parsers = {}
    errors = []
    modern_paths = []

    for path in paths:
        relative = path.relative_to(ROOT)
        parser = PageParser()
        try:
            parser.feed(read_html(path))
            parser.close()
        except Exception as error:
            errors.append(f"{relative}: analyse HTML impossible: {error}")
            continue
        parsers[path.resolve()] = parser
        modern = path.parent == ROOT and path.suffix.lower() == ".html"
        if modern:
            modern_paths.append(path)
            if parser.lang != "fr":
                errors.append(f"{relative}: langue fr manquante")
            if parser.title_count != 1:
                errors.append(f"{relative}: {parser.title_count} éléments title")
            if parser.h1_count != 1:
                errors.append(f"{relative}: {parser.h1_count} éléments h1")
            if parser.main_ids != ["main-content"]:
                errors.append(f"{relative}: main doit avoir id=main-content")
            if parser.skip_targets != ["#main-content"]:
                errors.append(f"{relative}: lien d'évitement invalide")
            if parser.current_count != 1:
                errors.append(f"{relative}: {parser.current_count} attributs aria-current")
        if len(parser.ids) != len(set(parser.ids)):
            errors.append(f"{relative}: identifiants dupliqués")
        for image in parser.images:
            if "alt" not in image:
                errors.append(f"{relative}: image sans attribut alt: {image.get('src', '')}")
        for tag, attribute, reference in parser.references:
            if reference.lower().startswith("javascript:"):
                errors.append(f"{relative}: référence JavaScript interdite: {reference}")
            if not reference.lower().startswith("http://"):
                continue
            if modern or tag in ("img", "script", "iframe", "source", "video", "audio", "link"):
                errors.append(f"{relative}: ressource HTTP non sécurisée: {reference}")

    for path, parser in parsers.items():
        relative = path.relative_to(ROOT)
        for tag, attribute, reference in parser.references:
            parts = urlsplit(reference)
            if parts.scheme in ("http", "https", "mailto", "data", "javascript") or reference.startswith("//"):
                continue
            if not parts.path:
                if parts.fragment and unquote(parts.fragment) not in parser.ids:
                    errors.append(f"{relative}: fragment absent: {reference}")
                continue
            target = (path.parent / unquote(parts.path)).resolve()
            try:
                target.relative_to(ROOT)
            except ValueError:
                errors.append(f"{relative}: référence hors du site: {reference}")
                continue
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                errors.append(f"{relative}: référence locale absente: {reference}")
                continue
            if parts.fragment and target in parsers:
                if unquote(parts.fragment) not in parsers[target].ids:
                    errors.append(f"{relative}: fragment absent: {reference}")

    if errors:
        print("\n".join(f"ERREUR: {error}" for error in errors), file=sys.stderr)
        return 1
    print(f"OK: {len(modern_paths)} pages modernisées et {len(paths)} fichiers HTML vérifiés")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
