from api import *
import time,sys
cid=json.load(open("camp3_draft.json"))["id"]
last=None
for i in range(int(sys.argv[1])):
    c,r=post("/project-factory/v1/project-type/search",{"CampaignDetails":{"tenantId":T,"ids":[cid]}})
    cur=r["CampaignDetails"][0]; st=cur["status"]
    if st!=last: print(time.strftime("%H:%M:%S"),st, cur.get("projectId"), json.dumps({k:v for k,v in (cur.get("additionalDetails") or {}).items() if "error" in k.lower()})[:500]); last=st
    if st in ("created","failed"): break
    time.sleep(15)
c,r=post("/project-factory/v1/project-type/status",{"CampaignDetails":{"tenantId":T,"campaignNumber":cur["campaignNumber"]}})
print("status api",c,json.dumps(r)[:900])
