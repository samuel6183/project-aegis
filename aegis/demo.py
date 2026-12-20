"""Synthetic cases; destination labels are fictional, not real wallet addresses."""
def sample(id="AG-001",**kwargs):
    row=dict(request_id=id,account_id="AC-100",asset="USDC",amount_units=250_000_000,
        destination="fictional:wallet-01",value_usd_cents=25000,new_destination=False,
        recent_security_change=False,new_device=False,velocity_1h=1,risk_intel="clear",approval_verified=True)
    row.update(kwargs);return row
CASES=[
    sample("AG-001"),
    sample("AG-002",account_id="AC-205",new_destination=True,recent_security_change=True,new_device=True),
    sample("AG-003",account_id="AC-301",risk_intel="flagged"),
    sample("AG-004",account_id="AC-402",approval_verified=False),
    sample("AG-005",account_id="AC-503",new_device=True,new_destination=True),
    sample("AG-006",account_id="AC-608",risk_intel="unknown"),
    sample("AG-007",account_id="AC-701",velocity_1h=5,new_destination=True),
    sample("AG-008",account_id="AC-808",amount_units=12_000_000_000,value_usd_cents=1_200_000,new_destination=True),
    sample("AG-009",account_id="AC-909",asset="BTC",amount_units=50_000,value_usd_cents=5000),
    sample("AG-010",account_id="AC-910",new_device=True),
]
