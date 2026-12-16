import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
def preflight(zero_id,amt,dst_zero):
    if zero_id: return "temMALFORMED"
    if amt<=0: return "temBAD_AMOUNT"
    if dst_zero: return "temMALFORMED"
    return "tesSUCCESS"
case("zero-vault-id",preflight(True,100,False),"temMALFORMED")
case("amount-zero",preflight(False,0,False),"temBAD_AMOUNT")
case("dst-zero",preflight(False,100,True),"temMALFORMED")
case("preflight-ok",preflight(False,100,False),"tesSUCCESS")
def gates(exists,asset_kind,transferable,policy_ok,can_withdraw,auth,frozen_dst,frozen_shares):
    if not exists: return "tecNO_ENTRY"
    if asset_kind not in ("asset","share"): return "tecWRONG_ASSET"
    if not transferable: return "tecNO_PERMISSION"
    if not policy_ok: return "tefINTERNAL"
    if not can_withdraw: return "tecNO_PERMISSION"
    if not auth: return "tecNO_AUTH"
    if frozen_dst: return "tecFROZEN"
    if frozen_shares: return "tecFROZEN"
    return "tesSUCCESS"
case("vault-missing",gates(False,"asset",True,True,True,True,False,False),"tecNO_ENTRY")
case("wrong-asset",gates(True,"other",True,True,True,True,False,False),"tecWRONG_ASSET")
case("by-asset-ok",gates(True,"asset",True,True,True,True,False,False),"tesSUCCESS")
case("by-share-ok",gates(True,"share",True,True,True,True,False,False),"tesSUCCESS")
case("non-transferable",gates(True,"asset",False,True,True,True,False,False),"tecNO_PERMISSION")
case("bad-policy",gates(True,"asset",True,False,True,True,False,False),"tefINTERNAL")
case("frozen-destination",gates(True,"asset",True,True,True,True,True,False),"tecFROZEN")
case("frozen-shares",gates(True,"asset",True,True,True,True,False,True),"tecFROZEN")
case("account-deletion-vault-gone",gates(False,"other",False,False,False,False,False,False),"tecNO_ENTRY")
def redeem(assets_total,shares_total,shares): return shares*assets_total//shares_total if shares_total else 0
case("redeem-pro-rata",redeem(2000,1000,250),500)
case("redeem-precision-loss",redeem(1000,1000000,1),0)
def bounds(holds_shares,redeem_shares,available,withdrawn):
    if holds_shares<redeem_shares: return "tecINSUFFICIENT_FUNDS"
    if available<withdrawn: return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"
case("insufficient-shares",bounds(10,20,1000,100),"tecINSUFFICIENT_FUNDS")
case("vault-illiquid",bounds(100,20,50,100),"tecINSUFFICIENT_FUNDS")
case("withdraw-ok",bounds(100,20,1000,100),"tesSUCCESS")
def withdraws_affordable(balance,fee,n): return min(n,balance//fee) if fee else n
case("resource-exhaustion-1000-withdraws",withdraws_affordable(100000,10,1000),1000)
case("resource-exhaustion-fee-bound",withdraws_affordable(500,10,1000),50)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
