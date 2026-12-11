from api import *
cid=json.load(open("camp3_draft.json"))["id"]
c,r=post("/project-factory/v1/project-type/search",{"CampaignDetails":{"tenantId":T,"ids":[cid]}})
cur=r["CampaignDetails"][0]
print("campaign:",cur["status"],"projectId:",cur.get("projectId"),{k:str(v)[:300] for k,v in (cur.get("additionalDetails") or {}).items() if "error" in k.lower()})
c,r=post("/project-factory/v1/project-type/status",{"CampaignDetails":{"tenantId":T,"campaignNumber":cur["campaignNumber"]}})
cs=r.get("CampaignStatus",{})
print("summary:",json.dumps(cs.get("summary"))[:400])
for p in cs.get("processes",[]): print("  ",p["processname"],p["status"])
