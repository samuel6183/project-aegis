import hmac,os
from pathlib import Path
from fastapi import FastAPI,Header,HTTPException,Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from . import store
from .demo import CASES

def make_app(path,users):
    app=FastAPI(title="Aegis | Withdrawal Risk Lab",version="0.1.0",docs_url=None,redoc_url=None)
    static=Path(__file__).parent/"static"
    app.mount("/assets",StaticFiles(directory=static),name="assets")
    @app.middleware("http")
    async def security(request,call_next):
        if request.method=="POST":
            try:
                if int(request.headers.get("content-length","0"))>20_000:raise ValueError()
            except ValueError:
                from fastapi.responses import JSONResponse
                return JSONResponse({"detail":"Invalid request size"},status_code=413)
        r=await call_next(request)
        for k,v in {"Cache-Control":"no-store","X-Content-Type-Options":"nosniff","X-Frame-Options":"DENY","Content-Security-Policy":"default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'; base-uri 'none'"}.items():r.headers[k]=v
        return r
    def identity(auth,roles):
        if not auth or not auth.startswith("Bearer "):raise HTTPException(401,"Authentication required")
        for name,u in users.items():
            if hmac.compare_digest(auth[7:].encode(),u["token"].encode()):
                if u["role"] not in roles:raise HTTPException(403,"Role not permitted")
                return name,u["role"]
        raise HTTPException(401,"Invalid token")
    all_roles={"operator","reviewer","auditor"}
    @app.get("/")
    def home():return FileResponse(static/"index.html")
    @app.get("/api/me")
    def me(authorization:str|None=Header(None)):
        n,r=identity(authorization,all_roles);return {"name":n,"role":r}
    @app.get("/api/queue")
    def queue(authorization:str|None=Header(None)):
        identity(authorization,all_roles);return store.snapshot(path)
    @app.get("/api/history")
    def history(authorization:str|None=Header(None)):
        identity(authorization,{"auditor"});return store.history(path)
    @app.post("/api/requests")
    def add(raw:dict,authorization:str|None=Header(None)):
        n,_=identity(authorization,{"operator"})
        try:return store.submit(path,raw,n)
        except (ValueError,TypeError) as e:raise HTTPException(422,str(e))
    @app.post("/api/seed")
    def seed(authorization:str|None=Header(None)):
        n,_=identity(authorization,{"operator"})
        try:
            for case in CASES:store.submit(path,case,n)
            return {"loaded":len(CASES)}
        except ValueError as e:raise HTTPException(409,str(e))
    @app.post("/api/requests/{id}/decision")
    def decision(id:str,body:dict,authorization:str|None=Header(None)):
        n,r=identity(authorization,{"operator","reviewer"})
        try:return store.act(path,id,n,r,body.get("action"),body.get("note"),body.get("revision"))
        except LookupError as e:raise HTTPException(404,str(e))
        except PermissionError as e:raise HTTPException(403,str(e))
        except ValueError as e:raise HTTPException(409,str(e))
    return app
