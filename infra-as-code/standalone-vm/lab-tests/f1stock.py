from fw import *
F="F-2026-12-10-000001"
c,r=post("/facility/v1/_search?tenantId=demo&limit=50&offset=0",{"Facility":{}})
facs=[(f["id"],f.get("name"),f.get("usage"),f.get("isPermanent")) for f in r.get("Facilities",[])] if c==200 else r
print("facilities",c,facs)
c,r=post("/project/facility/v1/_search?tenantId=demo&limit=50&offset=0",{"ProjectFacility":{"projectId":[V]}})
print("projfac",c,[(f["facilityId"],f["projectId"]) for f in r.get("ProjectFacilities",[])] if c==200 else r)
other=[f[0] for f in facs if f[0]!=F]
SUP=other[0] if other else F
out={}
def stock(label,tt,tr,sid,st,rid,rt,q,pv="PVAR-2026-07-06-000906"):
    n=now()
    s={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"productVariantId":pv,"quantity":q,"referenceId":V,"referenceIdType":"PROJECT","transactionType":tt,"transactionReason":tr,"senderId":sid,"senderType":st,"receiverId":rid,"receiverType":rt,"wayBillNumber":"LABTEST-WB-%d"%(n%100000),"dateOfEntry":n,"rowVersion":1,"clientAuditDetails":ca(),
       "additionalFields":{"schema":"Stock","version":1,"fields":[{"key":"lat","value":"-24.68"},{"key":"lng","value":"33.53"},{"key":"materialNoteNumber","value":"LABTEST-MRN-%d"%(n%100000)},{"key":"comments","value":"Lab test "+label},{"key":"cycleIndex","value":"01"}]}}
    c,r=post("/stock/v1/_create",{"Stock":s})
    print(label,short(c,r,500) if c>=300 else (c,r["Stock"]["id"]))
    out[label]={"code":c,"id":r["Stock"]["id"] if c<300 else None,"cref":s["clientReferenceId"]}
stock("receipt_at_facility","RECEIVED","RECEIVED",SUP,"WAREHOUSE",F,"WAREHOUSE",100)
stock("issue_to_distributor","DISPATCHED",None,F,"WAREHOUSE",U,"STAFF",20)
stock("distributor_receipt","RECEIVED","RECEIVED",F,"WAREHOUSE",U,"STAFF",20)
stock("return_to_facility","RECEIVED","RETURNED",U,"STAFF",F,"WAREHOUSE",5)
n=now()
rec={"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"facilityId":F,"productVariantId":"PVAR-2026-07-06-000906","referenceId":V,"referenceIdType":"PROJECT","physicalCount":85,"calculatedCount":85,"commentsOnReconciliation":"Lab test reconciliation","dateOfReconciliation":n,"rowVersion":1,"clientAuditDetails":ca(),"additionalFields":{"schema":"StockReconciliation","version":1,"fields":[{"key":"received","value":"100"},{"key":"issued","value":"20"},{"key":"returned","value":"5"},{"key":"lost","value":"0"},{"key":"damaged","value":"0"},{"key":"inHand","value":"85"}]}}
c,r=post("/stock/reconciliation/v1/_create",{"StockReconciliation":rec})
print("reconciliation",short(c,r,500) if c>=300 else (c,r["StockReconciliation"]["id"]))
out["recon"]={"code":c,"cref":rec["clientReferenceId"]}
json.dump(out,open("f1_out.json","w"))
time.sleep(6)
c,r=post("/stock/v1/_search?tenantId=demo&limit=50&offset=0",{"Stock":{"referenceId":V}})
print("stock search",c,[(s["id"],s["transactionType"],s.get("transactionReason"),s["quantity"]) for s in r.get("Stock",[])] if c==200 else short(c,r))
c,r=post("/stock/reconciliation/v1/_search?tenantId=demo&limit=50&offset=0",{"StockReconciliation":{"facilityId":[F]}})
print("recon search",short(c,r,400))
