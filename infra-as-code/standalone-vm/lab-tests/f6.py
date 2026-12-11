from fw import *
import api
def errs(r): return re.findall(r"errorCode=[^,)]*|errorMessage=[^,]*",json.dumps(r))[:6] or re.sub(r"authToken[^,]*,","",json.dumps(r) if not isinstance(r,str) else r)[:260]
roles=[x["code"] for x in UI["roles"]]
bw={"data":[{"id":1,"name":"John Doe","age":30,"email":"johndoe@example.com","address":{"street":"123 Main Street","city":"New York","state":"NY","zipcode":"10001"}}]}
for p in ("/project/check/bandwidth?tenantId=demo","/health-project/check/bandwidth?tenantId=demo"):
    c,r=post(p,bw); print("BANDWIDTH",p,c,errs(r) if c>=300 else r)
c,r=post("/access/v1/actions/mdms/_get",{"roleCodes":roles,"tenantId":T,"actionMaster":"actions-test","enabled":True}); print("ACCESS",c,errs(r) if c>=300 else len(r.get("actions",[])))
c,r=post("/access/v1/actions/mdms/_get?tenantId=demo",{"roleCodes":roles,"tenantId":T,"actionMaster":"actions-test","enabled":True}); print("ACCESS+tenant q",c,errs(r) if c>=300 else len(r.get("actions",[])))
c,r=post("/worker/v1/_search?tenantId=demo&limit=10&offset=0",{"workerSearch":{"tenantId":T,"individualId":[U]}}); print("WORKER search",c,errs(r) if c>=300 else {k:(len(v) if isinstance(v,list) else "") for k,v in r.items() if k!="ResponseInfo"})
c,r=post("/beneficiary-idgen/id/id_pool/_dispatch",{"ClientInfo":{"tenantId":T,"count":2,"deviceUuid":"labtest-device-1","deviceInfo":"Lab test device","fetchAllocatedIds":False}}); print("IDPOOL dispatch",c,errs(r) if c>=300 else {k:(len(v) if isinstance(v,list) else v) for k,v in r.items() if k not in("ResponseInfo","responseInfo")})
c,r=post("/project/user-location/v1/_create",{"UserLocation":[{"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"projectId":V,"latitude":-24.68,"longitude":33.53,"locationAccuracy":5.0,"boundaryCode":LOC,"action":"LOCATION_CAPTURE","rowVersion":1,"clientAuditDetails":ca()}]}); print("USER-LOCATION create",c,errs(r) if c>=300 else "ok")
c,r=post("/egov-notification-push/device-token/v1/_register?tenantId=demo",{"deviceToken":{"tenantId":T,"userUuid":U,"deviceToken":"labtest-token-not-real","deviceType":"ANDROID"}}); print("PUSH register",c,errs(r))
# staff retry
c,r=api.post("/project/staff/v1/_create",{"ProjectStaff":{"tenantId":T,"userId":"f69fc140-8818-422e-8c1d-73a37f00f986","projectId":V,"startDate":now()-86400000,"endDate":now()+30*86400000}}); print("WM staff create",c,errs(r) if c>=300 else r["ProjectStaff"]["id"])
c,r=api.post("/individual/v1/_search?tenantId=demo&limit=5&offset=0",{"Individual":{"userUuid":["f69fc140-8818-422e-8c1d-73a37f00f986"]}}); print("WM individual by userUuid",c,[(i["id"],i.get("userId"),i.get("userUuid")) for i in r.get("Individual",[])] if c==200 else errs(r))
c,r=api.post("/individual/v1/_search?tenantId=demo&limit=5&offset=0",{"Individual":{"username":["labtest-wm1"]}}); print("WM individual by username",c,[(i["id"],i.get("userId"),i.get("userUuid")) for i in r.get("Individual",[])] if c==200 else errs(r))
# failed task without resources
c,r=post("/project/beneficiary/v1/_search?tenantId=demo&limit=100&offset=0",{"ProjectBeneficiary":{"id":["PTB-2026-12-11-000006"]}}); pbx=r["ProjectBeneficiaries"][0]; n=now()
task={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"projectId":V,"projectBeneficiaryId":pbx["id"],"projectBeneficiaryClientReferenceId":pbx["clientReferenceId"],"plannedStartDate":n,"plannedEndDate":n,"actualStartDate":n,"actualEndDate":n,"createdBy":U,"createdDate":n,"address":addr(),"status":"ADMINISTRATION_FAILED","rowVersion":1,"clientAuditDetails":ca(),"additionalFields":{"schema":"DeliveryTask","version":1,"fields":[{"key":"cycleIndex","value":"01"},{"key":"doseIndex","value":"01"},{"key":"deliveryStrategy","value":"DIRECT"},{"key":"dateOfDelivery","value":str(n)},{"key":"taskStatus","value":"ADMINISTRATION_FAILED"}]}}
c,r=post("/project/task/v1/_create",{"Task":task}); print("TASK ADMINISTRATION_FAILED no resources",c,errs(r) if c>=300 else r["Task"]["id"])
# attendance
c,r=api.post("/health-attendance/v1/_search?tenantId=demo&referenceId="+V+"&localityCode="+LOC,{}); print("ATT register village proj",c,errs(r) if c>=300 else len(r.get("attendanceRegister",[])))
c,r=api.post("/health-attendance/v1/_search?tenantId=demo&referenceId="+ROOT+"&localityCode=ADMIN_NI",{}); print("ATT register root proj",c,errs(r) if c>=300 else len(r.get("attendanceRegister",[])))
c,r=api.post("/health-attendance/log/v1/_search?tenantId=demo&registerId=00000000-0000-0000-0000-000000000000",{}); print("ATT log search admin",c,errs(r))
time.sleep(5)
c,r=post("/project/task/v1/_search?tenantId=demo&limit=50&offset=0",{"Task":{"projectId":[V]}}); print("tasks:",[(t["id"],t["status"]) for t in r["Tasks"]])
