import glob, re, io
for f in sorted(glob.glob(r"D:\_____325WWW______21站\oudzoo.com\articles\*.html")):
    h = io.open(f, encoding="utf-8").read()
    if "wood-specimen" in h:
        m = re.search(r'<img[^>]*wood-specimen[^>]*>', h)
        print(f.split("\\")[-1], "|", m.group(0) if m else "no img tag")
