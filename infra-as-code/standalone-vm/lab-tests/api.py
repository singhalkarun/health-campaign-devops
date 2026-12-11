import json,subprocess,os
B="https://hcm-lab.digit.org"; T="demo"
def _pw():
    for l in open(os.path.expanduser("~/hcm-secrets-backup/hcm-superuser.txt")):
        if l.lower().startswith("password"): return l.split(":",1)[1].strip()
def login():
    r=subprocess.run(["curl","-s","-m","30","-X","POST",B+"/user/oauth/token","-H","Authorization: Basic ZWdvdi11c2VyLWNsaWVudDo=","--data-urlencode","username=hcmadmin","--data-urlencode","password="+_pw(),"-d","grant_type=password","-d","scope=read","-d","tenantId=demo","-d","userType=EMPLOYEE"],capture_output=True,text=True).stdout
    d=json.loads(r); return d["access_token"],d["UserRequest"]
TOK,UI=login()
RI={"apiId":"Rainmaker","authToken":TOK,"userInfo":UI,"msgId":"1|en_DEMO"}
def post(path,body,timeout=60):
    body=dict(body); body["RequestInfo"]=RI
    r=subprocess.run(["curl","-s","-m",str(timeout),"-w","\n%{http_code}","-X","POST",B+path,"-H","Content-Type: application/json","-d",json.dumps(body)],capture_output=True,text=True).stdout
    b,_,c=r.rpartition("\n")
    try: return int(c),json.loads(b)
    except Exception: return int(c or 0),b
