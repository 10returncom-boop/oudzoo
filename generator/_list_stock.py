# -*- coding: utf-8 -*-
import io, json
ROOT = r"D:\_____325WWW______21站\oudzoo.com"
c = json.load(io.open(ROOT + r"\generator\stock2_credits.json", encoding="utf-8"))
for x in c:
    print(x["key"], "|", x.get("caption", "")[:70], "|", x.get("license", ""))
