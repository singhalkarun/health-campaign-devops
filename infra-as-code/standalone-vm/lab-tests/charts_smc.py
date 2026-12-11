import json,time
import api
from api import *
charts=json.load(open("chartcfg.json"))
want=("project-task","household","project-beneficiary","individual")
sel=[(k,v.get("chartType")) for k,v in charts.items() if "SMC" in k and any(w in str(q.get("indexName")) for q in v.get("queries",[]) for w in want)]
now=int(time.time()*1000); nz=[];err=[];zero=0
for k,ct in sel:
    c,r=post("/dashboard-analytics/dashboard/getChartV2",{"aggregationRequestDto":{"visualizationType":ct or "metric","visualizationCode":k,"queryType":"","filters":{},"moduleLevel":"","aggregationFactors":None,"requestDate":{"startDate":now-400*86400000,"endDate":now+200*86400000,"interval":"month","title":"home"}},"headers":{"tenantId":T}},timeout=20)
    try:
        d=r["responseData"]["data"]; vals=[(p.get("name"),p.get("value")) for x in d for p in (x.get("plots") or [])][:3]; hv=[x.get("headerValue") for x in d][:3]
        if any(v for v in hv if v) or any(v for _,v in vals if v): nz.append((k,hv,vals))
        else: zero+=1
    except Exception as e: err.append((k,c,str(r)[:160]))
    time.sleep(0.7)
json.dump({"total":len(sel),"nonzero":nz,"zero":zero,"errors":err},open("charts_smc_out.json","w"))
