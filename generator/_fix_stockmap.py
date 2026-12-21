# -*- coding: utf-8 -*-
"""修正 _STOCK_BY_SLUG 內誤指到 stock（舊 jpg 群）的兩個 key：
   agarwood-kyara-resin-macro  → agarwood-kyara-highresin-closeup（stock2）
   agarwood-seedling-planting  → agarwood-seedling-nursery（stock2）
_CRED2（stock2）優先查詢，指向 stock 名會查不到 → 卡片無圖。
"""
import io

p = r"D:\_____325WWW______21站\oudzoo.com\generator\build.py"
s = io.open(p, encoding="utf-8").read()

i = s.index("_STOCK_BY_SLUG = {")
j = s.index("\n}\n", i) + 3
blk = s[i:j]
blk2 = blk.replace('"agarwood-kyara-resin-macro"', '"agarwood-kyara-highresin-closeup"')
blk2 = blk2.replace('"agarwood-seedling-planting"', '"agarwood-seedling-nursery"')
io.open(p, "w", encoding="utf-8").write(s[:i] + blk2 + s[j:])
print("替換：kyara", blk.count('"agarwood-kyara-resin-macro"'), "處；sapling", blk.count('"agarwood-seedling-planting"'), "處")
