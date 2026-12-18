"""
generate_data.py - builds data_raw.csv: a simulated order log of Kaspi.kz marketplace sellers,
January-June 2026.

The simulation is anchored on public numbers (see data_note.pdf for links):
  * Kaspi Delivery tariffs for sellers from 1 Jan 2026, without VAT (guide.kaspi.kz, q2288)
  * VAT 16% charged on top of the tariff and the commission (guide.kaspi.kz; Kaspi tariff notes)
  * Commission by category: 12.5%, 7.3%, 15.5% incl. VAT (Kaspi tariff table, 2026)
  * Average e-commerce order about 15,800 KZT (Kaspi 3Q 2025 results: 795 bn KZT GMV / 50.3 mn purchases)
  * Cost of goods 43-58% of price in published unit-economics examples (konabayev.com, kazbusiness.kz)

Everything else (category mix, price spread, cost ratio spread, weights, delivery-type mix) is an
assumption and is listed in data_note.pdf. Random seed is fixed, so anyone gets the same file.

The script also adds realistic "dirt" (mixed formats, duplicates, typos, missing values) so that
analysis.ipynb has real cleaning work to do. Run:  python generate_data.py
"""
import numpy as np
import pandas as pd

SEED = 2026
N_SELLERS = 160
N_ORDERS = 3200
rng = np.random.default_rng(SEED)

VAT = 0.16

# ---- real tariff grid, KZT without VAT, from 1 Jan 2026 (guide.kaspi.kz/partner/ru/shop/delivery/shipping/q2288)
LOW_VALUE = [(1_000, 49, 49, 49), (3_000, 149, 149, 149), (5_000, 199, 199, 199), (10_000, 699, 799, 799)]
BY_WEIGHT = [(5, 1099, 1299, 1699), (15, 1349, 1699, 1849), (30, 2299, 3599, 3149),
             (60, 2899, 5649, 3599), (100, 4149, 8549, 5599), (np.inf, 6449, 11999, 8449)]
COL = {"city": 1, "kazakhstan": 2, "express": 3}


def kaspi_tariff(price, weight, dtype):
    """Seller's Kaspi Delivery fee without VAT for one order."""
    c = COL[dtype]
    if price < 10_000:
        for upper, *fees in LOW_VALUE:
            if price < upper:
                return fees[c - 1]
    for upper, *fees in BY_WEIGHT:
        if weight <= upper:
            return fees[c - 1]


# ---- categories: (commission incl. VAT - real; the rest - assumptions)
#        name                commission share  median_price sigma  cogs_mean  median_kg
CATS = [("Phone accessories",    0.155, 0.11,  4_500,  0.60, 0.45, 0.2),
        ("Electronics",          0.125, 0.12, 32_000,  0.85, 0.68, 1.0),
        ("Clothing & shoes",     0.125, 0.16,  9_500,  0.55, 0.50, 0.8),
        ("Beauty & health",      0.125, 0.14,  6_500,  0.60, 0.50, 0.4),
        ("Home & kitchen",       0.125, 0.14, 12_000,  0.70, 0.55, 2.5),
        ("Kids & toys",          0.125, 0.10,  8_500,  0.60, 0.55, 1.2),
        ("Food & pet food",      0.073, 0.12,  7_500,  0.60, 0.70, 3.0),
        ("Jewellery & watches",  0.155, 0.11, 13_000,  0.80, 0.42, 0.2)]
cat = pd.DataFrame(CATS, columns=["category", "commission", "share", "median_price", "sigma", "cogs_mean", "median_kg"])

CITIES = ["Almaty", "Astana", "Shymkent", "Karaganda", "Aktobe", "Pavlodar", "Atyrau", "Ust-Kamenogorsk"]
CITY_P = [0.38, 0.24, 0.10, 0.07, 0.06, 0.05, 0.05, 0.05]

# ---- sellers: each seller works in one category, from one city, with its own cost level
sellers = pd.DataFrame({
    "seller_id": [f"S{n:04d}" for n in range(1, N_SELLERS + 1)],
    "category": rng.choice(cat.category, N_SELLERS, p=cat.share),
    "seller_city": rng.choice(CITIES, N_SELLERS, p=CITY_P),
    "seller_cost_shift": rng.normal(0, 0.04, N_SELLERS),   # some sellers buy cheaper than others
})
sellers = sellers.merge(cat, on="category")
size = rng.lognormal(0, 0.9, N_SELLERS)                   # a few big sellers, many small ones
sellers["weight_in_sample"] = size / size.sum()

# ---- orders
o = sellers.sample(N_ORDERS, replace=True, weights="weight_in_sample", random_state=SEED).reset_index(drop=True)
o["order_id"] = [f"KSP-{n:06d}" for n in rng.choice(np.arange(100_000, 999_999), N_ORDERS, replace=False)]
start = np.datetime64("2026-01-01")
o["order_date"] = start + rng.integers(0, 181, N_ORDERS).astype("timedelta64[D]")

