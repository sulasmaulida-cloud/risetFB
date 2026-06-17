import csv
from collections import Counter

with open("batch_1_kursus_online.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = list(reader)

total_ads = len(rows)
print(f"Total ads analyzed in CSV: {total_ads}")

# 1. Niches
niches = [row["niche"] for row in rows]
niche_counts = Counter(niches)

print("\n=== Niche Distribution ===")
for niche, count in niche_counts.most_common():
    print(f"  - {niche}: {count} ads ({count/total_ads*100:.1f}%)")

# 2. Hooks (Hook Awal)
# Let's count some key words or phrases at the start of ad copies
hooks = [row["hook_awal"] for row in rows if row["hook_awal"] != "tidak terlihat"]
print("\n=== Sample of 10 Hook Awals ===")
for idx, h in enumerate(hooks[:10]):
    print(f"  {idx+1}. {h[:120]}")

# 3. Funnels
funnels = [row["jenis_funnel"] for row in rows]
funnel_counts = Counter(funnels)
print("\n=== Funnel Types ===")
for funnel, count in funnel_counts.most_common():
    print(f"  - {funnel}: {count} ads ({count/total_ads*100:.1f}%)")

# 4. Prices
prices = [row["harga_terlihat"] for row in rows if row["harga_terlihat"] != "tidak terlihat"]
price_counts = Counter(prices)
print("\n=== Range of Prices ===")
print(f"Number of ads with visible prices: {len(prices)} ({len(prices)/total_ads*100:.1f}%)")
for price, count in price_counts.most_common(10):
    print(f"  - {price}: {count} ads")

# 5. Top 5 highest scoring patterns
print("\n=== Top 5 Course Patterns (by Score) ===")
# We want unique combinations of Brand + Niche + Product Name
seen_products = set()
unique_products = []
for row in rows:
    prod_id = (row["nama_brand"], row["niche"], row["nama_produk"])
    if prod_id not in seen_products:
        seen_products.add(prod_id)
        unique_products.append(row)

# Sort by skor_total desc
sorted_products = sorted(unique_products, key=lambda x: int(x["skor_total"]), reverse=True)
for idx, prod in enumerate(sorted_products[:5]):
    print(f"\n{idx+1}. Brand: {prod['nama_brand']} | Product: {prod['nama_produk']}")
    print(f"   Niche: {prod['niche']} | Total Score: {prod['skor_total']} (Demand: {prod['skor_demand']}, Offer: {prod['skor_offer']}, Funnel: {prod['skor_funnel']}, Duplication: {prod['skor_duplikasi']})")
    print(f"   Peluang Duplikasi: {prod['peluang_duplikasi']}")
    print(f"   Format: {prod['format_produk']} | Price: {prod['harga_terlihat']}")
    print(f"   Funnel: {prod['jenis_funnel']} | Checkout/WA: {prod['checkout_or_wa']}")
    print(f"   Catatan Rekomendasi: {prod['catatan_rekomendasi']}")
