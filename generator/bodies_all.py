# -*- coding: utf-8 -*-
"""全文正文彙整：各分類正文模組在此合併，content_data 統一掛載。

新增一個分類時，只要在這裡 import 並 update 即可。
"""

ALL_SECS = {}

_MODULES = []

try:
    from bodies_overview import SECS as _OVERVIEW
    _MODULES.append(_OVERVIEW)
except ImportError:
    pass

try:
    from bodies_overview2 import SECS as _OVERVIEW2
    _MODULES.append(_OVERVIEW2)
except ImportError:
    pass

try:
    from bodies_botany import SECS as _BOTANY
    _MODULES.append(_BOTANY)
except ImportError:
    pass

try:
    from bodies_botany2 import SECS as _BOTANY2
    _MODULES.append(_BOTANY2)
except ImportError:
    pass

try:
    from bodies_formation import SECS as _FORMATION
    _MODULES.append(_FORMATION)
except ImportError:
    pass

try:
    from bodies_origin import SECS as _ORIGIN
    _MODULES.append(_ORIGIN)
except ImportError:
    pass

try:
    from bodies_origin2 import SECS as _ORIGIN2
    _MODULES.append(_ORIGIN2)
except ImportError:
    pass

try:
    from bodies_quality import SECS as _QUALITY
    _MODULES.append(_QUALITY)
except ImportError:
    pass

try:
    from bodies_form import SECS as _FORM
    _MODULES.append(_FORM)
except ImportError:
    pass

try:
    from bodies_form2 import SECS as _FORM2
    _MODULES.append(_FORM2)
except ImportError:
    pass

try:
    from bodies_way import SECS as _WAY
    _MODULES.append(_WAY)
except ImportError:
    pass

try:
    from bodies_appraisal import SECS as _APPRAISAL
    _MODULES.append(_APPRAISAL)
except ImportError:
    pass

try:
    from bodies_industry import SECS as _INDUSTRY
    _MODULES.append(_INDUSTRY)
except ImportError:
    pass

try:
    from bodies_law import SECS as _LAW
    _MODULES.append(_LAW)
except ImportError:
    pass

try:
    from bodies_culture import SECS as _CULTURE
    _MODULES.append(_CULTURE)
except ImportError:
    pass

for _m in _MODULES:
    ALL_SECS.update(_m)

try:
    from bodies_deep import SECS as _DEEP
    _MODULES.append(_DEEP)
except ImportError:
    pass


# 深度版最後覆蓋（確保蓋掉同名舊版）
try:
    from bodies_deep import SECS as _DEEP
    ALL_SECS.update(_DEEP)
except ImportError:
    pass

# 深度改寫批次（每批一個模組，全部在檔尾覆蓋）
for _mod in ("bodies_deep_appraisal", "bodies_deep_quality", "bodies_deep_quality2", "bodies_deep_qa", "bodies_deep_formA", "bodies_deep_formB", "bodies_deep_formC", "bodies_deep_wayA", "bodies_deep_wayB", "bodies_deep_faq_form", "bodies_deep_faq_form2", "bodies_deep_faq_way", "bodies_deep_industryA", "bodies_deep_industryB", "bodies_deep_law", "bodies_deep_indlaw2", "bodies_deep_culture", "bodies_deep_formation", "bodies_deep_overview", "bodies_deep_botany", "bodies_deep_originA", "bodies_deep_originB", "bodies_deep_originC"):
    try:
        _m = __import__(_mod, fromlist=["SECS"])
        ALL_SECS.update(_m.SECS)
    except ImportError:
        pass


# 厚度補充（追加節，不覆蓋原節；若有「小結」則插入其前）
for _mod in ("bodies_deep_thickenA", "bodies_deep_thickenB"):
    try:
        _m = __import__(_mod, fromlist=["EXTRA"])
        for _k, _v in _m.EXTRA.items():
            _cur = list(ALL_SECS.get(_k, []))
            if _cur and (_cur[-1].get("sid") in ("takeaway", "summary")):
                ALL_SECS[_k] = _cur[:-1] + list(_v) + [_cur[-1]]
            else:
                ALL_SECS[_k] = _cur + list(_v)
    except ImportError:
        pass