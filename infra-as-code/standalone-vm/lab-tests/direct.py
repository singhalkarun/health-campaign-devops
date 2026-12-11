from api import *
def direct(path,body):
    o=subprocess.run(["curl","-s","-m","60","-X","POST","http://localhost:18080"+path,"-H","Content-Type: application/json","-d",json.dumps(dict(body,RequestInfo=RI))],capture_output=True,text=True).stdout
    try: return json.loads(o)
    except Exception: return o
