from api import *
c,r=post("/mdms-v2/v1/_search",{"MdmsCriteria":{"tenantId":"demo","moduleDetails":[{"moduleName":"ACCESSCONTROL-ACTIONS-TEST","masterDetails":[{"name":"actions-test"}]},{"moduleName":"ACCESSCONTROL-ROLEACTIONS","masterDetails":[{"name":"roleactions"}]},{"moduleName":"ACCESSCONTROL-ROLES","masterDetails":[{"name":"roles"}]}]}})
acts=r["MdmsRes"]["ACCESSCONTROL-ACTIONS-TEST"]["actions-test"]; ra=r["MdmsRes"]["ACCESSCONTROL-ROLEACTIONS"]["roleactions"]
json.dump({"actions":acts,"roleactions":ra,"roles":r["MdmsRes"].get("ACCESSCONTROL-ROLES",{}).get("roles",[])},open("acl.json","w"))
print(len(acts),len(ra))
byurl={}
for a in acts: byurl.setdefault(a["url"],[]).append(a["id"])
roles={}
for x in ra: roles.setdefault(x["actionid"],set()).add(x["rolecode"])
import sys
sr=json.load(open("svcreg.json"))
paths=sorted({a["path"] for s in sr for a in s["actions"]}|{"/project/v1/_search","/boundary-service/boundary-relationships/_search","/mdms-v2/v2/_search","/access/v1/actions/mdms/_get","/project/check/bandwidth","/health-project/check/bandwidth","/user/_logout","/worker/v1/_search","/worker/v1/bulk/_update","/localization/messages/v1/_search","/error-handler/handle-error","/dashboard-analytics/dashboard/getChartV2","/health-individual/v1/_search","/egov-hrms/employees/_search"})
for p in paths:
    ids=byurl.get(p,[])
    rs=set()
    for i in ids: rs|=roles.get(i,set())
    fw={"DISTRIBUTOR","REGISTRAR","WAREHOUSE_MANAGER","SUPERVISOR","HEALTH_FACILITY_WORKER"}&rs
    print(p,"| action ids",ids,"| field roles",sorted(fw),"| n roles",len(rs))
