# 0.2.1: characters whose own printings sat in a secondary group
import json
m=json.load(open('map2.json'))
m.update({'但':'但#2','喉':'喉#4','啥':'啥#2','唅':'啥','聒':'聒#2','挖':'挖#2','箕':'箕#2','萍':'萍#2','梁':'梁#2','誼':'誼#2','諠':'誼','壤':'壤#2','樸':'樸#2','藤':'藤#2','朧':'朧#2'})
m.pop('訢',None);json.dump(m,open('map2.json','w'),ensure_ascii=False)
