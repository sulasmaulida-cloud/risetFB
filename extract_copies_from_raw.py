import json
import re

with open("raw_ads.json", "r", encoding="utf-8") as f:
    ads = json.load(f)

print(f"Loaded {len(ads)} ads from raw_ads.json")

def clean_and_extract_copy(ad):
    card_text = ad.get("cardText", "")
    lines = [line.strip() for line in card_text.split('\n') if line.strip()]
    
    # 1. Find the start date and status
    status = "Active"
    start_date = "tidak terlihat"
    for line in lines:
        if "Started running on" in line:
            start_date = line.replace("Started running on", "").strip()
            break
        elif "Mulai berjalan pada" in line:
            start_date = line.replace("Mulai berjalan pada", "").strip()
            break
            
    # 2. Extract brand name
    # Brand name is usually the line right before "Sponsored" or "Bersponsor"
    brand = "tidak terlihat"
    sponsored_idx = -1
    for idx, line in enumerate(lines):
        if line.lower() in ["sponsored", "bersponsor"]:
            sponsored_idx = idx
            if idx > 0:
                brand = lines[idx - 1]
            break
            
    # If not found by "Sponsored", fallback to the one scraped or the first line after header metadata
    if brand == "tidak terlihat" or brand.lower() in ["active", "inactive", "platforms", "open drop-down", "see ad details"]:
        brand = ad.get("brand", "tidak terlihat")

    # 3. Extract ad copy
    # Ad copy starts after "Sponsored" / "Bersponsor"
    copy = ""
    if sponsored_idx != -1 and sponsored_idx < len(lines) - 1:
        # Find where it ends.
        # It usually ends before the CTA block.
        # The CTA block starts with a link/domain (like SKILLEDUCATION.ID, WWW.ENGLISHNESIA.ID, WA.ME, API.WHATSAPP.COM)
        # or a line that has the CTA button (Learn more, Apply now, etc.)
        # Let's collect all lines after sponsored_idx
        copy_lines = []
        cta_keywords = ["learn more", "apply now", "sign up", "whatsapp", "daftar", "beli", "hubungi", "download", "get offer", "selengkapnya", "kirim pesan", "send message", "shop now"]
        
        for line in lines[sponsored_idx + 1:]:
            lower_line = line.lower()
            # If we see a CTA button or a line that looks like the CTA headline (often repeating the domain or containing CTA keywords + 'apply now' etc.)
            # But wait, some copies contain the word 'daftar' or 'whatsapp'.
            # A CTA block line is usually near the end of the card and has a specific CTA button.
            # Let's check if the line matches the CTA text or contains details link.
            if any(x in lower_line for x in ["see ad details", "lihat detail iklan", "see details", "lihat detail"]):
                continue
                
            # If the line is exactly the CTA button text
            if lower_line in cta_keywords or any(lower_line == c.strip() for c in cta_keywords):
                break
                
            # Usually the last few lines are the CTA section.
            # If the line contains the brand's domain and CTA text, e.g. "SKILLEDUCATION.ID ... Apply now"
            # In Facebook Ads, the CTA block has format:
            # LINE 1: DOMAIN (e.g. SKILLEDUCATION.ID)
            # LINE 2: Headline
            # LINE 3: CTA Button (e.g. Apply now)
            # So if we see a line that is a domain or exactly matches the CTA button at the end, we can stop.
            copy_lines.append(line)
            
        # Let's clean the accumulated copy lines.
        # If the last line of copy_lines looks like the CTA section, let's remove it.
        # In FB Ads Library text, the CTA section is appended at the very end.
        # Let's check the last 2-3 lines of copy_lines.
        # If any of them contains the CTA button text or is a repeat of domain/brand, we can trim them.
        if len(copy_lines) > 2:
            last_line = copy_lines[-1].lower()
            prev_line = copy_lines[-2].lower()
            # If the last line is a CTA button
            if any(k in last_line for k in cta_keywords) and len(last_line) < 30:
                copy_lines.pop()
            # If the new last line looks like a domain name
            if len(copy_lines) > 1:
                new_last = copy_lines[-1]
                if "." in new_last and len(new_last) < 40 and not any(c in new_last for c in [" ", ",", "!"]):
                    copy_lines.pop()
                    
        copy = "\n".join(copy_lines)
    
    # Fallback if copy is too short
    if not copy or len(copy) < 20:
        copy = ad.get("copy_utama", "")
        
    return brand, start_date, copy

processed_ads = []
for idx, ad in enumerate(ads):
    brand, start_date, copy = clean_and_extract_copy(ad)
    
    # Clean brand
    brand = brand.replace("​", "").strip()
    if not brand or brand.lower() in ["active", "inactive", "sponsored", "bersponsor", "see ad details", "platforms"]:
        brand = "tidak terlihat"
        
    # Skip physical/ASUS ads
    exclude_words = ["asus", "mengemudi", "lash", "salon", "sewa", "rental", "mobil", "kost", "properti", "perumahan", "klinik", "gigi", "catering", "makanan", "aqiqah"]
    if any(w in brand.lower() or w in copy.lower() for w in exclude_words):
        continue
        
    # Indicators for digital learning products
    indicators = ["kursus", "kelas", "belajar", "training", "toefl", "ielts", "inggris", "english", "jerman", "deutsch", "arab", "jepang", "matematika", "coding", "canva", "excel", "copywriting", "bisnis", "digital", "ai", "content", "affiliate", "freelancer", "desain", "latihan", "bimbel", "cpns", "academy", "school", "bootcamp", "edukasi", "education"]
    if not any(ind in brand.lower() or ind in copy.lower() for ind in indicators):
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

print(f"Successfully processed and cleaned {len(processed_ads)} digital course ads.")

# Save to processed_ads.json
with open("processed_ads.json", "w", encoding="utf-8") as f:
    json.dump(processed_ads, f, indent=4, ensure_ascii=False)
print("Saved to processed_ads.json")

# Print the top brands again
brands = {}
for ad in processed_ads:
    brand = ad["brand"]
    brands[brand] = brands.get(brand, 0) + 1
    
print("\nTop processed digital brands:")
for b, c in sorted(brands.items(), key=lambda x: x[1], reverse=True)[:15]:
    print(f"  - {b}: {c} ads")
    
# Print a sample of 3 processed ads
print("\nSample of 3 processed ads:")
for idx, ad in enumerate(processed_ads[:3]):
    print(f"\n{idx+1}. Brand: {ad['brand']} | Start Date: {ad['start_date']}")
    print(f"   CTA: {ad['cta_text']} -> {ad['cta_link']}")
    print(f"   Copy:\n{ad['copy_utama'][:400]}...")
    print("-" * 60)
