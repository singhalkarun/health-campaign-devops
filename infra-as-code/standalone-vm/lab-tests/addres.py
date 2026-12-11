import subprocess,time,json,sys
pf=subprocess.Popen(["kubectl","-n","egov","port-forward","deploy/project-factory","18080:8080"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(3)
try:
    from direct import *
    cid=json.load(open("camp_draft.json"))["id"]; up=json.load(open("uploads.json"))
    r=direct("/project-factory/v1/project-type/add-resources",{"CampaignDetails":{"id":cid,"tenantId":T,"resources":[{"type":"user","filestoreId":up["user"],"filename":"user_filled2.xlsx"}]}})
    print(json.dumps(r)[:160])
finally:
    pf.terminate()
