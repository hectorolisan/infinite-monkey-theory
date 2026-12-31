import re
from pathlib import Path

DOCS = Path(__file__).parent.parent / "docs"
HTML = (DOCS / "index.html").read_text(encoding="utf-8")


def test_script_only_uses_existing_elements():
    used = set(re.findall(r'byId\("([^"]+)"\)', (DOCS / "app.js").read_text(encoding="utf-8")))

    assert used
    assert used <= set(re.findall(r'\bid="([^"]+)"', HTML))


def test_local_files_exist():
    files = re.findall(r'(?:src|href)="(?!https:)([^"]+)"', HTML)

    assert files
    assert all((DOCS / file).is_file() for file in files)


def test_page_respects_its_own_csp():
    assert "script-src 'self'; style-src 'self'" in HTML
    assert not re.search(r'<script(?![^>]*\bsrc=)|<style|\sstyle="|\son\w+="', HTML)
