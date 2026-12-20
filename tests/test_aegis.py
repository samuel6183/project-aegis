import tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from aegis.api import make_app
from aegis.demo import sample
from aegis.risk import Withdrawal,assess
from aegis import store
class RiskTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/"db.sqlite3"
        self.users={n:{"role":r,"token":n*32} for n,r in [("op","operator"),("a","reviewer"),("b","reviewer"),("audit","auditor")]}
        self.client=TestClient(make_app(self.path,self.users))
    def tearDown(self):self.tmp.cleanup()
    def headers(self,who):return {"Authorization":"Bearer "+self.users[who]["token"]}
    def add(self,**kw):return self.client.post("/api/requests",json=sample(**kw),headers=self.headers("op"))
    def action(self,id,who,action,rev):return self.client.post(f"/api/requests/{id}/decision",json={"action":action,"note":"Verified simulated evidence","revision":rev},headers=self.headers(who))
    def test_policy(self):
        self.assertEqual(assess(Withdrawal.parse(sample()))["decision"],"eligible")
        for kw in [{"risk_intel":"flagged"},{"approval_verified":False}]:
            self.assertEqual(assess(Withdrawal.parse(sample(**kw)))["decision"],"blocked")
        for kw in [{"new_destination":True,"recent_security_change":True},{"risk_intel":"unknown"}]:
            self.assertEqual(assess(Withdrawal.parse(sample(**kw)))["decision"],"held")
    def test_schema_and_precision(self):
        self.assertEqual(Withdrawal.parse(sample(amount_units="1000000000000000000")).amount_units,10**18)
        for kw in [{"amount_units":-1},{"amount_units":1.2},{"asset":"BAD"},{"new_device":"false"},{"value_usd_cents":0}]:
            self.assertEqual(self.add(**kw).status_code,422)
    def test_replay_conflict(self):
        self.assertEqual(self.add().status_code,200)
        self.assertEqual(self.add().status_code,200)
        self.assertEqual(self.add(value_usd_cents=25001).status_code,422)
        self.assertEqual(len(store.snapshot(self.path)["requests"]),1)
        self.assertEqual(len(store.history(self.path)),1)
    def test_two_person_review(self):
        r=self.add(new_destination=True,new_device=True).json();id=r["id"]
        self.assertEqual(self.action(id,"op","simulate_release",0).status_code,403)
        self.assertEqual(self.action(id,"a","approve",0).json()["state"],"held")
        self.assertEqual(self.action(id,"a","approve",1).status_code,409)
        self.assertEqual(self.action(id,"b","approve",0).status_code,409)
        self.assertEqual(self.action(id,"b","approve",1).json()["state"],"eligible")
        self.assertEqual(self.action(id,"op","simulate_release",2).json()["state"],"simulated_released")
        self.assertEqual(self.action(id,"op","simulate_release",3).status_code,403)
    def test_block_and_unknown_fail_closed(self):
        for i,kw in enumerate([{"risk_intel":"flagged"},{"approval_verified":False},{"risk_intel":"unknown"}]):
            id="B"+str(i);self.add(id=id,**kw)
            self.assertIn(self.action(id,"a","approve",0).status_code,[403,409])
            self.assertEqual(self.action(id,"op","simulate_release",0).status_code,403)
            self.assertEqual(self.action(id,"b","deny",0).json()["state"],"denied")
    def test_roles_and_audit(self):
        self.assertEqual(self.client.get("/api/queue").status_code,401)
        self.assertEqual(self.client.post("/api/requests",json=sample(),headers=self.headers("a")).status_code,403)
        self.assertEqual(self.client.get("/api/history",headers=self.headers("op")).status_code,403)
        r=self.add().json();self.assertEqual(self.action(r["id"],"a","simulate_release",0).status_code,403)
        self.assertEqual(self.action(r["id"],"op","simulate_release",0).status_code,200)
        self.assertEqual(len(self.client.get("/api/history",headers=self.headers("audit")).json()),2)
    def test_seed(self):
        for _ in range(2):self.assertEqual(self.client.post("/api/seed",json={},headers=self.headers("op")).status_code,200)
        self.assertEqual(len(store.snapshot(self.path)["requests"]),10)
    def test_static(self):
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertIn("frame-ancestors 'none'",self.client.get("/").headers["content-security-policy"])
if __name__=="__main__":unittest.main()
