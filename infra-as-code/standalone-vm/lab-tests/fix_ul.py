import json,os
from api import *
d=json.load(open("acl.json"))
used={a["id"] for a in d["actions"]}
ids=[i for i in range(4127,4400) if i not in used][:2]
tmpl=[a for a in d["actions"] if a["id"]==4105][0]
created=[]
for i,(u,nm) in zip(ids,(("/project/user-location/v1/_create","User location create"),("/project/user-location/v1/_search","User location search"))):
    a=dict(tmpl); a.update({"id":i,"url":u,"name":nm,"displayName":nm})
    c,r=post("/mdms-v2/v2/_create/ACCESSCONTROL-ACTIONS-TEST.actions-test",{"Mdms":{"tenantId":"demo","schemaCode":"ACCESSCONTROL-ACTIONS-TEST.actions-test","data":a,"isActive":True}})
    print("action",i,u,c,json.dumps(r)[:200] if c>=300 else r["mdms"][0]["uniqueIdentifier"]); created.append({"action":a,"status":c})
    for role in ("DISTRIBUTOR","WAREHOUSE_MANAGER"):
        ra={"actionid":str(i),"rolecode":role,"tenantid":"demo","actioncode":""}
        c,r=post("/mdms-v2/v2/_create/ACCESSCONTROL-ROLEACTIONS.roleactions",{"Mdms":{"tenantId":"demo","schemaCode":"ACCESSCONTROL-ROLEACTIONS.roleactions","data":ra,"isActive":True}})
        print("  roleaction",role,c,json.dumps(r)[:200] if c>=300 else r["mdms"][0]["uniqueIdentifier"]); created.append({"roleaction":ra,"status":c})
json.dump({"note":"before 2026-12-11: no actions-test record for /project/user-location/v1/_create or _search; records below were added","created":created},open(os.path.expanduser("~/hcm-secrets-backup/mdms-user-location-actions-added-2026-12-11.json"),"w"),indent=1)
