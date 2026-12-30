import json, glob, collections

nonnull = collections.Counter()
examples = {}
vals = collections.defaultdict(list)
for f in glob.glob("raw/pages/*.json"):
    d = json.load(open(f, encoding="utf-8"))
    for v in d.get("ls_variants") or []:
        for k in ("promotional_price_number", "price_table_discount_amount_number",
                  "promotion_discount_amount_number", "price_discount_percentage_number",
                  "price_without_taxes", "price_with_payment_discount_short",
                  "max_payment_discount_max_installments"):
            if v.get(k) not in (None, "", False):
                nonnull[k] += 1
                if len(vals[k]) < 5:
                    vals[k].append((v.get("price_number"), v.get(k)))
        # check installments keys
        inst = v.get("installments_data_parsed") or {}
        for prov, plans in inst.items():
            if isinstance(plans, dict):
                for kk in plans:
                    if not str(kk).isdigit():
                        nonnull["nonnumeric_installment_key"] += 1
                        if len(vals["nonnumeric_installment_key"]) < 5:
                            vals["nonnumeric_installment_key"].append((prov, kk))
print("non-null counts:", dict(nonnull))
for k, v in vals.items():
    print(k, v)
# distribution of providers
providers = collections.Counter()
for f in glob.glob("raw/pages/*.json"):
    d = json.load(open(f, encoding="utf-8"))
    for v in d.get("ls_variants") or []:
        inst = v.get("installments_data_parsed") or {}
        for prov in inst:
            providers[prov] += 1
print("providers:", dict(providers))
