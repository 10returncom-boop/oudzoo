import sys,re
t=open("bodies_overview.py",encoding="utf-8").read()
bad="区分发关这个时间对错问题实质产级质种优术义场她还为与专业书习惯简体汉语讲读说写认识别样样样"
hits=[c for c in "区分发关这个时间对错问题实质产级质种优术义场她为与专业书习惯语讲读说写样贝习" if c in t]
print("疑似簡體字:", sorted(set(hits)))
