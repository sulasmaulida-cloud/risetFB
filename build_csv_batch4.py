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
    elif "karyakarsa" in text:
        return "Karyakarsa"
    elif "trakteer" in text:
        return "Trakteer"
    elif "gumroad" in text:
        return "Gumroad"
    elif "shopify" in text:
        return "Shopify"
    elif "ratakan" in text:
        return "Ratakan"
    elif "berdu" in text:
        return "Berdu"
    elif "google.com/forms" in text or "forms.gle" in text or "gform" in text:
        return "Google Form"
    elif "wa.me" in text or "api.whatsapp.com" in text or "whatsapp" in text:
        return "WhatsApp"
    elif "shopee" in text:
        return "Shopee"
    else:
        return "Custom Landing Page"

def parse_niche(brand, copy, keyword):
    text = (brand + " " + copy + " " + keyword).lower()
    if "cuan" in text or "bisnis" in text or "milyar" in text or "kaya" in text:
        return "Bisnis & Kewirausahaan"
    elif "gpt" in text or "ai" in text or "prompt" in text:
        return "Kecerdasan Buatan (AI) & Prompting"
    elif "notion" in text or "template" in text:
        return "Template Notion & Desain"
    elif "arsitek" in text or "sipil" in text or "arsitektur" in text:
        return "Template Sipil & Arsitektur"
    elif "skripsi" in text or "riset" in text or "penelitian" in text:
        return "Riset & Skripsi Akademik"
    elif "masak" in text or "kuliner" in text or "makanan" in text:
        return "Kuliner & Resep Masakan"
    elif "bahasa" in text or "english" in text or "inggris" in text:
        return "Bahasa & TOEFL"
    elif "catur" in text or "chess" in text:
        return "Hobi & Olahraga (Catur)"
    else:
        return "Edukasi & Produktivitas Umum"

def parse_product_name(brand, niche, cta_text, page_title):
    if page_title and page_title != "tidak terlihat" and len(page_title) > 5:
        clean_title = page_title.split("|")[0].split("-")[0].strip()
        if len(clean_title) > 3 and clean_title.lower() not in ["facebook", "instagram", "messenger"]:
            return clean_title
            
    if brand != "tidak terlihat":
        return f"Produk {niche} - {brand}"
    return f"Produk {niche}"

def extract_price(copy, page_text):
    text = (copy + " " + page_text)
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
                
    if "gratis" in text.lower() or "free" in text.lower():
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
                    
    if "video" in text or "tutorial" in text:
        found_bonuses.append("Video Tutorial Penggunaan")
    if "update" in text or "lifetime" in text:
        found_bonuses.append("Free Lifetime Updates")
    if "grup" in text or "komunitas" in text:
        found_bonuses.append("Akses Komunitas Belajar")
        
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
        return "Garansi Kepuasan Pelanggan / Lisensi Aman"
    return "tidak terlihat"

def extract_social_proof(copy, page_text):
    text = (copy + " " + page_text).lower()
    if any(k in text for k in ["testimoni", "ulasan", "apa kata mereka", "review", "⭐️⭐️⭐️⭐️⭐️"]):
        return "Tersedia ulasan/testimoni pengguna"
    return "tidak terlihat"

def extract_urgency(copy, page_text):
    text = (copy + " " + page_text).lower()
    urg_list = []
    if "terbatas" in text or "sisa" in text or "slot" in text:
        urg_list.append("Slot Terbatas")
    if "promo" in text or "diskon" in text:
        urg_list.append("Promo Terbatas")
    if "hari ini" in text or "segera" in text:
        urg_list.append("Segera Berakhir")
    if urg_list:
        return ", ".join(list(set(urg_list)))
    return "tidak terlihat"

def extract_lead_magnet(copy, page_text):
    text = (copy + " " + page_text).lower()
    if "gratis" in text or "free" in text:
        if "ebook" in text:
            return "Free Ebook"
        if "template" in text:
            return "Free Basic Template"
    return "tidak terlihat"

