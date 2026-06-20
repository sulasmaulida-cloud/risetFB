import json
import re
from collections import Counter

def clean_brand(brand):
    if not brand:
        return "tidak terlihat"
    brand = brand.replace("​", "").strip()
    if brand.lower() in ["active", "inactive", "sponsored", "bersponsor", "see ad details", "platforms", "unknown"]:
        return "tidak terlihat"
    return brand

def split_card_text(card_text):
    # Regex to split on Active/Inactive that are followed by Library ID or started running
    chunks = re.split(r'\n(?=(?:Active|Inactive)\s*\n\s*(?:Library ID:|ID Perpustakaan:|Started running on|Mulai berjalan pada|Platforms|\u200b))', card_text)
    return [c.strip() for c in chunks if c.strip()]

def parse_chunk(chunk, default_brand, default_start_date, default_cta_link, default_cta_text):
    lines = [l.strip() for l in chunk.split('\n') if l.strip()]
    
    # 1. Extract Library ID
    lib_id = None
    for line in lines:
        match = re.search(r'(?:Library ID:|ID Perpustakaan:)\s*(\d+)', line, re.IGNORECASE)
        if match:
            lib_id = match.group(1)
            break
            
    # 2. Extract Start Date
    start_date = default_start_date
    for line in lines:
        if "Started running on" in line:
            start_date = line.replace("Started running on", "").strip()
            break
        elif "Mulai berjalan pada" in line:
            start_date = line.replace("Mulai berjalan pada", "").strip()
            break
            
    # 3. Find Sponsored index
    sponsored_idx = -1
    for idx, line in enumerate(lines):
        if line.lower() in ["sponsored", "bersponsor"]:
            sponsored_idx = idx
            break
            
    brand = default_brand
    if sponsored_idx > 0:
        # Check if the line before sponsored is not a system line
        candidate_brand = lines[sponsored_idx - 1]
        if not any(x in candidate_brand.lower() for x in ["see ad details", "lihat detail", "open drop-down", "platforms", "active", "inactive"]):
            brand = candidate_brand
            
    copy_lines = []
    cta_link = default_cta_link
    cta_text = default_cta_text
    
    if sponsored_idx != -1:
        cta_keywords = ["learn more", "apply now", "sign up", "whatsapp", "daftar", "beli", "hubungi", "download", "get offer", "selengkapnya", "kirim pesan", "send message", "shop now", "hubungi kami", "pesan sekarang"]
        
        for line in lines[sponsored_idx + 1:]:
            lower_line = line.lower()
            if any(x in lower_line for x in ["see ad details", "lihat detail iklan", "see details", "lihat detail", "id perpustakaan", "library id:"]):
                continue
            copy_lines.append(line)
            
        # Trim CTA section from the end of copy_lines
        for i in range(1, min(4, len(copy_lines) + 1)):
            idx_from_end = -i
            line_val = copy_lines[idx_from_end].lower()
            if any(line_val == k for k in cta_keywords) or any(line_val.startswith(k) and len(line_val) < 20 for k in cta_keywords):
                copy_lines = copy_lines[:idx_from_end]
                break
                
        # If the last line now looks like a domain name
        if copy_lines:
            last_line = copy_lines[-1]
            if "." in last_line and " " not in last_line and len(last_line) < 30:
                copy_lines.pop()
                
    copy = "\n".join(copy_lines)
    if not copy or len(copy.strip()) < 10:
        # Fallback
        copy_lines = []
        started = False
        for line in lines:
            if started:
                if any(x in line.lower() for x in ["see ad details", "lihat detail iklan", "see details", "lihat detail"]):
                    break
                copy_lines.append(line)
            elif line == brand:
                started = True
        copy = "\n".join(copy_lines)
        
    return lib_id, brand, start_date, copy.strip()

