import re,json,subprocess,os,uuid,time,sys
B="https://hcm-lab.digit.org"; T="demo"
V="40517e2f-6223-4533-b327-199fd4edd111"; LOC="ADMIN_NI_01_01_01_01_01_MAPA"
def pw(u):
    for l in open(os.path.expanduser("~/hcm-secrets-backup/voice-test-users.txt")):
        if l.startswith(u+":"): return l.split(":",1)[1].strip()
r=subprocess.run(["curl","-s","-m","30","-X","POST",B+"/user/oauth/token","-H","Authorization: Basic ZWdvdi11c2VyLWNsaWVudDo=","--data-urlencode","username=voicetest1","--data-urlencode","password="+pw("voicetest1"),"-d","grant_type=password","-d","scope=read","-d","tenantId=demo","-d","userType=EMPLOYEE"],capture_output=True,text=True).stdout
d=json.loads(r); TOK=d["access_token"]; UI=d["UserRequest"]; U=UI["uuid"]
print("login ok", UI["userName"], [x["code"] for x in UI["roles"]])
RI={"apiId":"Rainmaker","authToken":TOK,"userInfo":UI,"msgId":"1|en_DEMO"}
def post(path,body):
    body=dict(body); body["RequestInfo"]=RI
    r=subprocess.run(["curl","-s","-m","60","-w","\n%{http_code}","-X","POST",B+path,"-H","Content-Type: application/json","-d",json.dumps(body)],capture_output=True,text=True).stdout
    b,_,c=r.rpartition("\n")
    try: return int(c),json.loads(b)
    except Exception: return int(c or 0),b
now=int(time.time()*1000)
ca={"createdBy":U,"lastModifiedBy":U,"createdTime":now,"lastModifiedTime":now}
out=[]
def addr(): return {"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"doorNo":"LAB-01","latitude":-24.68,"longitude":33.53,"locationAccuracy":5,"type":"PERMANENT","addressLine1":"Lab test","city":"MAPA","locality":{"code":LOC}}
N=int(sys.argv[1]) if len(sys.argv)>1 else 1
for i in range(N):
    hh=str(uuid.uuid4()); ind=str(uuid.uuid4()); mem=str(uuid.uuid4()); pb=str(uuid.uuid4()); tk=str(uuid.uuid4())
    c,r=post("/household/v1/_create",{"Household":{"tenantId":T,"clientReferenceId":hh,"memberCount":1,"householdType":"FAMILY","address":addr(),"rowVersion":1,"clientAuditDetails":ca}})
    print("household",c,json.dumps(r)[:300] if c>=300 else r["Household"]["id"]); 
    if c>=300: break
    hid=r["Household"]["id"]
    c,r=post("/individual/v1/_create",{"Individual":{"tenantId":T,"clientReferenceId":ind,"name":{"givenName":"Lab Child %d"%(i+1),"familyName":"Test"},"dateOfBirth":"10/12/2024","gender":"MALE" if i%2 else "FEMALE","address":[addr()],"rowVersion":1,"clientAuditDetails":ca}})
    print("individual",c,json.dumps(r)[:300] if c>=300 else r["Individual"]["id"])
    if c>=300: break
    iid=r["Individual"]["id"]
    time.sleep(8)
    c,r=post("/household/member/v1/_create",{"HouseholdMember":{"tenantId":T,"clientReferenceId":mem,"householdId":hid,"householdClientReferenceId":hh,"individualId":iid,"individualClientReferenceId":ind,"isHeadOfHousehold":True,"rowVersion":1,"clientAuditDetails":ca}})
    print("member",c,re.findall(r"errorCode=[^)]*\)|errorMessage=[^,]*",json.dumps(r))[:6] if c>=300 else r["HouseholdMember"]["id"])
    if c>=300: break
    c,r=post("/project/beneficiary/v1/_create",{"ProjectBeneficiary":{"tenantId":T,"clientReferenceId":pb,"projectId":V,"beneficiaryId":iid,"beneficiaryClientReferenceId":ind,"dateOfRegistration":now,"rowVersion":1,"clientAuditDetails":ca}})
    print("beneficiary",c,json.dumps(r)[:300] if c>=300 else r["ProjectBeneficiary"]["id"])
    if c>=300: break
    pbid=r["ProjectBeneficiary"]["id"]; time.sleep(8)
    res=[{"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"productVariantId":pv,"quantity":1,"isDelivered":True,"deliveryComment":"lab test","clientAuditDetails":ca} for pv in ("PVAR-2026-07-06-000906","PVAR-2026-07-06-000908")]
    c,r=post("/project/task/v1/_create",{"Task":{"tenantId":T,"clientReferenceId":tk,"projectId":V,"projectBeneficiaryId":pbid,"projectBeneficiaryClientReferenceId":pb,"resources":res,"plannedStartDate":now,"plannedEndDate":now,"actualStartDate":now,"actualEndDate":now,"createdBy":U,"createdDate":now,"address":addr(),"status":"ADMINISTRATION_SUCCESS","rowVersion":1,"clientAuditDetails":ca,"additionalFields":{"schema":"DeliveryTask","version":1,"fields":[{"key":"cycleIndex","value":"01"},{"key":"doseIndex","value":"01"},{"key":"deliveryStrategy","value":"DIRECT"},{"key":"dateOfDelivery","value":str(now)}]}}})
    print("task",c,json.dumps(r)[:400] if c>=300 else r["Task"]["id"])
    if c>=300: break
    out.append({"household":hid,"individual":iid,"beneficiary":pbid,"task":r["Task"]["id"],"cref":{"hh":hh,"ind":ind,"pb":pb,"tk":tk}})
json.dump(out,open("deliv_out_%d.json"%now,"w"))
