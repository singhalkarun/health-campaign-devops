import json
d=json.load(open("acl.json")); acts=d["actions"]; ra=d["roleactions"]
print(ra[0]); 
byurl={}
for a in acts: byurl.setdefault(a["url"],[]).append(a["id"])
roles={}
for x in ra: roles.setdefault(int(x["actionid"]),set()).add(x["rolecode"])
sr=json.load(open("svcreg.json"))
paths=sorted({a["path"] for s in sr for a in s["actions"]}|{"/project/v1/_search","/boundary-service/boundary-relationships/_search","/mdms-v2/v2/_search","/access/v1/actions/mdms/_get","/project/check/bandwidth","/health-project/check/bandwidth","/user/_logout","/worker/v1/_search","/worker/v1/bulk/_update","/localization/messages/v1/_search","/error-handler/handle-error","/dashboard-analytics/dashboard/getChartV2"})
FR=["DISTRIBUTOR","REGISTRAR","WAREHOUSE_MANAGER","SUPERVISOR","HEALTH_FACILITY_WORKER"]
res={}
for p in paths:
    rs=set()
    for i in byurl.get(p,[]): rs|=roles.get(int(i),set())
    res[p]=sorted(rs)
    miss=[x for x in ("DISTRIBUTOR","REGISTRAR") if x not in rs]
    if not(("DISTRIBUTOR" in rs) or ("REGISTRAR" in rs)): print("NOT for DISTRIBUTOR/REGISTRAR:",p,"ids",byurl.get(p,[]),"fieldroles",[x for x in FR if x in rs],"nroles",len(rs))
json.dump(res,open("acl_paths.json","w"))
print("roles with stock recon create:",res["/stock/reconciliation/v1/_create"])
print("roles with stock create:",res["/stock/v1/_create"])
