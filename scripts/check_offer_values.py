import json, glob, collections

rates = collections.Counter(); returns = collections.Counter(); handling = collections.Counter()
transit = collections.Counter(); sellers = collections.Counter(); inv_match = collections.Counter()
countries = collections.Counter()
for f in glob.glob("raw/pages/*.json"):
    pg = json.load(open(f, encoding="utf-8"))
    off = (pg.get("product_jsonld") or {}).get("offers") or {}
    if isinstance(off, list):
        off = off[0] if off else {}
    sd = off.get("shippingDetails") or {}
    rates[str((sd.get("shippingRate") or {}).get("value"))] += 1
    countries[str((sd.get("shippingDestination") or {}).get("addressCountry"))] += 1
    rp = off.get("hasMerchantReturnPolicy") or {}
    returns[str(rp.get("merchantReturnDays"))] += 1
    dt = sd.get("deliveryTime") or {}
    handling[str((dt.get("handlingTime") or {}))] += 1
    transit[str((dt.get("transitTime") or {}))] += 1
    sellers[str((off.get("seller") or {}).get("name"))] += 1
    inv = off.get("inventoryLevel")
    invval = inv.get("value") if isinstance(inv, dict) else None
    stock = (pg.get("ls_variants") or [{}])[0].get("stock")
    try:
        inv_match[str(int(invval) == int(stock))] += 1
    except Exception:
        inv_match["n/a"] += 1
print("shipping rate:", dict(rates))
print("countries:", dict(countries))
print("return days:", dict(returns))
print("handling:", dict(handling))
print("transit:", dict(transit))
print("seller:", dict(sellers))
print("inventory == stock:", dict(inv_match))
