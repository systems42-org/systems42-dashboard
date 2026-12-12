"""A page's `translations:` (meta#143): the title in other languages shows in
the page head, and the search finds the page by them, as by an alias. No pytest.

Run from the dashboard dir:
    .venv/bin/python tests/test_translations.py
"""
import os
from pathlib import Path
import re
import sys
import tempfile

PAGES = {
    ("domain-terms", "DT-001-training-provider"):
        "type: domain-term\ntitle: Training provider\nstatus: draft\n"
        "translations: {fr: Organisme de formation, de: Schulungsanbieter}\n",
    ("stakeholders", "STK-001-trainer"):
        "type: stakeholder\ntitle: Trainer\nstatus: draft\ntranslations: {de: \"Trainerin <b>\"}\n",
    # not a map of two-letter codes to text: nothing shows, nothing breaks
    ("domain-terms", "DT-002-exam"):
        "type: domain-term\ntitle: Exam\nstatus: draft\ntranslations: [Prüfung]\n",
    ("domain-terms", "DT-003-session"):
        "type: domain-term\ntitle: Session\nstatus: draft\ntranslations: {german: Sitzung, de: ''}\n",
}


def _translations(page):
    m = re.search(r'<dl class="issue-fields" id="translations">(.*?)</dl>', page, re.S)
    return re.findall(r'<dt>(.*?)</dt>\s*<dd lang="([^"]*)">(.*?)</dd>', m.group(1), re.S) if m else None


with tempfile.TemporaryDirectory() as temp:
    wiki = Path(temp) / "wiki"
    for (folder, stem), fields in PAGES.items():
        (wiki / folder).mkdir(parents=True, exist_ok=True)
        (wiki / folder / f"{stem}.md").write_text(
            f"---\nid: {'-'.join(stem.split('-')[:2])}\n{fields}---\n\n"
            "**Definition.** Text.\n", encoding="utf-8")
    os.environ.update(WIKI_DIR=str(wiki), DASH_STARTUP_GRACE="3600")
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import app

    with app.app.test_client() as client:
        def get(url):
            response = client.get(url)
            assert response.status_code == 200, url
            return response.get_data(as_text=True)

        assert _translations(get("/page/domain-terms/DT-001-training-provider")) == [
            ("DE", "de", "Schulungsanbieter"), ("FR", "fr", "Organisme de formation")]
        assert _translations(get("/page/stakeholders/STK-001-trainer")) == [("DE", "de", "Trainerin &lt;b&gt;")], \
            "a translation is text, not markup"
        assert _translations(get("/page/domain-terms/DT-002-exam")) is None
        assert _translations(get("/page/domain-terms/DT-003-session")) is None

        data = client.get("/search.json").get_json()
        records = {r["id"]: r for r in data["records"]}
        assert records["DT-001"]["aliases"] == ["Schulungsanbieter", "Organisme de formation"]
        assert records["STK-001"]["aliases"] == ["Trainerin <b>"]
        assert ["training provider", "schulungsanbieter", "organisme de formation"] in data["synonyms"]

print("ok test_translations")
