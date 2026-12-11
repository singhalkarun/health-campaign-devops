from fw import *
import api, secrets
def errs(r): return re.findall(r"errorCode=[^,)]*|errorMessage=[^,]*",json.dumps(r))[:6] or re.sub(r"authToken[^,]*,","",json.dumps(r))[:400]
c,r=post("/project/beneficiary/v1/_search?tenantId=demo&limit=100&offset=0",{"ProjectBeneficiary":{"projectId":[V]}})
pbs=sorted(r["ProjectBeneficiaries"],key=lambda x:x["auditDetails"]["createdTime"])[-3:]
for pbx,st in []:
    n=now()
    task={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"projectId":V,"projectBeneficiaryId":pbx["id"],"projectBeneficiaryClientReferenceId":pbx["clientReferenceId"],"plannedStartDate":n,"plannedEndDate":n,"actualStartDate":n,"actualEndDate":n,"createdBy":U,"createdDate":n,"address":addr(),"status":st,"rowVersion":1,"clientAuditDetails":ca(),"additionalFields":{"schema":"DeliveryTask","version":1,"fields":[{"key":"cycleIndex","value":"01"},{"key":"doseIndex","value":"01"},{"key":"deliveryStrategy","value":"DIRECT"},{"key":"dateOfDelivery","value":str(n)},{"key":"reasonOfRefusal","value":"Lab test"},{"key":"taskStatus","value":st}]}}
    if st=="ADMINISTRATION_FAILED": task["resources"]=[{"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"productVariantId":"PVAR-2026-07-06-000906","quantity":1,"isDelivered":False,"deliveryComment":"Lab test failed","clientAuditDetails":ca()}]
    c5,r=post("/project/task/v1/_create",{"Task":task}); print("TASK",st,pbx["id"],c5,errs(r) if c5>=300 else r["Task"]["id"])
# warehouse manager user
uname="labtest-wm1"; pwf=os.path.expanduser("~/hcm-secrets-backup/labtest-users-2026-12-11.txt")
pw="Lb@"+secrets.token_hex(4)+"1aZ"
n=api.post
emp={"tenantId":T,"employeeStatus":"EMPLOYED","employeeType":"TEMPORARY","dateOfAppointment":now()-86400000,"code":uname,
 "jurisdictions":[{"hierarchy":"ADMIN","boundaryType":"VILLAGE","boundary":LOC,"tenantId":T,"roles":[{"code":"WAREHOUSE_MANAGER","name":"Warehouse Manager","tenantId":T}]}],
 "assignments":[{"fromDate":now()-86400000,"isCurrentAssignment":True,"department":"DEPT_1","designation":"DESIG_1"}],
 "user":{"userName":uname,"name":"Lab test Warehouse Manager","mobileNumber":"8"+str(now())[-9:],"gender":"MALE","dob":631152000000,"tenantId":T,"password":pw,"correspondenceAddress":"Lab test","roles":[{"code":"WAREHOUSE_MANAGER","name":"Warehouse Manager","tenantId":T}]}}
c,r=api.post("/egov-hrms/employees/_create",{"Employees":[emp]})
print("HRMS create",c, errs(r) if c>=300 else (r["Employees"][0]["code"],r["Employees"][0]["user"]["uuid"]))
if c<300:
    fd=os.open(pwf,os.O_WRONLY|os.O_CREAT|os.O_APPEND,0o600); os.write(fd,(uname+":"+pw+"\n").encode()); os.close(fd)
    wu=r["Employees"][0]["user"]["uuid"]
    c,r=api.post("/project/staff/v1/_create",{"ProjectStaff":{"tenantId":T,"userId":wu,"projectId":V,"startDate":now()-86400000,"endDate":now()+30*86400000}})
    print("staff create",c,errs(r) if c>=300 else r["ProjectStaff"]["id"])
    import fw
    fw._pw=lambda u: pw
    try:
        tok,ui=fw.login(uname); print("login",ui["userName"],[x["code"] for x in ui["roles"]])
        ri={"apiId":"Rainmaker","authToken":tok,"userInfo":ui,"msgId":"1|en_DEMO"}; W=ui["uuid"]; n=now()
        cad={"createdBy":W,"lastModifiedBy":W,"createdTime":n,"lastModifiedTime":n}
        s={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"productVariantId":"PVAR-2026-07-06-000908","quantity":50,"referenceId":V,"referenceIdType":"PROJECT","transactionType":"RECEIVED","transactionReason":"RECEIVED","senderId":"F-2026-12-10-000001","senderType":"WAREHOUSE","receiverId":"F-2026-12-10-000002","receiverType":"WAREHOUSE","wayBillNumber":"LABTEST-WB-WM","dateOfEntry":n,"rowVersion":1,"clientAuditDetails":cad,"additionalFields":{"schema":"Stock","version":1,"fields":[{"key":"comments","value":"Lab test WM receipt"}]}}
        c,r=post("/stock/v1/_create",{"Stock":s},ri=ri); print("WM stock receipt",c,errs(r) if c>=300 else r["Stock"]["id"])
        rec={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"facilityId":"F-2026-12-10-000002","productVariantId":"PVAR-2026-07-06-000906","referenceId":V,"referenceIdType":"PROJECT","physicalCount":85,"calculatedCount":85,"commentsOnReconciliation":"Lab test reconciliation","dateOfReconciliation":n,"rowVersion":1,"clientAuditDetails":cad,"additionalFields":{"schema":"StockReconciliation","version":1,"fields":[{"key":"received","value":"100"},{"key":"issued","value":"20"},{"key":"returned","value":"5"},{"key":"lost","value":"0"},{"key":"damaged","value":"0"},{"key":"inHand","value":"85"}]}}
        c,r=post("/stock/reconciliation/v1/_create",{"StockReconciliation":rec},ri=ri); print("WM reconciliation",c,errs(r) if c>=300 else r["StockReconciliation"]["id"])
        time.sleep(6)
        c,r=post("/stock/reconciliation/v1/_search?tenantId=demo&limit=10&offset=0",{"StockReconciliation":{"facilityId":["F-2026-12-10-000002"]}},ri=ri); print("recon search",c,[(x["id"],x["physicalCount"],x["calculatedCount"]) for x in r.get("StockReconciliation",[])] if c==200 else errs(r))
        c,r=post("/product/v1/_search?tenantId=demo&limit=10&offset=0",{"Product":{}},ri=ri); print("WM product search",c)
    except Exception as e: print("login/flow failed",type(e).__name__,str(e)[:200])
