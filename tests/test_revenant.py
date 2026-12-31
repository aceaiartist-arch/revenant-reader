import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
import revenant

def run():
    with tempfile.TemporaryDirectory() as d:
        revenant.STORE = Path(d) / "library.json"
        raw = (Path(__file__).parent / "fixtures/article.html").read_text()
        item, new = revenant.add(revenant.make_item(raw, "https://example.com/x", ["calm"]))
        assert new and item["title"] == "The Library That Refused To Die", item
        assert "Subscribe" not in item["body"] and "quiet shelf" in item["body"]
        assert item["words"] > 60 and item["read_min"] >= 1
        _, dup = revenant.add(revenant.make_item(raw, "https://example.com/x", ["calm"]))
        assert not dup, "dedupe failed"
        n,d = revenant.import_pocket(Path(__file__).parent / "fixtures/pocket-export.html"); assert (n,d)==(2,0),(n,d)
        items = revenant.load()
        assert len(items) == 3 and items[1]["tags"] == ["calm", "essays"]
        print("SELF-TEST PASS: extract+clean, dedupe, pocket-import(2), tags, reading-time")

if __name__ == "__main__":
    run()
