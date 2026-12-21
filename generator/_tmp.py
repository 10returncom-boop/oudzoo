import json,os
p='_gen_in.json'
d=json.load(open(p,encoding='utf-8'))
d=[x for x in d if x['name']=='agarwood-price-weighing-table']
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
