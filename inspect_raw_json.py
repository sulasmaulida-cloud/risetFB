import json

with open("raw_ads.json", "r", encoding="utf-8") as f:
    ads = json.load(f)

print(f"Total ads: {len(ads)}")
for idx in range(min(5, len(ads))):
    ad = ads[idx]
    print(f"\n--- Ad {idx+1} ---")
    print(f"lib_id: {ad['lib_id']}")
    print(f"brand: {ad['brand']}")
    print(f"cta_text: {ad['cta_text']}")
    print(f"cta_link: {ad['cta_link']}")
    print(f"cardText length: {len(ad['cardText'])}")
    print("cardText lines:")
    lines = ad['cardText'].split('\n')
    for line_idx, line in enumerate(lines[:15]):
        print(f"  Line {line_idx+1}: '{line}'")
