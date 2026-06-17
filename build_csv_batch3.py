import json
import csv
import re
from datetime import datetime

def parse_niche(brand, copy, keyword):
    text = (brand + " " + copy + " " + keyword).lower()
    if "excel" in text or "spreadsheet" in text or "sheet" in text or "laporan keuangan" in text:
        return "Template Excel/Google Sheets"
    elif "notion" in text or "organizer" in text or "planner" in text:
        return "Template Notion"
    elif "canva" in text or "instagram" in text or "desain" in text or "feed" in text:
        return "Template Canva & Sosmed"
    elif "ppt" in text or "powerpoint" in text or "slide" in text or "pitch deck" in text:
        return "Template PPT & Presentation"
    elif "arsitek" in text or "sipil" in text or "cad" in text or "sketchup" in text or "arsitektur" in text:
        return "Template Arsitektur & Sipil"
    elif "website" in text or "elementor" in text or "wordpress" in text or "landing page" in text:
        return "Template Landing Page/Web"
    elif "capcut" in text or "video" in text or "reels" in text:
        return "Template Video/CapCut"
    elif "plr" in text or "mrr" in text or "resell" in text:
        return "Template PLR/MRR Rights"
    else:
        return "Template Umum"

def parse_product_name(brand, niche, cta_text, page_title):
    if page_title and page_title != "tidak terlihat" and len(page_title) > 5:
        clean_title = page_title.split("|")[0].split("-")[0].strip()
        if len(clean_title) > 3 and clean_title.lower() not in ["facebook", "instagram", "messenger"]:
            return clean_title
            
    if brand != "tidak terlihat":
        return f"Template {niche} - {brand}"
    return f"Template {niche}"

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
        found_bonuses.append("Video Panduan Penggunaan")
    if "grup" in text or "update" in text or "lifetime" in text:
        found_bonuses.append("Free Lifetime Updates")
    if "ebook" in text:
        found_bonuses.append("Ebook Panduan Pelengkap")
        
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
        return "Garansi Akses Selamanya / Lisensi"
    return "tidak terlihat"

def extract_social_proof(copy, page_text):
    text = (copy + " " + page_text).lower()
    if any(k in text for k in ["testimoni", "ulasan", "apa kata mereka", "review", "⭐️⭐️⭐️⭐️⭐️"]):
        return "Tersedia review pembeli / rating bintang 5"
    return "tidak terlihat"

def extract_urgency(copy, page_text):
    text = (copy + " " + page_text).lower()
    urg_list = []
    if "terbatas" in text or "sisa" in text or "slot" in text:
        urg_list.append("Penawaran Terbatas")
    if "promo" in text or "diskon" in text:
        urg_list.append("Harga Promo")
    if "hari ini" in text or "segera" in text:
        urg_list.append("Promo Berakhir Segera")
    if urg_list:
        return ", ".join(list(set(urg_list)))
    return "tidak terlihat"

def extract_lead_magnet(copy, page_text):
    text = (copy + " " + page_text).lower()
    if "gratis" in text or "free" in text:
        if "template gratis" in text or "free template" in text:
            return "Free Basic Template"
        if "ebook gratis" in text or "free ebook" in text:
            return "Free Ebook Guide"
    return "tidak terlihat"

def parse_pain_point(niche):
    pains = {
        "Template Excel/Google Sheets": "Lelah membuat laporan keuangan/pembukuan UMKM secara manual dari nol, tidak tahu rumus Excel yang rumit, pencatatan kas acak-acakan.",
        "Template Notion": "Merasa tidak terorganisir, tugas kuliah/kerja berserakan, kesulitan menyusun jadwal belajar atau checklist harian dalam satu tempat terpadu.",
        "Template Canva & Sosmed": "Kesulitan mendesain konten Instagram promosi karena tidak punya basic desain grafis, menghabiskan waktu berjam-jam untuk satu postingan.",
        "Template PPT & Presentation": "Desain slide presentasi/pitch deck membosankan (plain text) dan kurang memikat investor/klien, dikejar deadline tugas.",
        "Template Arsitektur & Sipil": "Menghabiskan waktu berhari-hari menggambar detail arsitektur CAD/Sketchup dari nol, butuh standard drawing yang cepat dan akurat.",
        "Template Landing Page/Web": "Biaya jasa sewa web developer mahal, tidak bisa coding HTML/CSS untuk membuat landing page penjualan yang profesional.",
        "Template Video/CapCut": "Kesulitan mengedit video Reels/TikTok agar estetik dan viral karena gaptek software editing profesional seperti Premiere.",
        "Template PLR/MRR Rights": "Ingin punya produk digital sendiri untuk dijual kembali tetapi tidak punya waktu atau keahlian untuk membuatnya dari awal."
    }
    return pains.get(niche, "Membuang banyak waktu membuat format dokumen/desain secara manual dari nol, kurangnya keahlian desain atau teknis.")

