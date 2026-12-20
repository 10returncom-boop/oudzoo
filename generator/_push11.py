# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import push_seo
slugs = ["how-to-identify","look-grain","smell-identify","water-test","burn-test","oil-judge","grade-identify","fake-agarwood","pressed-oil","medicine-sink","origin-fake","gcms-analysis"]
urls = ["https://oudzoo.com/articles/%s.html" % s for s in slugs]
cfg = push_seo.load_config()
push_seo.push_indexnow(urls, cfg)
push_seo.push_baidu(urls, cfg)
