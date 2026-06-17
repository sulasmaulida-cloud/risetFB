import json

with open("raw_ads.json", "r", encoding="utf-8") as f:
    ads = json.load(f)

exclude_words = [
    "asus", "mengemudi", "lash", "salon", "karyawan up 45", "universitas", 
    "sewa", "rental", "mobil", "kost", "properti", "perumahan", "klinik",
    "gigi", "catering", "makanan", "aqiqah"
]

indicators = [
    "kursus", "kelas", "belajar", "training", "toefl", "ielts", "inggris", 
    "jerman", "arab", "jepang", "matematika", "coding", "canva", "excel", 
    "copywriting", "bisnis", "digital", "ai", "content", "affiliate", 
    "freelancer", "desain", "latihan", "bimbel", "cpns"
]

print("Skipped brands review:")
skipped = []
for ad in ads:
    brand = ad["brand"].lower()
    copy = ad["copy_utama"].lower()
    
    is_excluded = any(w in brand or w in copy for w in exclude_words)
    has_indicator = any(ind in brand or ind in copy for ind in indicators)
    
    if is_excluded or not has_indicator:
        skipped.append({
            "brand": ad["brand"],
            "is_excluded": is_excluded,
            "has_indicator": has_indicator,
            "copy_snippet": copy.replace('\n', ' ')[:100]
        })

# Group skipped by brand
skipped_brands = {}
for item in skipped:
    b = item["brand"]
    skipped_brands[b] = skipped_brands.get(b, []) + [item]

for b, items in skipped_brands.items():
    print(f"\nBrand: {b} ({len(items)} ads)")
    print(f"  Excluded? {items[0]['is_excluded']}, Has Indicator? {items[0]['has_indicator']}")
    print(f"  Sample Copy: {items[0]['copy_snippet']}")
