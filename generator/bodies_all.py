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
