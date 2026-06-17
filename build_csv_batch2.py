import json
import csv
import re
from datetime import datetime

def parse_niche(brand, copy, keyword):
    text = (brand + " " + copy + " " + keyword).lower()
    if "tax" in text or "pph" in text or "akuntansi" in text or "finance" in text:
        return "Keuangan & Perpajakan"
    elif "deep learning" in text or "ai" in text or "rag" in text or "developer" in text or "confluent" in text or "splunk" in text:
        return "AI & Teknologi Developer"
    elif "speech delay" in text or "parenting" in text or "anak" in text or "tumbuh kembang" in text:
        return "Parenting & Anak"
    elif "business" in text or "bisnis" in text or "sales" in text or "startup" in text:
        return "Bisnis & Manajemen"
    elif "ngaji" in text or "quran" in text or "arabic" in text or "sholat" in text:
        return "Spiritual & Agama"
    elif "piano" in text or "musik" in text or "lagu" in text:
        return "Seni & Musik"
    elif "diet" in text or "fit" in text or "olahraga" in text or "sehat" in text:
        return "Kesehatan & Kebugaran"
    elif "sop" in text or "master" in text or "template" in text:
        return "Template SOP & Produktivitas"
    elif "copywriting" in text or "iklan" in text or "marketing" in text:
        return "Pemasaran & Copywriting"
    else:
        return "Umum"

def parse_product_name(brand, niche, cta_text, page_title):
    if page_title and page_title != "tidak terlihat" and len(page_title) > 5:
        clean_title = page_title.split("|")[0].split("-")[0].strip()
        if len(clean_title) > 3 and clean_title.lower() not in ["facebook", "instagram", "messenger"]:
            return clean_title
            
    if brand != "tidak terlihat":
        return f"Ebook {niche} - {brand}"
    return f"Ebook {niche}"

def extract_price(copy, page_text):
    text = (copy + " " + page_text)
    # Search for patterns like Rp 99.000, Rp. 299.000, 99 ribu, 99rb, IDR 49k
    price_pattern = r'(?:rp\.?\s*|idr\s*|seharga\s*)(\d{1,3}(?:\.\d{3})+|\d{2,3}\s*(?:ribu|rb|k))'
    matches = re.findall(price_pattern, text, re.IGNORECASE)
    if matches:
        return f"Rp {matches[0].strip()}"
        
    num_matches = re.findall(r'(\d{2,3}\s*ribu|\d{1,3}\.\d{3})', text)
    if num_matches:
        for num in num_matches:
            pos = text.find(num)
            surrounding = text[max(0, pos-40):min(len(text), pos+40)].lower()
            if any(k in surrounding for k in ["rp", "harga", "bayar", "promo", "only", "cuma", "investasi"]):
                return f"Rp {num}"
                
    if "gratis" in text.lower() or "free" in text.lower() or "download free" in text.lower():
        # Double check if it's really free or just a hook
        if "gratis" in copy.lower() and not "rp" in copy.lower():
            return "Rp 0 (Gratis / Lead Magnet)"
            
    return "tidak terlihat"

def extract_bonuses(copy, page_text):
    text = (copy + " " + page_text).lower()
    found_bonuses = []
    
    if "bonus" in text:
        lines = text.split("\n")
        for line in lines:
            if "bonus" in line:
                cleaned_line = line.replace("★", "").replace("-", "").strip()
                if len(cleaned_line) > 10 and len(cleaned_line) < 100:
                    found_bonuses.append(cleaned_line)
                    
    if "template" in text:
        found_bonuses.append("Template Sheet/Notion")
    if "video" in text or "audio" in text:
        found_bonuses.append("Video/Audio Companion")
    if "grup" in text or "group" in text:
        found_bonuses.append("Akses Grup Komunitas")
        
    if found_bonuses:
        return ", ".join(list(set(found_bonuses)))
    return "tidak terlihat"

def extract_guarantee(copy, page_text):
    text = (copy + " " + page_text).lower()
    if "garansi" in text or "refund" in text or "kembali uang" in text:
        sentences = re.split(r'[.!?\n]', text)
        for s in sentences:
            if any(k in s for k in ["garansi", "refund", "kembali uang"]):
                cleaned = s.strip()
                if len(cleaned) > 15 and len(cleaned) < 120:
                    return cleaned.capitalize()
        return "Garansi Kepuasan / Refund"
    return "tidak terlihat"

