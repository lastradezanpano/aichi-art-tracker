import json,subprocess,sys,shutil
from pathlib import Path
d=Path("/tmp/t"); d.mkdir(exist_ok=True); shutil.copy("data/events.json",d/"events.json")
subprocess.run([sys.executable,"scripts/update_events.py","--data",str(d/"events.json")],check=True)
k=lambda e:(e["url"],e["title"]); a={k(e):e for e in json.load(open("data/events.json"))["events"]}; b={k(e):e for e in json.load(open(d/"events.json"))["events"]}
print("before",len(a),"after",len(b)); print("REMOVED",[a[x] for x in a.keys()-b.keys()]); print("ADDED",[b[x] for x in b.keys()-a.keys()])
print("MODIFIED",[(a[x],b[x]) for x in a.keys()&b.keys() if a[x]!=b[x]])
print((d/"scrape_status.json").read_text())
