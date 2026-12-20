import argparse,secrets,uvicorn
from .api import make_app
from .demo import CASES
from .store import submit
def main():
    p=argparse.ArgumentParser(description="Loopback-only simulated crypto withdrawal risk lab")
    p.add_argument("--db",default="data/aegis_demo.sqlite3");p.add_argument("--port",type=int,default=8082)
    a=p.parse_args()
    users={n:{"role":r,"token":secrets.token_urlsafe(32)} for n,r in (("operator","operator"),("reviewer-a","reviewer"),("reviewer-b","reviewer"),("auditor","auditor"))}
    for case in CASES:submit(a.db,case,"demo-seed")
    print("Fictional transactions only. http://127.0.0.1:"+str(a.port),flush=True)
    for n,u in users.items():print(n+": "+u["token"],flush=True)
    uvicorn.run(make_app(a.db,users),host="127.0.0.1",port=a.port)
if __name__=="__main__":main()
