import json,time,subprocess,sys
from api import *
now=int(time.time()*1000)
body={"aggregationRequestDto":{"visualizationType":"metric","visualizationCode":sys.argv[2],"queryType":"","filters":{},"moduleLevel":"","aggregationFactors":None,"requestDate":{"startDate":now-2*86400000,"endDate":now+1*86400000,"interval":"month","title":"home"}},"headers":{"tenantId":T},"RequestInfo":RI}
t=time.time()
r=subprocess.run(["curl","-s","-m","25","-w","\n%{http_code}","-X","POST",sys.argv[1]+"/dashboard-analytics/dashboard/getChartV2","-H","Content-Type: application/json","-d",json.dumps(body)],capture_output=True,text=True).stdout
print(sys.argv[2], round(time.time()-t,1),"s", r[-400:])
