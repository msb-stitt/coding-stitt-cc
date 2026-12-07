"""combine.py on made-up books."""

import json
from pathlib import Path

from codingsite.combine import stage


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def made_up(tmp: Path) -> tuple[Path, Path]:
    site, root = tmp / "site", tmp / "site-root"
    write(site / ".github/workflows/deploy.yml", "on: push\n")
    write(site / "a-book/ver/v1/index.html", "a")
    write(site / "a-book/_redirects", "/a-book /a-book/ver/v1/ 302\n")
    write(site / "a-book/_routes.json", json.dumps({"version": 1, "include": ["/a-book/media/*"]}))
    write(site / "a-book/_headers", "/a-book/media/i.jsonc\n  Content-Type: application/json\n")
    write(site / "a-book/ver/v1/_redirects", "a page's own file, kept")
    write(site / "b-book/ver/v2/index.html", "b")
    write(site / "b-book/_redirects", "/b-book /b-book/ver/v2/ 302")
    write(root / "index.html", "welcome")
    write(root / "404.html", "not found")
    return site, root


def test_the_root_files_hold_each_books_lines(tmp_path: Path) -> None:
    site, root = made_up(tmp_path)
    out = tmp_path / "stage"
    stage(site, out, root)
    assert (out / "_redirects").read_text() == (
        "/a-book /a-book/ver/v1/ 302\n/b-book /b-book/ver/v2/ 302\n"
    )
    assert json.loads((out / "_routes.json").read_text()) == {
        "version": 1,
        "include": ["/a-book/media/*"],
        "exclude": [],
    }
    assert "/a-book/media/i.jsonc" in (out / "_headers").read_text()


def test_the_books_pages_and_the_welcome_are_served_but_not_their_own_root_files(
    tmp_path: Path,
) -> None:
    site, root = made_up(tmp_path)
    out = tmp_path / "stage"
    stage(site, out, root)
    served = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    assert served == [
        "404.html",
        "_headers",
        "_redirects",
        "_routes.json",
        "a-book/ver/v1/_redirects",
        "a-book/ver/v1/index.html",
        "b-book/ver/v2/index.html",
        "index.html",
    ]