def parse_pain_point(niche):
    pains = {
        "Bisnis & Kewirausahaan": "Bingung cara memulai jualan online, tidak memiliki modal besar untuk menyetok barang fisik, takut rugi di awal.",
        "Kecerdasan Buatan (AI) & Prompting": "Kesulitan merangkai prompt ChatGPT yang akurat untuk tugas kantor/marketing, merasa tertinggal oleh tren AI.",
        "Template Notion & Desain": "Tugas kuliah/pekerjaan berserakan di berbagai catatan, lelah menyusun jadwal harian manual, tidak terorganisir.",
        "Template Sipil & Arsitektur": "Menghabiskan waktu berhari-hari menggambar detail struktur bangunan sipil/CAD dari nol untuk pengerjaan proyek klien.",
        "Riset & Skripsi Akademik": "Kesulitan menyusun metodologi skripsi, bingung cara mencari referensi jurnal akademik yang relevan, dikejar deadline dosen pembimbing.",
        "Kuliner & Resep Masakan": "Gagal eksperimen resep kue/masakan di rumah karena takaran resep online tidak pas, bingung memulai bisnis cuan kuliner.",
        "Bahasa & TOEFL": "Kurang percaya diri berkomunikasi bahasa asing, skor TOEFL rendah menghalangi kelulusan kuliah/karir BUMN.",
        "Hobi & Olahraga (Catur)": "Stuck di level catur pemula, sering kalah dalam taktik pembukaan, butuh blueprint grandmaster catur."
    }
    return pains.get(niche, "Kesulitan menguasai keahlian praktis baru, membuang waktu pengerjaan manual, butuh sistem siap pakai.")

def parse_promise_benefit(niche):
    promises = {
        "Bisnis & Kewirausahaan": "Mendapatkan blueprint cara menghasilkan omset jutaan rupiah dari jualan produk digital buatan orang lain (reseller/PLR).",
        "Kecerdasan Buatan (AI) & Prompting": "Menguasai 1000+ prompt AI siap pakai untuk meningkatkan produktivitas kerja kantoran/marketing hingga 10x lipat.",
        "Template Notion & Desain": "Membangun sistem produktivitas workspace Notion terpadu dan estetik untuk mengelola tugas dan hidup Anda.",
        "Template Sipil & Arsitektur": "Menyelesaikan pengerjaan gambar detail teknik sipil/arsitektur CAD 10x lebih cepat dengan bundel template siap pakai.",
        "Riset & Skripsi Akademik": "Menyelesaikan penulisan skripsi/riset secara cepat terstruktur dibantu framework bimbingan mandiri.",
        "Kuliner & Resep Masakan": "Membuat aneka masakan/kue lezat anti-gagal dengan resep takaran pas yang siap dipasarkan menjadi bisnis kuliner.",
        "Bahasa & TOEFL": "Meningkatkan kemampuan berkomunikasi bahasa asing secara percaya diri dan tembus skor TOEFL 500+.",
        "Hobi & Olahraga (Catur)": "Meningkatkan elo rating catur dengan cepat lewat taktik visual pembukaan catur grandmaster."
    }
    return promises.get(niche, "Meningkatkan produktivitas secara signifikan dan menghemat ratusan jam waktu kerja dengan sistem teruji.")

