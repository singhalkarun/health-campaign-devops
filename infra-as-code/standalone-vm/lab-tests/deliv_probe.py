import json
from api import *
V="40517e2f-6223-4533-b327-199fd4edd111"
c,r=post("/project/v1/_search?tenantId=demo&limit=10&offset=0",{"Projects":[{"tenantId":"demo","id":V}]})
p=r["Project"][0]
print(c, p["projectType"], p.get("projectTypeId"), p["startDate"], p["endDate"], json.dumps(p.get("targets"))[:300])
print(json.dumps(p.get("additionalDetails"))[:1500])
c,r=post("/project/resource/v1/_search?tenantId=demo&limit=20&offset=0",{"ProjectResource":{"projectId":[V]}})
print(c, json.dumps(r)[:1200])
