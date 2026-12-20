"""Deterministic pre-signing policy. Input context must come from trusted systems."""
from dataclasses import dataclass
import re
ASSETS = {"BTC":100_000_000,"ETH":10**18,"USDC":10**6}
CHAINS = {"BTC":"bitcoin","ETH":"ethereum","USDC":"ethereum"}
@dataclass(frozen=True)
class Withdrawal:
    request_id: str
    account_id: str
    asset: str
    amount_units: int
    destination: str
    value_usd_cents: int
    new_destination: bool
    recent_security_change: bool
    new_device: bool
    velocity_1h: int
    risk_intel: str
    approval_verified: bool

    @classmethod
    def parse(cls, raw):
        if set(raw)!=set(cls.__dataclass_fields__):raise ValueError("Unexpected or missing withdrawal fields")
        raw=dict(raw)
        value=raw["amount_units"]
        if isinstance(value,str) and re.fullmatch(r"[0-9]{1,31}",value):raw["amount_units"]=int(value)
        w=cls(**raw)
        for k in ("request_id","account_id","destination"):
            v=getattr(w,k)
            if not isinstance(v,str) or not re.fullmatch(r"[A-Za-z0-9:_-]{1,100}",v):raise ValueError("Invalid identifier")
        if w.asset not in ASSETS:raise ValueError("Unsupported asset")
        for k in ("amount_units","value_usd_cents","velocity_1h"):
            v=getattr(w,k)
            if type(v) is not int or v<0 or v>10**30:raise ValueError("Invalid numeric input")
        if not w.amount_units or not w.value_usd_cents:raise ValueError("Amount must be positive")
        for k in ("new_destination","recent_security_change","new_device","approval_verified"):
            if type(getattr(w,k)) is not bool:raise ValueError("Invalid boolean context")
        if w.risk_intel not in ("clear","unknown","flagged"):raise ValueError("Invalid screening result")
        return w

def assess(w):
    reasons=[]; score=0
    if w.risk_intel=="flagged": reasons.append("Destination flagged by simulated risk intelligence");score+=100
    if w.risk_intel=="unknown": reasons.append("Destination intelligence unavailable");score+=40
    if not w.approval_verified: reasons.append("Required approval evidence missing");score+=100
    if w.new_destination: reasons.append("New withdrawal destination");score+=25
    if w.recent_security_change: reasons.append("Recent account security change");score+=35
    if w.new_device: reasons.append("New device");score+=20
    if w.velocity_1h>=4: reasons.append("Elevated withdrawal velocity");score+=25
    if w.value_usd_cents>=1_000_000: reasons.append("Large withdrawal value");score+=25
    if w.new_destination and w.recent_security_change: reasons.append("Combined account-change and new-destination risk");score+=20
    if w.risk_intel=="flagged" or not w.approval_verified: decision="blocked"
    elif score>=40: decision="held"
    else: decision="eligible"
    return {"policy_version":"1.0","score":min(100,score),"decision":decision,"reasons":reasons or ["No configured risk signals"]}
