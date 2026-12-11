from fw import *
F1="F-2026-12-10-000001";F2="F-2026-12-10-000002"
def errs(r): return re.findall(r"errorCode=[^,)]*|errorMessage=[^,]*",json.dumps(r))[:6] or json.dumps(r)[:300]
out={}
def stock(label,tt,tr,sid,st,rid,rt,q):
    n=now()
    s={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"productVariantId":"PVAR-2026-07-06-000906","quantity":q,"referenceId":V,"referenceIdType":"PROJECT","transactionType":tt,"transactionReason":tr,"senderId":sid,"senderType":st,"receiverId":rid,"receiverType":rt,"wayBillNumber":"LABTEST-WB-%d"%(n%100000),"dateOfEntry":n,"rowVersion":1,"clientAuditDetails":ca(),
       "additionalFields":{"schema":"Stock","version":1,"fields":[{"key":"lat","value":"-24.68"},{"key":"lng","value":"33.53"},{"key":"materialNoteNumber","value":"LABTEST-MRN"},{"key":"comments","value":"Lab test "+label}]}}
    c,r=post("/stock/v1/_create",{"Stock":s})
    print("STOCK",label,c,errs(r) if c>=300 else r["Stock"]["id"]); out["stock "+label]=(c,s["clientReferenceId"])
stock("receipt F1->F2","RECEIVED","RECEIVED",F1,"WAREHOUSE",F2,"WAREHOUSE",100)
stock("issue F2->staff","DISPATCHED",None,F2,"WAREHOUSE",U,"STAFF",20)
stock("return staff->F2","RECEIVED","RETURNED",U,"STAFF",F2,"WAREHOUSE",5)
# side effect on existing task
TK="PT-2026-12-11-000002";TKC="80fdd445-6c7d-4dde-acd9-54789ff65174";PB="PTB-2026-12-11-000002";PBC="376da16d-dcc5-4693-82f7-514fcb9403e4"
se={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"taskId":TK,"taskClientReferenceId":TKC,"projectBeneficiaryId":PB,"projectBeneficiaryClientReferenceId":PBC,"symptoms":["FEVER","VOMITING"],"rowVersion":1,"clientAuditDetails":ca(),"additionalFields":{"schema":"SideEffect","version":1,"fields":[{"key":"comments","value":"Lab test side effect"}]}}
c,r=post("/referralmanagement/side-effect/v1/_create",{"SideEffect":se}); print("SIDEEFFECT",c,errs(r) if c>=300 else r["SideEffect"]["id"]); out["sideeffect"]=(c,se["clientReferenceId"])
rf={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"projectId":V,"projectBeneficiaryId":PB,"projectBeneficiaryClientReferenceId":PBC,"referrerId":U,"recipientType":"FACILITY","recipientId":F2,"reasons":["FEVER"],"rowVersion":1,"clientAuditDetails":ca(),"additionalFields":{"schema":"Referral","version":1,"fields":[{"key":"referralComments","value":"Lab test referral"},{"key":"cycleIndex","value":"01"}]}}
c,r=post("/referralmanagement/v1/_create",{"Referral":rf}); print("REFERRAL",c,errs(r) if c>=300 else r["Referral"]["id"]); out["referral"]=(c,rf["clientReferenceId"])
c,r=post("/project/facility/v1/_search?tenantId=demo&limit=50&offset=0",{"ProjectFacility":{"projectId":[V]}}); PF=r["ProjectFacilities"][0]["id"]; print("projectFacilityId",PF)
hf={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"projectId":V,"projectFacilityId":PF,"symptom":"FEVER","symptomSurveyId":"LABTEST-SURVEY-1","beneficiaryId":"LABTEST-BEN-1","referralCode":"LABTEST-REF-1","nationalLevelId":"LABTEST-NAT-1","rowVersion":1,"clientAuditDetails":ca(),"additionalFields":{"schema":"HFReferral","version":1,"fields":[{"key":"nameOfReferral","value":"Lab Child Referral"},{"key":"age","value":"24"},{"key":"gender","value":"FEMALE"},{"key":"cycle","value":"1"},{"key":"referredBy","value":"Lab test"},{"key":"dateOfEvaluation","value":str(now())}]}}
for p in ("/referralmanagement/hfreferral/v1/_create","/referralmanagement/hf-referral/v1/_create"):
    hf["clientReferenceId"]=str(uuid.uuid4())
    c,r=post(p,{"HFReferral":hf}); print("HFREFERRAL",p,c,(errs(r) if isinstance(r,dict) else r[:80]) if c>=300 else r["HFReferral"]["id"]); out["hf "+p]=(c,hf["clientReferenceId"])
