"""試運転用: 実際の記事で、直す前と直した後の読み取り結果を比べる(データは書き換えない)。"""
import functools, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import old_update_events as old, update_events as new
get = functools.lru_cache(maxsize=None)(new.http_get)
old.http_get = new.http_get = get
data = json.loads(new.DEFAULT_DATA.read_text(encoding="utf-8"))
norm = lambda u: u.rstrip("/")
listed = {norm(e["url"]): e for e in data["events"] if e["src"] == "collabo_cafe"}
items = {norm(i["url"]): i for i in new.fetch_collabo_list()}
for u, e in listed.items():
    if u not in items and "collabo-cafe.com" in u:
        items[u] = {"url": u + "/", "title": "", "list_category": "", "missing": True}
def run(mod, item):
    try:
        e = mod.resolve_collabo(item)
        return "-" if e is None else " | ".join([e["title"], e["venue"], e["city"], e["date"], e.get("dateEnd", "")])
    except mod.NeedsReview as x:
        return f"REVIEW {x}"
    except Exception as x:
        return f"ERROR {x!r}"
same = 0
for u, item in items.items():
    if item.get("missing"):
        try:
            import re
            m = re.search(r"<h1[^>]*>(.*?)</h1>", get(item["url"]), re.S)
            item["title"] = new.clean_title(m.group(1)) if m else ""
        except Exception as x:
            print("SKIP", u, repr(x)); continue
    a, b = run(old, item), run(new, item)
    e = listed.get(u)
    cur = " | ".join([e["title"], e["venue"], e["city"], e["date"], e.get("dateEnd", "")]) if e else "(未掲載)"
    if a == b and (a == cur): same += 1; continue
    print(("SAME   " if a == b else "CHANGED"), u.split("/")[-1], "<<", item["title"], "\n    old:", a, "\n    new:", b, "\n    cur:", cur)
print("old==new==current:", same, "of", len(items))
