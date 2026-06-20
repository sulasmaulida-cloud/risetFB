import json
import csv
import re
from datetime import datetime

def detect_platform(url, page_text):
    if not url or url == "tidak terlihat":
        return "Custom Landing Page"
    
    text = (url + " " + page_text).lower()
    
    if "lynk.id" in text or "lynk" in text:
        return "Lynk.id"
    elif "scalev" in text:
        return "Scalev"
    elif "orderonline" in text or "orderhero" in text:
        return "OrderOnline"
    elif "mayar" in text:
        return "Mayar"
    elif "shopee" in text or "shp.ee" in text:
        return "Shopee"
    elif "tokopedia" in text or "tokopedia.link" in text:
        return "Tokopedia"
    elif "wa.me" in text or "api.whatsapp" in text or "whatsapp" in text:
        return "WhatsApp"
    else:
        return "Custom Landing Page"

def extract_price(copy):
    text = copy.lower()
    # Search for patterns like Rp 99.000, Rp. 299.000, 99 ribu, 99rb, IDR 49k, seharga 299ribu
    price_pattern = r'(?:rp\.?\s*|idr\s*|seharga\s*)(\d{1,3}(?:\.\d{3})+|\d{2,3}\s*(?:ribu|rb|k))'
    matches = re.findall(price_pattern, text)
    if matches:
        return f"Rp {matches[0].strip()}"
        
    num_matches = re.findall(r'(\d{2,3}\s*ribu|\d{1,3}\.\d{3})', text)
    if num_matches:
        for num in num_matches:
            pos = text.find(num)
            surrounding = text[max(0, pos-40):min(len(text), pos+40)]
            if any(k in surrounding for k in ["rp", "harga", "bayar", "promo", "only", "cuma", "investasi"]):
                return f"Rp {num}"
                
    if "gratis" in text or "free" in text:
        return "Rp 0 (Gratis / Lead Magnet)"
        
    return "tidak terlihat"

def determine_scores(kategori, price, brand_count, funnel):
    # Skor Demand (Permintaan): Tinggi untuk semua terkait anak/kesehatan
    s_demand = 5 if kategori in ["Suplemen & Vitamin", "Terapi Wicara & Klinik"] else 4
    
    # Skor Offer (Kemudahan Penawaran)
    s_offer = 4
    if "Rp 0" in price:
        s_offer = 5  # Gratis / Lead Magnet sangat mudah ditawarkan
    elif price == "tidak terlihat":
        s_offer = 3  # Tanpa harga agak sulit di-screen langsung
        
    # Skor Funnel
    s_funnel = 4
    if "WhatsApp" in funnel:
        s_funnel = 4  # CS WhatsApp sangat tinggi konversinya di ID
    elif "Landing Page" in funnel:
        s_funnel = 5  # Landing page otomatis
        
    # Skor Duplikasi (Kemudahan Direplikasi)
    s_dup = 3
    if kategori == "Kelas & Panduan Orang Tua":
        s_dup = 5  # Sangat mudah menduplikasi ebook/audio guide
    elif kategori == "Buku & Flashcard":
        s_dup = 4  # Flashcard mudah dicetak
    elif kategori == "Terapi Wicara & Klinik":
        s_dup = 2  # Layanan fisik sulit direplikasi tanpa terapis/klinik nyata
        
    # Brand count indicates competition
    if brand_count > 5:
        s_dup = max(2, s_dup - 1)  # Banyak kompetitor menurunkan potensi keunikan
        
    s_total = s_demand + s_offer + s_funnel + s_dup
    
    # Peluang duplikasi
    if s_total >= 17:
        peluang = "Sangat potensial"
    elif s_total >= 14:
        peluang = "Potensial"
    elif s_total >= 11:
        peluang = "Perlu validasi tambahan"
    else:
        peluang = "Lemah"
        
    return s_demand, s_offer, s_funnel, s_dup, s_total, peluang

