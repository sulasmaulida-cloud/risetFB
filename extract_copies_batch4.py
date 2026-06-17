import json

with open("raw_ads_batch4.json", "r", encoding="utf-8") as f:
    ads = json.load(f)

print(f"Loaded {len(ads)} ads from raw_ads_batch4.json")

def clean_and_extract_copy(ad):
    card_text = ad.get("cardText", "")
    lines = [line.strip() for line in card_text.split('\n') if line.strip()]
    
    status = "Active"
    start_date = "tidak terlihat"
    for line in lines:
        if "Started running on" in line:
            start_date = line.replace("Started running on", "").strip()
            break
        elif "Mulai berjalan pada" in line:
            start_date = line.replace("Mulai berjalan pada", "").strip()
            break
            
    brand = "tidak terlihat"
    sponsored_idx = -1
    for idx, line in enumerate(lines):
        if line.lower() in ["sponsored", "bersponsor"]:
            sponsored_idx = idx
            if idx > 0:
                brand = lines[idx - 1]
            break
            
    if brand == "tidak terlihat" or brand.lower() in ["active", "inactive", "platforms", "open drop-down", "see ad details"]:
        brand = ad.get("brand", "tidak terlihat")

    copy = ""
    if sponsored_idx != -1 and sponsored_idx < len(lines) - 1:
        copy_lines = []
        cta_keywords = ["learn more", "apply now", "sign up", "whatsapp", "daftar", "beli", "hubungi", "download", "get offer", "selengkapnya", "unduh", "dapatkan", "pakai", "send message", "kirim pesan"]
        
        for line in lines[sponsored_idx + 1:]:
            lower_line = line.lower()
            if any(x in lower_line for x in ["see ad details", "lihat detail iklan", "see details", "lihat detail"]):
                continue
            if lower_line in cta_keywords or any(lower_line == c.strip() for c in cta_keywords):
                break
            copy_lines.append(line)
            
        if len(copy_lines) > 2:
            last_line = copy_lines[-1].lower()
            if any(k in last_line for k in cta_keywords) and len(last_line) < 30:
                copy_lines.pop()
            if len(copy_lines) > 1:
                new_last = copy_lines[-1]
                if "." in new_last and len(new_last) < 40 and not any(c in new_last for c in [" ", ",", "!"]):
                    copy_lines.pop()
                    
        copy = "\n".join(copy_lines)
    
    if not copy or len(copy) < 20:
        copy = ad.get("copy_utama", "")
        
    return brand, start_date, copy

processed_ads = []
for idx, ad in enumerate(ads):
    brand, start_date, copy = clean_and_extract_copy(ad)
    
    brand = brand.replace("​", "").strip()
    if not brand or brand.lower() in ["active", "inactive", "sponsored", "bersponsor", "see ad details", "platforms"]:
        brand = "tidak terlihat"
        
    # Skip physical/local services & physical products
    exclude_words = [
        "asus", "mengemudi", "lash", "salon", "sewa", "rental", "mobil", "kost", 
        "properti", "perumahan", "klinik", "gigi", "catering", "makanan", "aqiqah",
        "dessert", "cookie", "tart", "cake", "kue", "furniture", "sofa", "cabinet",
        "mebel", "kursi", "meja", "bibit", "benih", "pupuk", "tanaman", "vitamin",
        "obat", "herbal", "cat ", " cat", "paint", "projector", "proyektor", 
        "buku fisik", "dapur", "shampoo", "skincare", "lotion", "baju", "kaos",
        "gamis", "hijab", "tas", "dompet", "sepatu", "sandal", "panci", "wajan",
        "susu peninggi", "probiotic", "suplemen", "kosmetik", "lipbalm", "foundation",
        "glowing", "toner", "serum", "acne", "jerawat", "krim", "cream", "parfum",
        "bedak", "lipstik", "lipmatte", "eyeliner", "maskara", "skintific", "wardah",
        "kahf", "gmeelan", "interlac", "custom case", "kaos polos", "hisense", "kado fisik",
        "cetak foto", "cetak album"
    ]
    exclude_brands = [
        "dessert", "furniture", "paint", "bibit", "bisa cod", "seiiya noor", "viqmax",
        "meikastore", "puffin", "interlac", "gmeelan", "captain men", "astro custom",
        "skintific", "metro home", "adrienne"
    ]
    
    if any(w in brand.lower() or w in copy.lower() for w in exclude_words):
        continue
        
    if any(eb in brand.lower() for eb in exclude_brands):
        continue
        
    # Standard indicators for digital products
    indicators = [
        "ebook", "pdf", "buku", "panduan", "guide", "download", "unduh", "resep", 
        "template", "notion", "excel", "canva", "kursus", "kelas", "training", 
        "belajar", "bootcamp", "mentoring", "skripsi", "riset", "saas", "aplikasi", 
        "software", "tools", "membership", "komunitas", "webinar", "e-course", 
        "ecourse", "prompt", "gpt", "ai "
    ]
    
    matched = False
    for ind in indicators:
        if ind in brand.lower() or ind in copy.lower():
            if ind == "aplikasi":
                # Ensure it's not just "aplikasikan" or "diaplikasikan"
                clean_copy = copy.lower().replace("aplikasikan", "").replace("diaplikasikan", "")
                if "aplikasi" in brand.lower() or "aplikasi" in clean_copy:
                    matched = True
                    break
            else:
                matched = True
                break
                
    if not matched:
        continue
        
    processed_ads.append({
        "lib_id": ad["lib_id"],
        "keyword": ad["keyword"],
        "brand": brand,
        "status": "Active",
        "start_date": start_date,
        "platforms": ad["platforms"],
        "copy_utama": copy,
        "cta_text": ad["cta_text"],
        "cta_link": ad["cta_link"],
        "detail_link": ad["detail_link"]
    })

print(f"Successfully processed and cleaned {len(processed_ads)} digital platform-based ads.")

with open("processed_ads_batch4.json", "w", encoding="utf-8") as f:
    json.dump(processed_ads, f, indent=4, ensure_ascii=False)
print("Saved to processed_ads_batch4.json")

# Print the top brands again
brands = {}
for ad in processed_ads:
    brand = ad["brand"]
    brands[brand] = brands.get(brand, 0) + 1
    
print("\nTop processed digital brands (Batch 4):")
for b, c in sorted(brands.items(), key=lambda x: x[1], reverse=True)[:15]:
    print(f"  - {b}: {c} ads")