# refused + closed household
for i,(st,nm) in enumerate((("BENEFICIARY_REFUSED","Lab Refused"),("CLOSED_HOUSEHOLD","Lab Closed"),("ADMINISTRATION_FAILED","Lab Failed"))):
    hh=str(uuid.uuid4()); ind=str(uuid.uuid4()); pb=str(uuid.uuid4()); tk=str(uuid.uuid4()); n=now()
    c,r=post("/household/v1/_create",{"Household":{"tenantId":T,"clientReferenceId":hh,"memberCount":1,"householdType":"FAMILY","address":addr(),"rowVersion":1,"clientAuditDetails":ca()}}); hid=r["Household"]["id"] if c<300 else None
    c2,r=post("/individual/v1/_create",{"Individual":{"tenantId":T,"clientReferenceId":ind,"name":{"givenName":nm,"familyName":"Test"},"dateOfBirth":"10/12/2024","gender":"FEMALE","address":[addr()],"rowVersion":1,"clientAuditDetails":ca()}}); iid=r["Individual"]["id"] if c2<300 else None
    time.sleep(8)
    c3,r=post("/household/member/v1/_create",{"HouseholdMember":{"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"householdId":hid,"householdClientReferenceId":hh,"individualId":iid,"individualClientReferenceId":ind,"isHeadOfHousehold":True,"rowVersion":1,"clientAuditDetails":ca()}})
    c4,r=post("/project/beneficiary/v1/_create",{"ProjectBeneficiary":{"tenantId":T,"clientReferenceId":pb,"projectId":V,"beneficiaryId":iid,"beneficiaryClientReferenceId":ind,"dateOfRegistration":n,"rowVersion":1,"clientAuditDetails":ca()}}); pbid=r["ProjectBeneficiary"]["id"] if c4<300 else None
    time.sleep(8)
    res=[{"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"productVariantId":"PVAR-2026-07-06-000906","quantity":1,"isDelivered":False,"deliveryComment":"Lab test "+st,"clientAuditDetails":ca()}]
    task={"tenantId":T,"clientReferenceId":tk,"projectId":V,"projectBeneficiaryId":pbid,"projectBeneficiaryClientReferenceId":pb,"resources":res,"plannedStartDate":n,"plannedEndDate":n,"actualStartDate":n,"actualEndDate":n,"createdBy":U,"createdDate":n,"address":addr(),"status":st,"rowVersion":1,"clientAuditDetails":ca(),"additionalFields":{"schema":"DeliveryTask","version":1,"fields":[{"key":"cycleIndex","value":"01"},{"key":"doseIndex","value":"01"},{"key":"deliveryStrategy","value":"DIRECT"},{"key":"dateOfDelivery","value":str(n)},{"key":"reasonOfRefusal","value":"Lab test"},{"key":"taskStatus","value":st}]}}
    c5,r=post("/project/task/v1/_create",{"Task":task})
    print("TASK",st,"hh",c,"ind",c2,"mem",c3,"pb",c4,"task",c5,errs(r) if c5>=300 else r["Task"]["id"]); out["task "+st]=(c5,tk,r["Task"]["id"] if c5<300 else None)
ua={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"projectId":V,"latitude":-24.68,"longitude":33.53,"locationAccuracy":5.0,"boundaryCode":LOC,"action":"CLOSED_HOUSEHOLD","beneficiaryTag":"LABTEST-TAG","rowVersion":1,"clientAuditDetails":ca(),"additionalFields":{"schema":"UserAction","version":1,"fields":[{"key":"reason","value":"Lab test closed household"}]}}
c,r=post("/project/user-action/v1/_create",{"UserActions":[ua]}); print("USERACTION",c,errs(r) if c>=300 else json.dumps(r)[:200])
json.dump(out,open("f234_out.json","w"))
time.sleep(8)
for p,b,k in (("/stock/v1/_search",{"Stock":{"receiverId":[U,F2]}},"Stock"),("/referralmanagement/side-effect/v1/_search",{"SideEffect":{"taskId":[TK]}},"SideEffects"),("/referralmanagement/v1/_search",{"Referral":{"projectBeneficiaryId":[PB]}},"Referrals"),("/referralmanagement/hf-referral/v1/_search",{"HFReferral":{"projectId":[V]}},"HFReferrals"),("/project/user-action/v1/_search",{"UserAction":{"projectId":V,"createdBy":U}},"UserActions")):
    c,r=post(p+"?tenantId=demo&limit=50&offset=0",b)
    print("SEARCH",p,c,[x.get("id") for x in r.get(k,[])] if c==200 and isinstance(r,dict) and k in r else json.dumps(r)[:300])
