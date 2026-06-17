import json

with open("raw_ads.json", "r", encoding="utf-8") as f:
    ads = json.load(f)

# Define words to exclude to filter physical products or offline local services
exclude_words = [
    "asus", "mengemudi", "lash", "salon", "karyawan up 45", "universitas", 
    "sewa", "rental", "mobil", "kost", "properti", "perumahan", "klinik",
    "gigi", "catering", "makanan", "aqiqah"
]

digital_ads = []
for ad in ads:
    brand = ad["brand"].lower()
    copy = ad["copy_utama"].lower()
    
    # Check if brand or copy matches excluded words
    if any(w in brand or w in copy for w in exclude_words):
        continue
        
    # Check if it looks like a digital course, ebook, templates, class, etc.
    # Keyword matches or general digital learning indicators
    indicators = [
        "kursus", "kelas", "belajar", "training", "toefl", "ielts", "inggris", 
        "jerman", "arab", "jepang", "matematika", "coding", "canva", "excel", 
        "copywriting", "bisnis", "digital", "ai", "content", "affiliate", 
        "freelancer", "desain", "latihan", "bimbel", "cpns"
    ]
    
    if any(ind in brand or ind in copy for ind in indicators):
        # Additional filter: make sure there is copy or it's not empty
        digital_ads.append(ad)

print(f"Total digital ads found: {len(digital_ads)}")

# Group by brand to verify diversity
brands = {}
for ad in digital_ads:
    brand = ad["brand"]
    brands[brand] = brands.get(brand, 0) + 1

print(f"Total unique digital brands: {len(brands)}")
print("\nUnique digital brands and their ad count:")
for brand, count in sorted(brands.items(), key=lambda x: x[1], reverse=True):
    print(f"  - {brand}: {count} ads")
    
# Let's save the filtered ads to digital_ads.json for further analysis
with open("digital_ads.json", "w", encoding="utf-8") as f:
    json.dump(digital_ads, f, indent=4, ensure_ascii=False)
print("\nSaved filtered digital ads to digital_ads.json")
