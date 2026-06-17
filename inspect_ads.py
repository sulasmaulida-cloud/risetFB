import json

with open("raw_ads.json", "r", encoding="utf-8") as f:
    ads = json.load(f)

print(f"Total unique ads collected: {len(ads)}")

# Group by brand
brands = {}
for ad in ads:
    brand = ad.get("brand", "Unknown")
    brands[brand] = brands.get(brand, 0) + 1

print(f"Total unique brands: {len(brands)}")
print("\nTop 20 brands by ad count:")
sorted_brands = sorted(brands.items(), key=lambda x: x[1], reverse=True)
for brand, count in sorted_brands[:20]:
    print(f"  - {brand}: {count} ads")

print("\nSample of 10 ads (Brand, CTA Text, CTA Link):")
for idx, ad in enumerate(ads[:10]):
    print(f"{idx+1}. Brand: {ad['brand']}")
    print(f"   CTA Text: {ad['cta_text']}")
    print(f"   CTA Link: {ad['cta_link']}")
    print(f"   Detail: {ad['detail_link']}")
    copy_snippet = ad['copy_utama'].replace('\n', ' ')[:100]
    print(f"   Copy: {copy_snippet}...")
    print("-" * 50)