def parse_target_market(niche, copy):
    text = copy.lower()
    markets = []
    if "mahasiswa" in text or "kuliah" in text or "skripsi" in text:
        markets.append("Mahasiswa / Akademisi")
    if "bisnis" in text or "cuan" in text or "reseller" in text:
        markets.append("Pebisnis Online / Reseller / Dropshipper")
    if "arsitek" in text or "sipil" in text or "teknik" in text:
        markets.append("Arsitek / Drafter / Kontraktor Proyek")
    if "karyawan" in text or "kantor" in text:
        markets.append("Karyawan Kantor / Profesional")
        
    if markets:
        return " & ".join(markets)
        
    niche_markets = {
        "Bisnis & Kewirausahaan": "Pencari Side Hustle, Pebisnis Online Pemula, Reseller",
        "Kecerdasan Buatan (AI) & Prompting": "Digital Marketer, Content Creator, Karyawan Kantor",
        "Template Notion & Desain": "Mahasiswa, Freelancer, Pekerja Kreatif",
        "Template Sipil & Arsitektur": "Mahasiswa Teknik Sipil/Arsitektur, Drafter CAD, Kontraktor",
        "Riset & Skripsi Akademik": "Mahasiswa Tingkat Akhir, Peneliti Pemula",
        "Kuliner & Resep Masakan": "Ibu Rumah Tangga, Pengusaha F&B Rintisan",
        "Bahasa & TOEFL": "Pelamar Kerja BUMN, Mahasiswa Akhir",
        "Hobi & Olahraga (Catur)": "Pemain Catur Pemula, Penghobi Olahraga Catur"
    }
    return niche_markets.get(niche, "Umum, Pemula, Karyawan, Pebisnis")

def parse_format_product(copy, title):
    text = (copy + " " + title).lower()
    if "notion" in text:
        return "Template Notion (Workspace / OS)"
    elif "excel" in text or "sheet" in text:
        return "Template Excel / Google Sheets"
    elif "prompt" in text or "gpt" in text:
        return "Prompt Database (Copy-Paste Prompt)"
    elif "course" in text or "kelas" in text or "video" in text:
        return "Video Course / E-Course (Akses Selamanya)"
    elif "ebook" in text or "buku" in text:
        return "Ebook / Panduan PDF (Buku Digital)"
    elif "cad" in text or "dwg" in text:
        return "Template CAD & Model 3D"
    else:
        return "Produk Digital Siap Pakai"

def determine_scores(niche, price, bonus, guarantee, brand_count, funnel):
    if brand_count >= 3:
        skor_demand = 5
    elif brand_count == 2:
        skor_demand = 4
    else:
        if niche in ["Bisnis & Kewirausahaan", "Kecerdasan Buatan (AI) & Prompting", "Template Notion & Desain"]:
            skor_demand = 4
        else:
            skor_demand = 3
            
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
        
    if "Checkout" in funnel:
        skor_funnel = 5
    elif "WhatsApp" in funnel:
        skor_funnel = 4
    else:
        skor_funnel = 3
        
    # Replicating low-ticket templates/ebooks sold via creator stores is extremely easy
    skor_duplikasi = 5
    if niche == "Kecerdasan Buatan (AI) & Prompting":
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

def generate_recommendation(brand, niche, format_prod, price, platform):
    recs = {
        "Bisnis & Kewirausahaan": f"Buat Ebook 'Blueprint Jualan Produk Digital khusus Ibu Rumah Tangga' sekali bayar Rp 99k, luncurkan lewat {platform} dengan checkout otomatis. Fokus ke margin bersih 100%.",
        "Kecerdasan Buatan (AI) & Prompting": f"Buat database '1000+ Prompt ChatGPT khusus Admin Online Shop & CS' (template jawab komplain, tulis deksripsi produk, formula follow-up leads). Jual dengan harga terjangkau lewat {platform}.",
        "Template Notion & Desain": f"Bikin Notion Workspace 'Study OS untuk Mahasiswa Kedokteran/Hukum' dengan visual estetik, tawarkan di storefront {platform} sekali bayar.",
        "Template Sipil & Arsitektur": f"Bundel template arsitektur lokal, buat landing page khusus dan pasang checkout {platform} dengan integrasi Midtrans untuk pembayaran instan.",
        "Riset & Skripsi Akademik": f"Buat panduan Ebook/Notion 'Skripsi Starter Pack khusus Jurusan Bisnis/Manajemen'. Promosikan lewat medsos, closing otomatis via {platform}.",
        "Kuliner & Resep Masakan": f"Ebook resep kuliner siap jual dengan takaran pas, pasang checkout {platform} dengan e-wallet (OVO/Dana) untuk konversi instan."
    }
    return recs.get(niche, f"Buat versi niche produk {niche} menggunakan lisensi PLR/MRR, luncurkan lewat platform storefront {platform} untuk closing otomatis.")

