from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

URL = "https://raw.githubusercontent.com/ryanschaub/Mobile-Games-A-B-Testing-with-Cookie-Cats/HEAD/cookie_cats.csv"
PATH = Path(__file__).parents[1] / "data" / "cookie_cats.csv"

if not PATH.exists():
    PATH.parent.mkdir(exist_ok=True)
    urlretrieve(URL, PATH)

d = pd.read_csv(PATH)
assert len(d) == 90189 and d.userid.is_unique
print("ok,", len(d), "players")