def classify_ad(brand, copy, keyword):
    text = (brand + " " + copy + " " + keyword).lower()
    
    # 1. Product Type
    product_type = "Lainnya"
    if any(x in text for x in ["generos", "gizidat", "paramorina", "osb", "upbrainina", "vitamin", "madu", "herbal", "nutrisi", "suplemen", "brain booster", "lapis emas", "brainboost"]):
        product_type = "Suplemen & Vitamin"
    elif any(x in text for x in ["buku", "flashcard", "kartu", "membaca", "suku kata", "printable", "busy book", "buku bicaralah", "kamus anak", "print out"]):
        product_type = "Buku & Flashcard"
    elif any(x in text for x in ["kelas", "webinar", "e-book", "ebook", "panduan pdf", "ecourse", "e-course", "kursus", "training", "workshop parent", "kulwap", "audiolyfe", "audio khusus", "audio terapi", "parenting"]):
        product_type = "Kelas & Panduan Orang Tua"
    elif any(x in text for x in ["terapi wicara", "klinik", "dokter anak", "tumbuh kembang", "terapi okupasi", "fisioterapi", "yamet", "speech therapist", "wicaraku"]):
        product_type = "Terapi Wicara & Klinik"
    elif any(x in text for x in ["mainan", "puzzle", "sensory", "sensori", "playdough", "lilin", "balok", "lego", "busy board"]):
        product_type = "Mainan Edukasi / Sensori"
        
    # 2. Marketing Angle
    angle = "Edukasi & Tips Umum"
    if any(x in text for x in ["cemas", "khawatir", "takut", "iri", "minder", "sedih", "tetangga", "bandingkan", "belum bisa panggil", "kok belum", "menyesal", "layar", "gadget", "hp", "kecanduan"]):
        angle = "Parental Anxiety & Guilt"
    elif any(x in text for x in ["nutrisi", "otak", "vitamin", "herbal", "saraf", "booster", "daya ingat", "konsentrasi"]):
        angle = "Brain Booster & Nutrition"
    elif any(x in text for x in ["cara stimulasi", "latih di rumah", "terapi sendiri", "stimulasi mandiri", "praktis", "panduan praktis"]):
        angle = "Practical Home Stimulation"
    elif any(x in text for x in ["persiapan sekolah", "sosialisasi", "minder", "teman", "sekolah"]):
        angle = "Social & Academic Readiness"
        
    # 3. Pain Points
    pain_points = []
    if any(x in text for x in ["hp", "gadget", "screen time", "layar", "kecanduan"]):
        pain_points.append("Gadget / Screen Time")
    if any(x in text for x in ["tantrum", "marah", "mengamuk", "teriak", "sulit diatur", "emosi"]):
        pain_points.append("Tantrum & Emosi Anak")
    if any(x in text for x in ["dibandingkan", "anak tetangga", "belum panggil", "belum bicara", "belum bisa"]):
        pain_points.append("Social Comparison / Delayed Milestones")
    if any(x in text for x in ["fokus", "konsentrasi", "kontak mata", "cuek", "dipanggil gak nyahut"]):
        pain_points.append("Kurang Fokus / Kontak Mata")
        
    if not pain_points:
        pain_points.append("Speech Delay Umum")
        
    # 4. Promise / Benefit
    promise = []
    if any(x in text for x in ["lancar bicara", "tambah kosakata", "cerewet", "ngocek", "bicara lancar", "aktif bicara"]):
        promise.append("Lancar Bicara & Tambah Kosakata")
    if any(x in text for x in ["fokus", "kontak mata membaik", "tenang", "kurangi tantrum", "emosi stabil"]):
        promise.append("Lebih Fokus & Emosi Stabil")
    if any(x in text for x in ["nutrisi otak", "kecerdasan", "otak cerdas", "kembang otak"]):
        promise.append("Nutrisi Otak & Kecerdasan")
    if any(x in text for x in ["terapi sendiri", "hemat", "tanpa klinik", "di rumah"]):
        promise.append("Bisa Terapi Mandiri di Rumah")
        
    if not promise:
        promise.append("Mengatasi Terlambat Bicara")
        
    return product_type, angle, ", ".join(pain_points), ", ".join(promise)

