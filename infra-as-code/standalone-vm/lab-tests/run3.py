import subprocess,time,json,sys
pf=subprocess.Popen(["kubectl","-n","egov","port-forward","deploy/project-factory","18080:8080"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(3)
try:
    from direct import *
    d=json.load(open("camp3_draft.json")); cid=d["id"]
    up={}
    for t in ("facility","user","boundary"):
        o=subprocess.run(["curl","-s","-m","60","-X","POST",B+"/filestore/v1/files","-H","auth-token: "+TOK,"-F",f"file=@{t}_r3.xlsx;type=application/vnd.openxmlformats-officedocument.spreadsheetml.sheet","-F","tenantId=demo","-F","module=HCM-ADMIN-CONSOLE-CLIENT"],capture_output=True,text=True).stdout
        up[t]=json.loads(o)["files"][0]["fileStoreId"]
    json.dump(up,open("uploads3.json","w")); print("uploads",up)
    vids={}
    for t in ("facility","user","boundary"):
        r=direct("/project-factory/v2/data/_process",{"ResourceDetails":{"type":t+"Validation","hierarchyType":"ADMIN","tenantId":T,"fileStoreId":up[t],"campaignId":cid,"additionalDetails":{}}})
        rd=r.get("ResourceDetails") or {}; vids[t]=rd.get("id"); print("validate",t,rd.get("status"),json.dumps(r)[:200] if not rd else "")
    json.dump(vids,open("validation3.json","w"))
finally:
    pf.terminate()