def extract_social_proof(copy, page_text):
    text = (copy + " " + page_text).lower()
    if any(k in text for k in ["testimoni", "ulasan", "apa kata mereka", "review", "⭐️⭐️⭐️⭐️⭐️"]):
        return "Tersedia bukti testimoni pembaca"
    return "tidak terlihat"

def extract_urgency(copy, page_text):
    text = (copy + " " + page_text).lower()
    urg_list = []
    if "terbatas" in text or "sisa" in text or "slot" in text:
        urg_list.append("Slot Terbatas")
    if "promo" in text or "diskon" in text:
        urg_list.append("Diskon Promo")
    if "hari ini" in text or "segera" in text:
        urg_list.append("Batas Waktu Segera Berakhir")
    if urg_list:
        return ", ".join(list(set(urg_list)))
    return "tidak terlihat"

def extract_lead_magnet(copy, page_text):
    text = (copy + " " + page_text).lower()
    if "gratis" in text or "free" in text or "lead magnet" in text:
        if "download gratis" in text or "ebook gratis" in text or "free ebook" in text:
            return "Free Ebook PDF"
        if "cheat sheet" in text or "panduan singkat" in text:
            return "Free Cheat Sheet"
        if "template gratis" in text or "free template" in text:
            return "Free Template"
    return "tidak terlihat"

def parse_pain_point(niche):
    pains = {
        "Keuangan & Perpajakan": "Sulit memahami regulasi pajak PPh Badan/PPh 21 yang rumit, takut didenda kantor pajak karena salah lapor, biaya konsultan pajak mahal.",
        "AI & Teknologi Developer": "Sulit memahami implementasi RAG (Retrieval-Augmented Generation) dan arsitektur AI modern secara praktis, tutorial online terlalu teoritis.",
        "Parenting & Anak": "Khawatir anak mengalami keterlambatan bicara (speech delay), bingung stimulasi harian yang tepat, biaya terapi tumbuh kembang mahal.",
        "Bisnis & Manajemen": "Sulit memahami cara mengelola organisasi/tim kerja, omset penjualan stuck, tidak punya strategi sales yang terukur.",
        "Spiritual & Agama": "Sulit konsisten belajar membaca Quran karena kesibukan harian, tidak tahu tata cara mengajar mengaji anak yang menyenangkan.",
        "Seni & Musik": "Ingin bisa bermain piano secara instan tapi bosan dengan materi teori not balok klasik yang membosankan.",
        "Kesehatan & Kebugaran": "Mencari panduan diet/fit yang aman dan praktis dijalankan di tengah kesibukan kantor, takut berat badan naik kembali (yoyo diet).",
        "Template SOP & Produktivitas": "Operasional bisnis online berantakan karena tidak memiliki SOP (Standard Operating Procedure) tertulis, lelah melatih karyawan berulang-ulang.",
        "Pemasaran & Copywriting": "Biaya iklan FB/TikTok Ads boncos karena copywriting kurang menarik, leads yang masuk tidak berkualitas."
    }
    return pains.get(niche, "Kesulitan menguasai keterampilan praktis secara terarah, keterbatasan waktu membaca buku tebal, menginginkan panduan siap pakai.")

def parse_promise_benefit(niche):
    promises = {
        "Keuangan & Perpajakan": "Menguasai perhitungan PPh Badan & PPh 21 dari nol, lengkap dengan template excel laporan siap pakai untuk menghindari denda pajak.",
        "AI & Teknologi Developer": "Panduan praktis langkah-demi-langkah (RAG & Event-Driven AI) untuk membangun aplikasi AI enterprise siap produksi.",
        "Parenting & Anak": "Panduan stimulasi mandiri di rumah untuk mengatasi speech delay pada anak secara efektif dalam 30 hari.",
        "Bisnis & Manajemen": "Kuasai taktik penjualan dan manajemen organisasi modern dari brand-brand top dunia lewat visual infografis taktis.",
        "Spiritual & Agama": "Bisa membaca Quran dengan lancar dan tartil lewat program pendampingan harian yang fleksibel.",
        "Seni & Musik": "Bisa memainkan lagu favorit di piano dalam 10 hari dengan metode chord flow yang instan dan praktis.",
        "Kesehatan & Kebugaran": "Panduan menurunkan berat badan secara sehat tanpa menyiksa diri, lengkap dengan meal plan harian.",
        "Template SOP & Produktivitas": "Bangun operasional bisnis autopilot dengan 50+ template SOP master siap pakai untuk berbagai industri.",
        "Pemasaran & Copywriting": "Buku copywriting taktis berisi 365 template headlines dan copy siap pakai yang terbukti menaikkan penjualan."
    }
    return promises.get(niche, "Mendapatkan keahlian praktis secara instan melalui panduan PDF terstruktur, ringkas, dan studi kasus siap pakai.")