def main():
    try:
        with open("raw_speech_delay_ads.json", "r", encoding="utf-8") as f:
            ads = json.load(f)
    except FileNotFoundError:
        print("raw_speech_delay_ads.json not found! Please run the scraper first.")
        return

    processed = []
    
    # Simple regex to check for Shopee / Toko / WA
    wa_pattern = re.compile(r"(wa\.me|api\.whatsapp\.com|chat\.whatsapp|whatsapp)", re.IGNORECASE)
    marketplace_pattern = re.compile(r"(shopee|tokopedia|lazada|blibli|shp\.ee)", re.IGNORECASE)
    
    for idx, ad in enumerate(ads):
        lib_id_to_find = ad["lib_id"]
        chunks = split_card_text(ad["cardText"])
        
        # Find matching chunk
        matching_chunk = None
        for chunk in chunks:
            if lib_id_to_find in chunk:
                matching_chunk = chunk
                break
        if not matching_chunk:
            matching_chunk = chunks[0] if chunks else ad["cardText"]
            
        _, brand, start_date, copy = parse_chunk(matching_chunk, ad["brand"], ad["start_date"], ad["cta_link"], ad["cta_text"])
        brand = clean_brand(brand)
        cta_link = ad["cta_link"]
        cta_text = ad["cta_text"]
        
        product_type, angle, pain_point, promise = classify_ad(brand, copy, ad["keyword"])
        
        # Determine CTA destination
        cta_dest = "Landing Page"
        if wa_pattern.search(cta_link) or wa_pattern.search(copy) or "wa" in cta_text.lower() or "whatsapp" in cta_text.lower() or "kirim pesan" in cta_text.lower() or "hubungi kami" in cta_text.lower() or "pesan sekarang" in cta_text.lower():
            cta_dest = "WhatsApp"
        elif marketplace_pattern.search(cta_link) or marketplace_pattern.search(copy):
            cta_dest = "Marketplace (Shopee/Tokopedia)"
            
        processed.append({
            "id": idx + 1,
            "lib_id": lib_id_to_find,
            "brand_name": brand,
            "status_iklan": "Active",
            "tanggal_mulai_iklan": start_date,
            "platform_iklan": ad["platforms"],
            "keyword_pencarian": ad["keyword"],
            "copy_utama": copy,
            "kategori_produk": product_type,
            "marketing_angle": angle,
            "pain_point": pain_point,
            "promise_benefit": promise,
            "cta_text": cta_text,
            "cta_link": cta_link,
            "cta_destination": cta_dest,
            "detail_link": ad["detail_link"]
        })
        
    # Save processed ads
    with open("processed_speech_delay_ads.json", "w", encoding="utf-8") as f:
        json.dump(processed, f, indent=4, ensure_ascii=False)
        
    print(f"\nSuccessfully processed {len(processed)} ads.")
    print("Saved to processed_speech_delay_ads.json")
    
    # Generate statistics for the report
    types = [p["kategori_produk"] for p in processed]
    angles = [p["marketing_angle"] for p in processed]
    brands = [p["brand_name"] for p in processed if p["brand_name"] != "tidak terlihat"]
    ctas = [p["cta_destination"] for p in processed]
    
    print("\n=== STATISTICS ===")
    print("\nProduct Types:")
    for k, v in Counter(types).most_common():
        print(f"  - {k}: {v} ({v/len(processed)*100:.1f}%)")
        
    print("\nMarketing Angles:")
    for k, v in Counter(angles).most_common():
        print(f"  - {k}: {v} ({v/len(processed)*100:.1f}%)")
        
    print("\nCTA Channels:")
    for k, v in Counter(ctas).most_common():
        print(f"  - {k}: {v} ({v/len(processed)*100:.1f}%)")
        
    print("\nTop Advertisers/Brands:")
    for k, v in Counter(brands).most_common(15):
        print(f"  - {k}: {v} ads")

if __name__ == "__main__":
    main()