def generate_recommendation(brand, kategori, price, cta_dest):
    if kategori == "Suplemen & Vitamin":
        return f"Niche suplemen otak anak sangat kompetitif (didominasi {brand}). Rekomendasi: Masuk melalui sudut pandang edukasi (buku/panduan stimulasi wicara) sebagai lead magnet murah sebelum menjual suplemen."
    elif kategori == "Buku & Flashcard":
        return f"Sangat potensial. Buat paket bundling buku stimulasi wicara fisik + akses ke video panduan praktek untuk orang tua. Konversi direct Shopee/Tokopedia atau landing page."
    elif kategori == "Kelas & Panduan Orang Tua":
        return f"Biaya produksi rendah. Produk berupa e-book panduan stimulasi atau audio terapi seperti Audiolyfe memiliki margin keuntungan tinggi dan sangat mudah dikirim otomatis via WhatsApp."
    elif kategori == "Terapi Wicara & Klinik":
        return f"Model bisnis jasa lokal ber-margin tinggi. Jalankan iklan FB/IG bertarget lokal radius 10-15km dari klinik dengan call-to-action langsung ke konsultasi WhatsApp gratis."
    else:
        return "Lakukan pengujian A/B testing menggunakan lead magnet edukasi speech delay gratis untuk mengumpulkan kontak database orang tua."

