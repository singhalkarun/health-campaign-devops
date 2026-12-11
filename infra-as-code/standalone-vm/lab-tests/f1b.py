from fw import *
import api
F1="F-2026-12-10-000001";F2="F-2026-12-10-000002"
def errs(r): return re.findall(r"errorCode=[^,)]*|errorMessage=[^,]*",json.dumps(r))[:6] or json.dumps(r)[:300]
c,r=api.post("/project/facility/v1/_search?tenantId=demo&limit=50&offset=0",{"ProjectFacility":{"facilityId":[F1,F2]}})
print("projfac",[(f["facilityId"],f["projectId"]) for f in r.get("ProjectFacilities",[])])
def stock(label,tt,tr,sid,st,rid,rt,q):
    n=now()
    s={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"productVariantId":"PVAR-2026-07-06-000906","quantity":q,"referenceId":V,"referenceIdType":"PROJECT","transactionType":tt,"transactionReason":tr,"senderId":sid,"senderType":st,"receiverId":rid,"receiverType":rt,"wayBillNumber":"LABTEST-WB-%d"%(n%100000),"dateOfEntry":n,"rowVersion":1,"clientAuditDetails":ca(),
       "additionalFields":{"schema":"Stock","version":1,"fields":[{"key":"lat","value":"-24.68"},{"key":"lng","value":"33.53"},{"key":"materialNoteNumber","value":"LABTEST-MRN"},{"key":"comments","value":"Lab test "+label}]}}
    c,r=post("/stock/v1/_create",{"Stock":s})
    print(label,c,errs(r) if c>=300 else r["Stock"]["id"])
stock("receipt F1->F2","RECEIVED","RECEIVED",F1,"WAREHOUSE",F2,"WAREHOUSE",100)
stock("issue F2->staff","DISPATCHED",None,F2,"WAREHOUSE",U,"STAFF",20)
stock("return staff->F2","RECEIVED","RETURNED",U,"STAFF",F2,"WAREHOUSE",5)
time.sleep(5)
for crit in ({"receiverId":[U]},{"facilityId":F2},{"productVariantId":["PVAR-2026-07-06-000906"]}):
    c,r=post("/stock/v1/_search?tenantId=demo&limit=50&offset=0",{"Stock":crit})
    print("search",crit,c,[(s["id"],s["transactionType"],s.get("transactionReason"),s["quantity"],s["senderId"][:20],s["receiverId"][:20]) for s in r.get("Stock",[])] if c==200 else errs(r))