price = np.exp(np.log(o.median_price) + rng.normal(0, 1, N_ORDERS) * o.sigma)
price = np.clip(price, 300, 1_500_000)
# sellers use "psychological" prices: 4 990, 9 990, 12 490 ...
o["price_kzt"] = (np.round(price / 500) * 500 - 10).clip(lower=290).astype(int)

a = o.cogs_mean * 30
cogs_ratio = np.clip(rng.beta(a, 30 - a) + o.seller_cost_shift, 0.15, 0.95)
o["cogs_kzt"] = (o.price_kzt * cogs_ratio).round(0).astype(int)

o["weight_kg"] = np.round(np.exp(np.log(o.median_kg) + rng.normal(0, 0.7, N_ORDERS)), 2).clip(0.05, 120)

# delivery type: same city as seller -> mostly "city"; otherwise across Kazakhstan; some express
same_city = rng.random(N_ORDERS) < 0.5
express = rng.random(N_ORDERS) < 0.10
o["delivery_type"] = np.where(express, "express", np.where(same_city, "city", "kazakhstan"))
o["buyer_city"] = np.where(o.delivery_type == "kazakhstan",
                           [rng.choice([c for c in CITIES if c != s]) for s in o.seller_city],
                           o.seller_city)

o["delivery_fee_kzt"] = [round(kaspi_tariff(p, w, d) * (1 + VAT), 2)
                         for p, w, d in zip(o.price_kzt, o.weight_kg, o.delivery_type)]
o["commission_pct"] = (o.commission * 100).round(1)

raw = o[["order_id", "order_date", "seller_id", "seller_city", "buyer_city", "category", "commission_pct",
         "price_kzt", "cogs_kzt", "weight_kg", "delivery_type", "delivery_fee_kzt"]].copy()

# =====================================================================  add realistic dirt
raw = raw.astype(object)
n = len(raw)
pick = lambda share: rng.choice(n, int(n * share), replace=False)

# dates in three formats (different export tools)
for i in pick(0.30):
    raw.at[i, "order_date"] = pd.Timestamp(raw.at[i, "order_date"]).strftime("%d.%m.%Y")
for i in pick(0.15):
    v = raw.at[i, "order_date"]
    if not isinstance(v, str):
        raw.at[i, "order_date"] = pd.Timestamp(v).strftime("%d/%m/%Y")
raw["order_date"] = [v if isinstance(v, str) else pd.Timestamp(v).strftime("%Y-%m-%d") for v in raw.order_date]

# prices written as text
for i in pick(0.25):
    p = int(raw.at[i, "price_kzt"])
    raw.at[i, "price_kzt"] = rng.choice([f"{p:,}".replace(",", " ") + " ₸", f"{p:,} KZT", f"{p} тг"])

# category labels in Russian or lower case
RU = {"Phone accessories": "Аксессуары для телефонов", "Electronics": "Электроника",
      "Clothing & shoes": "Одежда и обувь", "Beauty & health": "Красота и здоровье",
      "Home & kitchen": "Дом и кухня", "Kids & toys": "Детские товары",
      "Food & pet food": "Продукты и зоотовары", "Jewellery & watches": "Украшения и часы"}
for i in pick(0.20):
    raw.at[i, "category"] = RU[raw.at[i, "category"]]
for i in pick(0.08):
    raw.at[i, "category"] = str(raw.at[i, "category"]).lower() + " "

# delivery type in different spellings
SPELL = {"city": ["Город", "по городу", "CITY"], "kazakhstan": ["Казахстан", "межгород", "KZ"],
         "express": ["Express", "экспресс"]}
for i in pick(0.25):
    raw.at[i, "delivery_type"] = rng.choice(SPELL[raw.at[i, "delivery_type"]])

# weight: some in grams, some missing
for i in pick(0.05):
    raw.at[i, "weight_kg"] = f"{int(float(raw.at[i, 'weight_kg']) * 1000)} g"
for i in pick(0.03):
    raw.at[i, "weight_kg"] = ""

# missing delivery fee (export glitch) - can be recomputed from the public tariff
for i in pick(0.04):
    raw.at[i, "delivery_fee_kzt"] = ""

# seller id typed with spaces / lower case
for i in pick(0.05):
    raw.at[i, "seller_id"] = " " + str(raw.at[i, "seller_id"]).lower()

# impossible values: price typos and cost entered in tiyn (x100)
for i in pick(0.003):
    raw.at[i, "price_kzt"] = rng.choice([0, 99_999_999])
for i in pick(0.004):
    raw.at[i, "cogs_kzt"] = int(raw.at[i, "cogs_kzt"]) * 100

# duplicated rows (same order exported twice)
raw = pd.concat([raw, raw.sample(frac=0.025, random_state=SEED)]).sample(frac=1, random_state=SEED)

raw.to_csv("data_raw.csv", index=False, encoding="utf-8")
print(f"data_raw.csv: {len(raw)} rows x {raw.shape[1]} columns")
print("mean clean price:", round(o.price_kzt.mean()), "KZT (anchor: ~15,800)")
