"""Makes what Cloudflare Pages serves from a checkout of the branch `site`.

    uv run python -m codingsite.combine --site SITE --out STAGE

Each book owns one folder at the top of SITE, such as `ftc-lessons-java/`, and keeps in it its own
`_redirects`, `_routes.json` and `_headers`, which Pages reads only at the site's root. STAGE gets
each book's folder without those files, the root files made from all of them, and `site-root/`
here: the welcome page, the 404 page and its picture. SITE's `.git` and `.github` are left out.
"""

import argparse
import json
import shutil
from pathlib import Path

ROOT_FILES = ("_redirects", "_routes.json", "_headers")
LEFT_OUT = (".git", ".github")
SITE_ROOT = Path(__file__).resolve().parents[2] / "site-root"


def books(site: Path) -> list[Path]:
    """Each book's folder, by name."""
    return sorted(p for p in site.iterdir() if p.is_dir() and p.name not in LEFT_OUT)


def redirects(parts: list[str]) -> str:
    """Each book's redirect lines, in the order of its folder's name."""
    return "".join(part if part.endswith("\n") else part + "\n" for part in parts if part.strip())


def routes(parts: list[dict]) -> str:
    """One `_routes.json` holding each book's include and exclude rules."""
    include = [rule for part in parts for rule in part.get("include", [])]
    exclude = [rule for part in parts for rule in part.get("exclude", [])]
    return json.dumps({"version": 1, "include": include, "exclude": exclude}, indent=2) + "\n"


def stage(site: Path, out: Path, site_root: Path = SITE_ROOT) -> None:
    """Writes STAGE from SITE, as the module says."""
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    found: dict[str, list[str]] = {name: [] for name in ROOT_FILES}
    for book in books(site):
        shutil.copytree(book, out / book.name)
        for name in ROOT_FILES:
            if (book / name).is_file():
                found[name].append((book / name).read_text(encoding="utf-8"))
                (out / book.name / name).unlink()
    (out / "_redirects").write_text(redirects(found["_redirects"]), encoding="utf-8")
    (out / "_headers").write_text(redirects(found["_headers"]), encoding="utf-8")
    if found["_routes.json"]:
        parts = [json.loads(text) for text in found["_routes.json"]]
        (out / "_routes.json").write_text(routes(parts), encoding="utf-8")
    for path in sorted(site_root.iterdir()):
        shutil.copy2(path, out / path.name)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--site", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    stage(args.site.resolve(), args.out.resolve())


if __name__ == "__main__":
    main()