def parse_promise_benefit(niche):
    promises = {
        "Template Excel/Google Sheets": "Merapikan pembukuan dan kas keuangan bisnis secara instan dalam 5 menit hanya dengan input data sederhana.",
        "Template Notion": "Membangun sistem produktivitas terpadu (Notion Planner/Study Tracker) untuk mengorganisir seluruh hidup Anda secara estetik.",
        "Template Canva & Sosmed": "Membuat 100+ feed Instagram profesional siap pakai dalam 10 menit dengan drag-and-drop Canva tanpa basic desain.",
        "Template PPT & Presentation": "Menyusun presentasi/pitch deck modern dan memukau dalam waktu singkat dengan ribuan slide infografis siap edit.",
        "Template Arsitektur & Sipil": "Selesaikan gambar detail arsitektur 10x lebih cepat dengan 5000+ template CAD, block pintu, dan model Sketchup siap pakai.",
        "Template Landing Page/Web": "Bikin landing page konversi tinggi dengan drag-and-drop elementor/wordpress dalam waktu 15 menit tanpa coding.",
        "Template Video/CapCut": "Membuat konten video tiktok/reels estetik secara instan menggunakan template transisi siap isi klip.",
        "Template PLR/MRR Rights": "Dapatkan akses reseller penuh untuk menjual kembali ribuan produk digital berlisensi PLR dan kantongi 100% keuntungan bersih."
    }
    return promises.get(niche, "Menghemat ratusan jam waktu kerja dengan template siap pakai yang teruji, estetis, dan mudah dimodifikasi.")

def parse_target_market(niche, copy):
    text = copy.lower()
    markets = []
    if "mahasiswa" in text or "sekolah" in text or "belajar" in text:
        markets.append("Pelajar / Mahasiswa")
    if "bisnis" in text or "umkm" in text or "toko" in text:
        markets.append("Pemilik UMKM / Online Shop Owner")
    if "kreator" in text or "creator" in text or "freelancer" in text:
        markets.append("Content Creator / Freelancer / Designer")
    if "arsitek" in text or "sipil" in text or "draft" in text:
        markets.append("Arsitek / Civil Engineer / Drafter")
        
    if markets:
        return " & ".join(markets)
        
    niche_markets = {
        "Template Excel/Google Sheets": "Pemilik UMKM, Admin Online Shop, Karyawan Keuangan",
        "Template Notion": "Mahasiswa, Freelancer, Pekerja Kreatif yang ingin terorganisir",
        "Template Canva & Sosmed": "Social Media Manager, Pemilik Online Shop, Content Creator Pemula",
        "Template PPT & Presentation": "Mahasiswa, Sales Executive, Startup Founder",
        "Template Arsitektur & Sipil": "Mahasiswa Arsitektur/Sipil, Drafter, Kontraktor Proyek",
        "Template Landing Page/Web": "Pebisnis Online, Affiliate Marketer, Web Designer Pemula",
        "Template Video/CapCut": "Medsos Enthusiast, Content Creator TikTok/Instagram",
        "Template PLR/MRR Rights": "Pencari Side Hustle, Reseller Produk Digital"
    }
    return niche_markets.get(niche, "Umum, Pebisnis Online, Profesional, Kreator")

def parse_format_product(copy, title):
    text = (copy + " " + title).lower()
    if "notion" in text:
        return "Template Notion (Workspace / Planner)"
    elif "excel" in text or "sheet" in text:
        return "Template Excel / Google Sheets"
    elif "canva" in text:
        return "Template Canva (Drag-and-Drop Link)"
    elif "ppt" in text or "slide" in text:
        return "Template PowerPoint (.pptx)"
    elif "cad" in text or "dwg" in text:
        return "Template CAD (.dwg) & Sketchup (.skp)"
    elif "wordpress" in text or "elementor" in text:
        return "Template Elementor Landing Page (.json)"
    elif "plr" in text or "mrr" in text:
        return "Template PLR/MRR Rights Bundle"
    else:
        return "Template Digital Siap Pakai"

def parse_funnel_type(url, page_text, cta_text):
    if not url or url == "tidak terlihat":
        return "Iklan > WhatsApp"
    if "wa.me" in url or "api.whatsapp.com" in url or "whatsapp" in url:
        return "Iklan > WhatsApp"
        
    text = page_text.lower()
    has_wa_btn = "whatsapp" in text or "wa.me" in text or "api.whatsapp.com" in text or "hubungi" in text
    has_checkout_btn = "checkout" in text or "beli" in text or "daftar" in text or "unduh" in text or "pembayaran" in text or "order" in text or "lynk.id" in url or "orderhero" in url
    
    if has_wa_btn and has_checkout_btn:
        return "Landing Page > Checkout / WhatsApp"
    elif has_checkout_btn:
        return "Landing Page > Checkout"
    elif has_wa_btn:
        return "Landing Page > WhatsApp"
    else:
        return "Landing Page"