def main():
    with open("processed_ads_batch4.json", "r", encoding="utf-8") as f:
        ads = json.load(f)
        
    with open("scraped_pages_batch4.json", "r", encoding="utf-8") as f:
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
        
        # Platform detection
        platform = detect_platform(cta_link, page_text)
        
        # Funnel name recording as requested
        funnel_base = "Landing Page"
        if "wa.me" in cta_link or "api.whatsapp.com" in cta_link or "whatsapp" in cta_link:
            funnel_base = "WhatsApp"
            
        # Determine checkouts/WA from page links
        checkout_or_wa = "tidak terlihat"
        if funnel_base == "WhatsApp":
            checkout_or_wa = cta_link
        else:
            for l in page_links:
                href = l.get("href", "")
                if not href:
                    continue
                if "wa.me" in href or "api.whatsapp.com" in href or "whatsapp" in href:
                    checkout_or_wa = href
                    break
                elif any(x in href.lower() for x in ["checkout", "pay", "midtrans", "shopee", "order", "lynk.id", "orderhero"]):
                    checkout_or_wa = href
                    
        if checkout_or_wa == "tidak terlihat" and cta_link and cta_link != "tidak terlihat":
            checkout_or_wa = cta_link
            
        checkout_platform = detect_platform(checkout_or_wa, "")
        
        # jenis_funnel recording platform name
        jenis_funnel = f"{funnel_base} ({platform}) > Checkout ({checkout_platform})" if funnel_base != "WhatsApp" else "Direct WhatsApp Chat"
        
        price = extract_price(copy, page_text)
        bonus = extract_bonuses(copy, page_text)
        guarantee = extract_guarantee(copy, page_text)
        proof = extract_social_proof(copy, page_text)
        urgency = extract_urgency(copy, page_text)
        lead_magnet = extract_lead_magnet(copy, page_text)
        
        # catatan_funnel recording platform name
        catatan_funnel = f"Iklan FB/IG > Landing Page ({platform}) > Formulir Checkout Otomatis ({checkout_platform})" if funnel_base != "WhatsApp" else f"Iklan FB/IG > Direct Chat WhatsApp (Closing manual via CS)"
        
        indikasi = "ya" if brand_counts.get(brand, 1) > 1 else "tidak"
        
        s_demand, s_offer, s_funnel, s_dup, s_total, peluang = determine_scores(
            niche, price, bonus, guarantee, brand_counts.get(brand, 1), jenis_funnel
        )
        
        recom = generate_recommendation(brand, niche, format_prod, price, platform)
        
        row = {
            "no": idx + 1,
            "tanggal_riset": datetime.now().strftime("%Y-%m-%d"),
            "batch_kategori": "Batch 4: Platform & Funnel Providers",
            "keyword_pencarian": kw,
            "nama_brand": brand,
            "kategori_produk": "Platform-based Digital Product",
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
            "jenis_funnel": jenis_funnel,
            "harga_terlihat": price,
            "bonus": bonus,
            "garansi": guarantee,
            "bukti_sosial": proof,
            "urgensi": urgency,
            "lead_magnet": lead_magnet,
            "checkout_or_wa": checkout_or_wa,
            "catatan_funnel": catatan_funnel,
            "indikasi_iklan_berulang": scarcity_status(brand_counts.get(brand, 1)),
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
    
    with open("batch_4_platform_funnels.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(csv_rows)
        
    print(f"CSV generated with {len(csv_rows)} rows and saved to batch_4_platform_funnels.csv")

def scarcity_status(count):
    return "ya" if count > 1 else "tidak"

if __name__ == "__main__":
    main()