def parse_target_market(niche, copy):
    text = copy.lower()
    markets = []
    if "anak" in text or "orang tua" in text or "speech" in text:
        markets.append("Orang Tua / Ibu Rumah Tangga")
    if "bisnis" in text or "owner" in text or "founder" in text:
        markets.append("Pemilik Bisnis / Pengusaha UMKM / Startup Founder")
    if "karyawan" in text or "staf" in text or "kantor" in text:
        markets.append("Karyawan Kantor / Profesional")
    if "developer" in text or "programmer" in text or "engineer" in text:
        markets.append("Software Developer / Engineer / IT Professional")
        
    if markets:
        return " & ".join(markets)
        
    niche_markets = {
        "Keuangan & Perpajakan": "Staff Keuangan, Accounting, Pemilik UMKM, Konsultan Pajak Pemula",
        "AI & Teknologi Developer": "Software Engineer, AI Developer, Tech Architect, Mahasiswa Ilmu Komputer",
        "Parenting & Anak": "Ibu Muda, Orang Tua yang memiliki Balita/Anak Usia Dini",
        "Bisnis & Manajemen": "Business Owner, Manajer Tim, Startup Leader, Freelancer",
        "Spiritual & Agama": "Umum, Muslim yang ingin memperdalam bacaan Quran/Agama",
        "Seni & Musik": "Hobiis Musik, Pemula Piano, Orang Tua Anak",
        "Kesehatan & Kebugaran": "Pekerja Kantoran, Orang Tua, Umum yang ingin Diet Sehat",
        "Template SOP & Produktivitas": "Pemilik Online Shop, Founder Startup, Manajer Operasional",
        "Pemasaran & Copywriting": "Digital Marketer, Pebisnis Online, Content Writer, Admin Media Sosial"
    }
    return niche_markets.get(niche, "Umum, Pemula, Profesional, Pebisnis")

def parse_format_product(copy, title):
    text = (copy + " " + title).lower()
    if "sop" in text or "template" in text:
        return "Ebook & Template SOP Pack (PDF + Excel/Word)"
    elif "bundle" in text or "paket" in text:
        return "Ebook Bundle (Kumpulan PDF)"
    elif "gratis" in text or "free" in text:
        return "Ebook PDF (Lead Magnet / Free Download)"
    else:
        return "Ebook / Panduan PDF (Buku Digital)"

def parse_funnel_type(url, page_text, cta_text):
    if not url or url == "tidak terlihat":
        return "Iklan > WhatsApp"
    if "wa.me" in url or "api.whatsapp.com" in url or "whatsapp" in url:
        return "Iklan > WhatsApp"
    
    text = page_text.lower()
    has_wa_btn = "whatsapp" in text or "wa.me" in text or "api.whatsapp.com" in text or "hubungi kami" in text
    has_checkout_btn = "checkout" in text or "beli sekarang" in text or "daftar sekarang" in text or "unduh sekarang" in text or "download now" in text or "pembayaran" in text or "shopee" in url
    
    if "confluent" in url or "splunk" in url or "veeam" in url:
        return "Landing Page > Lead Form"
        
    if has_wa_btn and has_checkout_btn:
        return "Landing Page > Checkout / WhatsApp"
    elif has_checkout_btn:
        return "Landing Page > Checkout"
    elif has_wa_btn:
        return "Landing Page > WhatsApp"
    else:
        return "Landing Page"

