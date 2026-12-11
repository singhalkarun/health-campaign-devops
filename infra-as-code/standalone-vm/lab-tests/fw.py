import re,json,subprocess,os,uuid,time,sys
B="https://hcm-lab.digit.org"; T="demo"
V="40517e2f-6223-4533-b327-199fd4edd111"; LOC="ADMIN_NI_01_01_01_01_01_MAPA"; ROOT="3016e98e-4d78-4d21-a95d-d4455ed1f76a"
def _pw(u):
    for l in open(os.path.expanduser("~/hcm-secrets-backup/voice-test-users.txt")):
        if l.startswith(u+":"): return l.split(":",1)[1].strip()
def login(u="voicetest1"):
    r=subprocess.run(["curl","-s","-m","30","-X","POST",B+"/user/oauth/token","-H","Authorization: Basic ZWdvdi11c2VyLWNsaWVudDo=","--data-urlencode","username="+u,"--data-urlencode","password="+_pw(u),"-d","grant_type=password","-d","scope=read","-d","tenantId=demo","-d","userType=EMPLOYEE"],capture_output=True,text=True).stdout
    d=json.loads(r); return d["access_token"],d["UserRequest"]
TOK,UI=login(os.environ.get("FWUSER","voicetest1")); U=UI["uuid"]
RI={"apiId":"Rainmaker","authToken":TOK,"userInfo":UI,"msgId":"1|en_DEMO"}
def post(path,body,timeout=60,ri=None):
    body=dict(body); body["RequestInfo"]=ri or RI
    r=subprocess.run(["curl","-s","-m",str(timeout),"-w","\n%{http_code}","-X","POST",B+path,"-H","Content-Type: application/json","-d",json.dumps(body)],capture_output=True,text=True).stdout
    b,_,c=r.rpartition("\n")
    try: return int(c),json.loads(b)
    except Exception: return int(c or 0),b
def now(): return int(time.time()*1000)
def ca():
    n=now(); return {"createdBy":U,"lastModifiedBy":U,"createdTime":n,"lastModifiedTime":n}
def short(c,r,n=300): return "%s %s"%(c,json.dumps(r)[:n])
def addr(): return {"tenantId":T,"clientReferenceId":str(uuid.uuid4()),"doorNo":"LAB-01","latitude":-24.68,"longitude":33.53,"locationAccuracy":5,"type":"PERMANENT","addressLine1":"Lab test","city":"MAPA","locality":{"code":LOC}}
