from fw import *
import api,subprocess
def errs(r): return re.findall(r"errorCode=[^,)]*|errorMessage=[^,]*",json.dumps(r))[:6] or re.sub(r"authToken[^,]*,","",json.dumps(r) if not isinstance(r,str) else r)[:260]
RI["ts"]=now()
roles=[x["code"] for x in UI["roles"]]
bw={"data":[{"id":1,"name":"John Doe","age":30,"email":"johndoe@example.com"}]}
for p,b in (("/health-project/check/bandwidth?tenantId=demo",bw),("/project/check/bandwidth?tenantId=demo",bw),("/health-project/v1/_search?tenantId=demo&limit=10&offset=0",{"Projects":[{"tenantId":T,"id":V}]}),("/health-project/staff/v1/_search?tenantId=demo&limit=10&offset=0",{"ProjectStaff":{"staffId":[U]}}),("/project/v1/_search?tenantId=demo&limit=10&offset=0",{"Projects":[{"tenantId":T,"id":V}]}),("/project/task/v1/_search?tenantId=demo&limit=10&offset=0",{"Task":{"projectId":[V]}}),("/household/v1/_search?tenantId=demo&limit=2&offset=0",{"Household":{"localityCode":LOC}})):
    c,r=post(p,b); print(p.split("?")[0],c,errs(r) if c>=300 else "ok")
for u in ("/console/","/project-factory/health","/digit-ui/","/workbench-ui/"):
    print(u,subprocess.run(["curl","-s","-o","/dev/null","-m","15","-w","%{http_code}",B+u],capture_output=True,text=True).stdout)
c,r=post("/access/v1/actions/mdms/_get",{"roleCodes":roles,"tenantId":T,"actionMaster":"actions-test","enabled":True}); print("ACCESS with ts",c,errs(r) if c>=300 else len(r.get("actions",[])))
c,r=post("/beneficiary-idgen/id/id_pool/_dispatch",{"clientInfo":{"tenantId":T,"count":2,"deviceUuid":"labtest-device-1","deviceInfo":"Lab test device","fetchAllocatedIds":False}}); print("IDPOOL dispatch",c,errs(r) if c>=300 else {k:(len(v) if isinstance(v,list) else v) for k,v in r.items() if k not in("ResponseInfo","responseInfo")})
ul={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"projectId":V,"latitude":-24.68,"longitude":33.53,"locationAccuracy":5.0,"boundaryCode":LOC,"action":"LOCATION_CAPTURE","rowVersion":1,"clientAuditDetails":ca()}
c,r=post("/project/user-location/v1/_create",{"UserActions":[ul]}); print("USER-LOCATION create",c,errs(r) if c>=300 else "ok")
c,r=post("/project/user-location/v1/_search?tenantId=demo&limit=10&offset=0",{"UserAction":{"projectId":V,"createdBy":U}}); print("USER-LOCATION search",c,errs(r) if c>=300 else {k:(len(v) if isinstance(v,list) else "") for k,v in r.items()})
c,r=api.post("/project/staff/v1/_create",{"ProjectStaff":{"tenantId":T,"userId":"0b4ce765-6347-4243-8933-2c6cfa2c6881","projectId":V,"startDate":now()-86400000,"endDate":now()+30*86400000}}); print("WM staff create (user uuid)",c,errs(r) if c>=300 else r["ProjectStaff"]["id"])