def determine_scores(niche, price, bonus, guarantee, brand_count, funnel):
    if brand_count >= 3:
        skor_demand = 5
    elif brand_count == 2:
        skor_demand = 4
    else:
        if niche in ["Template Excel/Google Sheets", "Template Notion", "Template Canva & Sosmed", "Template Arsitektur & Sipil"]:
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
        
    if "Landing Page > Checkout" in funnel or "Landing Page > Checkout / WhatsApp" in funnel:
        skor_funnel = 5
    elif "Landing Page > WhatsApp" in funnel:
        skor_funnel = 4
    elif "Landing Page" in funnel:
        skor_funnel = 3
    else:
        skor_funnel = 2
        
    # Templates have the absolute highest score for replication (5 out of 5)
    # because they have zero inventory and are very easy to build ethically (Canva/Excel/Notion)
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
        "Template Excel/Google Sheets": "Buat 'Template Excel Laporan Pajak dan Payroll UMKM' sekali bayar Rp 99k. Gabungkan dengan file panduan penginputan. Ini memecahkan masalah besar operasional bisnis.",
        "Template Notion": "Bikin Notion Template bertema 'Notion Creator OS' khusus Content Creator Pemula (tampung ide, jadwal upload, naskah script, dan rate card). Berikan desain visual estetik bergenre dark-mode.",
        "Template Canva & Sosmed": "Positioning '100+ Template Canva khusus Desain Feed Instagram Agen Properti' (desain layout listing rumah, testimoni pembeli, tips KPR). Sangat laku karena agen butuh branding instan.",
        "Template PPT & Presentation": "Bikin template 'Pitch Deck Startup Minimalis & Profesional' yang siap diedit di PowerPoint, fokus pada slide infografis proyeksi keuangan.",
        "Template Arsitektur & Sipil": "Buat bundel 'Template Detail Arsitektur Pagar & Taman Minimalis (CAD + Sketchup)' sekali bayar. Target drafter proyek agar menghemat waktu gambar.",
        "Template Landing Page/Web": "Buat bundel 'Template Elementor Landing Page khusus Jasa Lokal (Salon, Bengkel, Aqiqah)' siap impor. Tawarkan diskon promo Rp 149k.",
        "Template Video/CapCut": "Tawarkan Ebook panduan transisi viral + list sound trend TikTok terupdate harian untuk bisnis kuliner.",
        "Template PLR/MRR Rights": "Buat bundel template Notion/Canva buatan sendiri dengan hak resell (PLR) agar pembeli bisa menjual kembali di website/toko online mereka."
    }
    return recs.get(niche, f"Buat versi niche dari {niche} dengan kemudahan kustomisasi, petunjuk video, dan bundle bonus template tambahan.")

def main():
    with open("processed_ads_batch3.json", "r", encoding="utf-8") as f:
        ads = json.load(f)
        
    with open("scraped_pages_batch3.json", "r", encoding="utf-8") as f:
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
                elif any(x in href.lower() for x in ["checkout", "pay", "midtrans", "shopee", "order", "lynk.id"]):
                    checkout_or_wa = href
                    
        if checkout_or_wa == "tidak terlihat" and cta_link and cta_link != "tidak terlihat":
            checkout_or_wa = cta_link
            
        if "Landing Page > Checkout" in funnel:
            catatan_funnel = "Iklan FB > Landing Page Template > Form Checkout (Sistem pembayaran otomatis & download template instan)"
        elif "Landing Page > WhatsApp" in funnel:
            catatan_funnel = "Iklan FB > Landing Page Template > Tombol Chat WA (Pembelian diproses manual via CS)"
        elif "WhatsApp" in funnel:
            catatan_funnel = "Iklan FB > Chat WA Langsung (Closing transaksi manual via transfer bank)"
        else:
            catatan_funnel = "Iklan FB > Landing Page Penawaran"
            
        indikasi = "ya" if brand_counts.get(brand, 1) > 1 else "tidak"
        
        s_demand, s_offer, s_funnel, s_dup, s_total, peluang = determine_scores(
            niche, price, bonus, guarantee, brand_counts.get(brand, 1), funnel
        )
        
        recom = generate_recommendation(brand, niche, format_prod, price)
        
        row = {
            "no": idx + 1,
            "tanggal_riset": datetime.now().strftime("%Y-%m-%d"),
            "batch_kategori": "Batch 3: Template Digital",
            "keyword_pencarian": kw,
            "nama_brand": brand,
            "kategori_produk": "Template Digital",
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
    
    with open("batch_3_template_digital.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(csv_rows)
        
    print(f"CSV generated with {len(csv_rows)} rows and saved to batch_3_template_digital.csv")

if __name__ == "__main__":
    main()
