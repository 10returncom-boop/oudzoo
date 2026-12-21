# -*- coding: utf-8 -*-
import re, io
for slug in ("royal-agarwood", "bead-size-count", "what-is-agarwood"):
    h = io.open(r"D:\_____325WWW______21站\oudzoo.com\articles\%s.html" % slug, encoding="utf-8").read()
    ti = re.findall(r"<title>(.*?)</title>", h)
    og = re.findall(r'property="og:title" content="(.*?)"', h)
    de = re.findall(r'name="description" content="(.{0,70})', h)
    print(slug)
    print("  title:", ti)
    print("  og   :", og)
    print("  desc :", de)
