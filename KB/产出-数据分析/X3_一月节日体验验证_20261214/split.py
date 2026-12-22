from get import *
split=[['box1','周年','09-04',10,1226,'activity_crafting'],['box2','周年','09-21',7,1226,'activity_crafting'],['egg','周年','09-14',7,1211,'circus_gacha']]
P('split.json').write_text(json.dumps(split))
with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(job,split))