def determine_scores(niche, price, bonus, guarantee, brand_count, funnel):
    # Score Demand (1-5)
    if brand_count >= 3:
        skor_demand = 5
    elif brand_count == 2:
        skor_demand = 4
    else:
        if niche in ["Bisnis & Manajemen", "Keuangan & Perpajakan", "Parenting & Anak", "Template SOP & Produktivitas"]:
            skor_demand = 4
        else:
            skor_demand = 3
            
    # Score Offer (1-5)
    skor_offer = 2
    if price != "tidak terlihat":
        skor_offer += 1
    if bonus != "tidak terlihat" and bonus != "":
        skor_offer += 1
    if guarantee != "tidak terlihat" and guarantee != "":
        skor_offer += 1
    skor_offer = min(5, skor_offer)
    if skor_offer < 2:
        skor_offer = 2
        
    # Score Funnel (1-5)
    if "Landing Page > Checkout" in funnel or "Landing Page > Checkout / WhatsApp" in funnel:
        skor_funnel = 5
    elif "Landing Page > Lead Form" in funnel:
        skor_funnel = 4 # Corporate B2B funnel
    elif "Landing Page > WhatsApp" in funnel:
        skor_funnel = 4
    elif "Landing Page" in funnel:
        skor_funnel = 3
    else:
        skor_funnel = 2 # Simple WhatsApp CTA
        
    # Score Duplikasi (1-5)
    # Ebooks are very easy to write/compile/design with Canva compared to interactive video courses (5 out of 5)
    # Harder B2B tech whitepapers (Confluent/Splunk) are 2-3
    if niche in ["AI & Teknologi Developer"]:
        skor_duplikasi = 2
    elif niche in ["Bisnis & Manajemen", "Keuangan & Perpajakan", "Template SOP & Produktivitas", "Parenting & Anak"]:
        skor_duplikasi = 4
    else:
        skor_duplikasi = 5
        
    skor_total = skor_demand + skor_offer + skor_funnel + skor_duplikasi
    
    if skor_total >= 17:
        peluang = "Sangat potensial"
    elif skor_total >= 13:
        peluang = "Potensial"
    elif skor_total >= 9:
        peluang = "Perlu validasi tambahan"
    elif skor_total >= 5:
        peluang = "Lemah"
    else:
        peluang = "Abaikan"
        
    return skor_demand, skor_offer, skor_funnel, skor_duplikasi, skor_total, peluang

def generate_recommendation(brand, niche, format_prod, price):
    recs = {
        "Keuangan & Perpajakan": "Buat Ebook 'Perpajakan praktis khusus Kreator Konten / Influencer' lengkap dengan template Excel rekap pendapatan bulanan dan perhitungan PPh 21 mandiri. Sangat relevan karena banyak kreator bingung lapor pajak.",
        "AI & Teknologi Developer": "Tulis Ebook panduan ringkas 'AI Tools & Automation untuk Pekerja Kreatif' (cara pakai ChatGPT, Midjourney, Make.com secara maksimal). Jauh lebih mudah diproduksi daripada RAG Developer Guide.",
        "Parenting & Anak": "Buat Ebook 'Panduan Nutrisi & Stimulasi Bicara Balita' (niche speech delay) lengkap dengan tracker tumbuh kembang PDF yang bisa dicetak orang tua. Harga Rp 49k-99k sekali bayar.",
        "Bisnis & Manajemen": "Positioning Ebook 'Visual Case Studies Bisnis: Belajar dari 20 Kegagalan Startup Indonesia' menggunakan diagram infografis minimalis yang eye-catching di Instagram. Bundle dengan lembar kerja analisis swot.",
        "Spiritual & Agama": "Buat 'Ebook Jurnal Doa & Syukur Harian' (365 Days) berformat PDF interaktif (bisa diisi langsung di handphone/tablet) lengkap dengan video bimbingan pendek.",
        "Seni & Musik": "Positioning Ebook 'Panduan Main Piano Lagu Pop Hits dalam 7 Hari khusus Pemula Tanpa Not Balok' dengan bonus video play-along.",
        "Kesehatan & Kebugaran": "Ebook 'Meal Prep Diet Sehat Kantoran budget 25 Ribu per hari' lengkap dengan panduan belanja ke pasar tradisional.",
        "Template SOP & Produktivitas": "Tawarkan Ebook 'SOP Master Toko Online Shopee/TikTok Shop' untuk mempermudah owner melatih admin CS dan staf gudang pengemasan barang.",
        "Pemasaran & Copywriting": "Buat Ebook '100 Contoh Formula Headline Iklan FB/IG Ads yang Terbukti Menghasilkan Penjualan' khusus niche kosmetik/fashion lokal."
    }
    return recs.get(niche, f"Buat Ebook praktis spesifik bertema {niche} untuk menyelesaikan satu masalah mikro pembeli, dengan bonus template/lembar kerja interaktif.")