def main():
    try:
        with open("processed_speech_delay_ads.json", "r", encoding="utf-8") as f:
            ads = json.load(f)
    except FileNotFoundError:
        print("processed_speech_delay_ads.json not found!")
        return

    # Count brand frequencies to check repeating ads
    brands = [ad["brand_name"] for ad in ads if ad["brand_name"] != "tidak terlihat"]
    brand_counts = Counter(brands)

    csv_rows = []
    for idx, ad in enumerate(ads):
        brand = ad["brand_name"]
        copy = ad["copy_utama"]
        cta_link = ad["cta_link"]
        kategori = ad["kategori_produk"]
        
        # Heuristics for missing fields
        price = extract_price(copy)
        
        # Map product format
        format_prod = "Jasa Layanan Klinis"
        if kategori == "Suplemen & Vitamin":
            format_prod = "Produk Herbal / Suplemen"
        elif kategori == "Buku & Flashcard":
            format_prod = "Buku Cetak / Flashcards Fisik"
        elif kategori == "Kelas & Panduan Orang Tua":
            format_prod = "Ebook PDF / File Audio Stimulasi"
        elif kategori == "Mainan Edukasi / Sensori":
            format_prod = "Mainan Edukatif / Sensori Fisik"
            
        target_mkt = "Orang Tua (Khususnya Ibu) yang memiliki anak usia 1-6 tahun dengan gejala terlambat bicara"
        
        platform = detect_platform(cta_link, copy)
        
        # Funnel representation
        cta_dest = ad["cta_destination"]
        if cta_dest == "WhatsApp":
            jenis_funnel = "Direct WhatsApp Chat"
            catatan_funnel = "Iklan FB/IG > WhatsApp Chat > Edukasi CS > Transfer Bank / COD"
        elif cta_dest == "Marketplace (Shopee/Tokopedia)":
            jenis_funnel = f"Landing Page > Checkout ({platform})"
            catatan_funnel = f"Iklan FB/IG > Toko Resmi di {platform} > Pembelian Otomatis"
        else:
            jenis_funnel = "Facebook/Instagram Ads > Custom Landing Page"
            catatan_funnel = "Iklan FB/IG > Landing Page Edukatif > Formulir Kontak / Tombol WA"
            
        bonus = "tidak terlihat"
        if "bonus" in copy.lower() or "gratis" in copy.lower():
            bonus = "Ebook parenting gratis / free konsultasi terapis"
            
        guarantee = "tidak terlihat"
        if "garansi" in copy.lower() or "kembali uang" in copy.lower():
            guarantee = "Garansi 100% Asli / Garansi Khasiat"
            
        proof = "tidak terlihat"
        if "testimoni" in copy.lower() or "alumni" in copy.lower() or "ulasan" in copy.lower() or "bpom" in copy.lower() or "halal" in copy.lower():
            proof = "Testimoni Bunda & Izin BPOM/Halal MUI"
            
        urgensi = "tidak terlihat"
        if "terbatas" in copy.lower() or "promo" in copy.lower() or "hari ini" in copy.lower():
            urgensi = "Promo Diskon / Kuota Terbatas"
            
        lead_magnet = "tidak terlihat"
        if "gratis" in copy.lower() or "free" in copy.lower():
            lead_magnet = "Ebook Stimulasi Wicara Mandiri"
            
        s_demand, s_offer, s_funnel, s_dup, s_total, peluang = determine_scores(
            kategori, price, brand_counts.get(brand, 1), cta_dest
        )
        
        recom = generate_recommendation(brand, kategori, price, cta_dest)
        
        row = {
            "no": idx + 1,
            "tanggal_riset": datetime.now().strftime("%Y-%m-%d"),
            "batch_kategori": "Batch 5: Speech Delay & Tumbuh Kembang",
            "keyword_pencarian": ad["keyword_pencarian"],
            "nama_brand": brand,
            "kategori_produk": kategori,
            "niche": "Speech Delay / Terlambat Bicara",
            "nama_produk": f"Solusi Tumbuh Kembang - {brand}" if brand != "tidak terlihat" else "Solusi Tumbuh Kembang Anak",
            "status_iklan": "Active",
            "tanggal_mulai_iklan": ad["tanggal_mulai_iklan"],
            "platform_iklan": ad["platform_iklan"],
            "copy_utama": copy,
            "hook_awal": copy.split("\n")[0] if copy else "tidak terlihat",
            "pain_point": ad["pain_point"],
            "promise_benefit": ad["promise_benefit"],
            "target_market": target_mkt,
            "format_produk": format_prod,
            "cta": ad["cta_text"],
            "link_iklan": ad["detail_link"],
            "link_landing_page": cta_link,
            "jenis_funnel": jenis_funnel,
            "harga_terlihat": price,
            "bonus": bonus,
            "garansi": guarantee,
            "bukti_sosial": proof,
            "urgensi": urgensi,
            "lead_magnet": lead_magnet,
            "checkout_or_wa": "WhatsApp" if cta_dest == "WhatsApp" else "Landing Page",
            "catatan_funnel": catatan_funnel,
            "indikasi_iklan_berulang": "ya" if brand_counts.get(brand, 1) > 1 else "tidak",
            "skor_demand": s_demand,
            "skor_offer": s_offer,
            "skor_funnel": s_funnel,
            "skor_duplikasi": s_dup,
            "skor_total": s_total,
            "peluang_duplikasi": peluang,
            "catatan_rekomendasi": recom
        }
        csv_rows.append(row)
        
    headers = [
        "no", "tanggal_riset", "batch_kategori", "keyword_pencarian", "nama_brand",
        "kategori_produk", "niche", "nama_produk", "status_iklan", "tanggal_mulai_iklan",
        "platform_iklan", "copy_utama", "hook_awal", "pain_point", "promise_benefit",
        "target_market", "format_produk", "cta", "link_iklan", "link_landing_page",
        "jenis_funnel", "harga_terlihat", "bonus", "garansi", "bukti_sosial", "urgensi",
        "lead_magnet", "checkout_or_wa", "catatan_funnel", "indikasi_iklan_berulang",
        "skor_demand", "skor_offer", "skor_funnel", "skor_duplikasi", "skor_total",
        "peluang_duplikasi", "catatan_rekomendasi"
    ]
    
    with open("batch_5_speech_delay.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(csv_rows)
        
    print(f"CSV generated with {len(csv_rows)} rows and saved to batch_5_speech_delay.csv")

if __name__ == "__main__":
    from collections import Counter
    main()