def main():
    with open("processed_ads_batch2.json", "r", encoding="utf-8") as f:
        ads = json.load(f)
        
    with open("scraped_pages_batch2.json", "r", encoding="utf-8") as f:
        pages = json.load(f)
        
    brand_counts = {}
    for ad in ads:
        brand = ad["brand"]
        brand_counts[brand] = brand_counts.get(brand, 0) + 1
        
    csv_rows = []
    
    for idx, ad in enumerate(ads):
        kw = ad["keyword"]
        brand = ad["brand"]
        cta_link = ad["cta_link"]
        copy = ad["copy_utama"]
        lib_id = ad["lib_id"]
        
        page_title = "tidak terlihat"
        page_text = ""
        page_links = []
        if cta_link in pages and pages[cta_link]["status"] == "success":
            p_data = pages[cta_link]
            page_title = p_data.get("title", "tidak terlihat")
            page_text = p_data.get("body_text", "")
            page_links = p_data.get("links", [])
            
        niche = parse_niche(brand, copy, kw)
        prod_name = parse_product_name(brand, niche, ad["cta_text"], page_title)
        
        pain_point = parse_pain_point(niche)
        promise = parse_promise_benefit(niche)
        target_mkt = parse_target_market(niche, copy)
        format_prod = parse_format_product(copy, prod_name)
        
        funnel = parse_funnel_type(cta_link, page_text, ad["cta_text"])
        
        price = extract_price(copy, page_text)
        bonus = extract_bonuses(copy, page_text)
        guarantee = extract_guarantee(copy, page_text)
        proof = extract_social_proof(copy, page_text)
        urgency = extract_urgency(copy, page_text)
        lead_magnet = extract_lead_magnet(copy, page_text)
        
        checkout_or_wa = "tidak terlihat"
        if "wa.me" in cta_link or "api.whatsapp.com" in cta_link:
            checkout_or_wa = cta_link
        else:
            for l in page_links:
                href = l.get("href", "")
                if not href:
                    continue
                if "wa.me" in href or "api.whatsapp.com" in href or "whatsapp" in href:
                    checkout_or_wa = href
                    break
                elif any(x in href.lower() for x in ["checkout", "pay", "midtrans", "shopee", "order"]):
                    checkout_or_wa = href
                    
        if checkout_or_wa == "tidak terlihat" and cta_link and cta_link != "tidak terlihat":
            checkout_or_wa = cta_link
            
        # Catatan funnel
        if "Landing Page > Checkout" in funnel:
            catatan_funnel = "Iklan FB > Landing Page Ebook > Form Checkout (Pembayaran instan e-wallet/VA & download PDF otomatis)"
        elif "Landing Page > Lead Form" in funnel:
            catatan_funnel = "Iklan FB > Landing Page B2B > Pengisian Form Data Perusahaan > Unduh Ebook/Whitepaper Gratis"
        elif "Landing Page > WhatsApp" in funnel:
            catatan_funnel = "Iklan FB > Landing Page Ebook > Tombol Chat WA (Closing pembelian oleh CS)"
        elif "WhatsApp" in funnel:
            catatan_funnel = "Iklan FB > Direct WhatsApp Chat (Closing pembelian langsung via chat)"
        else:
            catatan_funnel = "Iklan FB > Landing Page Informasi / App Store"
            
        indikasi = "ya" if brand_counts.get(brand, 1) > 1 else "tidak"
        
        s_demand, s_offer, s_funnel, s_dup, s_total, peluang = determine_scores(
            niche, price, bonus, guarantee, brand_counts.get(brand, 1), funnel
        )
        
        recom = generate_recommendation(brand, niche, format_prod, price)
        
        row = {
            "no": idx + 1,
            "tanggal_riset": datetime.now().strftime("%Y-%m-%d"),
            "batch_kategori": "Batch 2: Ebook / Panduan PDF",
            "keyword_pencarian": kw,
            "nama_brand": brand,
            "kategori_produk": "Ebook / Panduan PDF",
            "niche": niche,
            "nama_produk": prod_name,
            "status_iklan": "Active",
            "tanggal_mulai_iklan": ad["start_date"],
            "platform_iklan": ad["platforms"],
            "copy_utama": copy,
            "hook_awal": copy.split("\n")[0] if copy else "tidak terlihat",
            "pain_point": pain_point,
            "promise_benefit": promise,
            "target_market": target_mkt,
            "format_produk": format_prod,
            "cta": ad["cta_text"],
            "link_iklan": ad["detail_link"],
            "link_landing_page": cta_link,
            "jenis_funnel": funnel,
            "harga_terlihat": price,
            "bonus": bonus,
            "garansi": guarantee,
            "bukti_sosial": proof,
            "urgensi": urgency,
            "lead_magnet": lead_magnet,
            "checkout_or_wa": checkout_or_wa,
            "catatan_funnel": catatan_funnel,
            "indikasi_iklan_berulang": indikasi,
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
    
    with open("batch_2_ebook_panduan_pdf.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(csv_rows)
        
    print(f"CSV generated with {len(csv_rows)} rows and saved to batch_2_ebook_panduan_pdf.csv")

if __name__ == "__main__":
    main()
