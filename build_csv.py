import json
import csv
import re
from datetime import datetime

def parse_niche(brand, copy, keyword):
    text = (brand + " " + copy + " " + keyword).lower()
    if "toefl" in text or "ielts" in text:
        return "TOEFL/IELTS Prep"
    elif "jerman" in text or "german" in text:
        return "Bahasa Jerman"
    elif "inggris" in text or "english" in text:
        return "Bahasa Inggris"
    elif "arab" in text or "arabic" in text:
        return "Bahasa Arab"
    elif "jepang" in text or "japanese" in text:
        return "Bahasa Jepang"
    elif "mandarin" in text or "chinese" in text:
        return "Bahasa Mandarin"
    elif "matematika" in text or "math" in text:
        return "Matematika Anak"
    elif "coding" in text or "pemrograman" in text or "python" in text:
        return "Coding/Tech"
    elif "canva" in text:
        return "Desain Canva"
    elif "excel" in text:
        return "Microsoft Excel"
    elif "copywriting" in text:
        return "Copywriting"
    elif "digital marketing" in text or "marketing" in text:
        return "Digital Marketing"
    elif "bisnis" in text or "jualan" in text or "omset" in text:
        return "Bisnis Online"
    elif "cpns" in text or "pppk" in text:
        return "Persiapan CPNS"
    elif "baking" in text or "kue" in text or "roti" in text:
        return "Kuliner/Baking"
    elif "keuangan" in text or "accounting" in text or "akuntansi" in text:
        return "Keuangan/Akuntansi"
    elif "riset" in text or "skripsi" in text or "penelitian" in text:
        return "Riset & Akademik"
    else:
        return "Umum"

def parse_product_name(brand, niche, cta_text, page_title):
    # Try to extract a clean product name
    text = (cta_text + " " + page_title).replace("\n", " ")
    # Clean up some common patterns
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'[^\w\s\-\/\.]', '', text).strip()
    
    # Heuristic 1: If page title is long and contains a product name
    if page_title and page_title != "tidak terlihat" and len(page_title) > 5:
        clean_title = page_title.split("|")[0].split("-")[0].strip()
        if len(clean_title) > 3 and clean_title.lower() not in ["facebook", "instagram", "messenger"]:
            return clean_title
            
    # Heuristic 2: Deduce from niche and brand
    if brand != "tidak terlihat":
        return f"Kursus {niche} - {brand}"
    return f"Kursus {niche}"

def extract_price(copy, page_text):
    text = (copy + " " + page_text)
    # Search for patterns like Rp 99.000, Rp. 299.000, 99 ribu, 99rb, IDR 49k, seharga 299ribu
    price_pattern = r'(?:rp\.?\s*|idr\s*|seharga\s*)(\d{1,3}(?:\.\d{3})+|\d{2,3}\s*(?:ribu|rb|k))'
    matches = re.findall(price_pattern, text, re.IGNORECASE)
    if matches:
        return f"Rp {matches[0].strip()}"
        
    # Standard numbers with currency indicator nearby
    num_matches = re.findall(r'(\d{2,3}\s*ribu|\d{1,3}\.\d{3})', text)
    if num_matches:
        # Check if "bayar" or "diskon" or "harga" is near the match
        for num in num_matches:
            pos = text.find(num)
            surrounding = text[max(0, pos-40):min(len(text), pos+40)].lower()
            if any(k in surrounding for k in ["rp", "harga", "bayar", "promo", "only", "cuma", "investasi"]):
                return f"Rp {num}"
                
    # Specific known prices
    if "99" in text and "ribu" in text:
        return "Rp 99.000"
    if "299" in text and "ribu" in text:
        return "Rp 299.000"
    if "49" in text and "ribu" in text:
        return "Rp 49.000"
        
    return "tidak terlihat"

def extract_bonuses(copy, page_text):
    text = (copy + " " + page_text).lower()
    bonus_indicators = ["bonus", "free template", "gratis ebook", "modul tambahan", "akses selamanya", "sertifikat", "template", "ebook gratis", "gratis modul"]
    found_bonuses = []
    
    if "bonus" in text:
        # Try to find what comes after "bonus" in the line
        lines = text.split("\n")
        for line in lines:
            if "bonus" in line:
                cleaned_line = line.replace("★", "").replace("-", "").strip()
                if len(cleaned_line) > 10 and len(cleaned_line) < 100:
                    found_bonuses.append(cleaned_line)
                    
    # Look for standard indicators
    if "sertifikat" in text:
        found_bonuses.append("Sertifikat Digital")
    if "template" in text:
        found_bonuses.append("Template Digital Gratis")
    if "ebook" in text:
        found_bonuses.append("Ebook Panduan/Modul")
    if "akses selamanya" in text or "lifetime access" in text:
        found_bonuses.append("Akses Lifetime")
    if "konsultasi" in text or "tanya jawab" in text:
        found_bonuses.append("Konsultasi Group Mentor")
        
    if found_bonuses:
        return ", ".join(list(set(found_bonuses)))
    return "tidak terlihat"

def extract_guarantee(copy, page_text):
    text = (copy + " " + page_text).lower()
    if "garansi" in text or "refund" in text or "kembali uang" in text or "anti rugi" in text:
        # Look for sentences containing guarantee
        sentences = re.split(r'[.!?\n]', text)
        for s in sentences:
            if any(k in s for k in ["garansi", "refund", "kembali uang", "anti rugi"]):
                cleaned = s.strip()
                if len(cleaned) > 15 and len(cleaned) < 120:
                    return cleaned.capitalize()
        return "Ada garansi kelulusan/belajar"
    return "tidak terlihat"

def extract_social_proof(copy, page_text):
    text = (copy + " " + page_text).lower()
    if any(k in text for k in ["testimoni", "alumni", "ulasan", "apa kata mereka", "review", "bintang 5", "⭐️⭐️⭐️⭐️⭐️", "rating"]):
        return "Tersedia ulasan/testimoni alumni"
    return "tidak terlihat"

def extract_urgency(copy, page_text):
    text = (copy + " " + page_text).lower()
    urgency_signals = []
    if "terbatas" in text or "sisa" in text or "slot" in text:
        urgency_signals.append("Slot Terbatas")
    if "promo" in text or "diskon" in text or "harga khusus" in text:
        urgency_signals.append("Promo Terbatas")
    if "hari ini" in text or "segera" in text or "sebelum naik" in text:
        urgency_signals.append("Promo Segera Berakhir")
    if "countdown" in text or "mundur" in text:
        urgency_signals.append("Timer Mundur")
        
    if urgency_signals:
        return ", ".join(list(set(urgency_signals)))
    return "tidak terlihat"

def extract_lead_magnet(copy, page_text):
    text = (copy + " " + page_text).lower()
    if "gratis" in text or "free" in text or "coba" in text:
        if "test gratis" in text or "free test" in text or "toefl gratis" in text:
            return "Free TOEFL Diagnostic Test"
        if "kelas gratis" in text or "free class" in text or "trial gratis" in text:
            return "Free Trial Class / Lesson 1"
        if "ebook gratis" in text or "panduan gratis" in text:
            return "Free Ebook Guide"
        if "gratis tryout" in text or "tryout gratis" in text:
            return "Free Tryout"
    return "tidak terlihat"

def parse_pain_point(niche):
    pain_points = {
        "TOEFL/IELTS Prep": "Takut gagal tes TOEFL, kesulitan menembus skor 500+ untuk kelulusan/beasiswa, tidak punya waktu bimbingan tatap muka.",
        "Bahasa Jerman": "Kesulitan memahami tata bahasa Jerman yang rumit, kendala persiapan visa/ujian Goethe untuk kerja/kuliah.",
        "Bahasa Inggris": "Kurang percaya diri berbicara bahasa Inggris, materi membosankan, metode belajar konvensional tidak efektif.",
        "Bahasa Arab": "Kesulitan membaca dan menerjemahkan teks Arab, keterbatasan kosakata, tidak ada teman praktik.",
        "Bahasa Jepang": "Kesulitan menghafal huruf Kanji/Hiragana, tata bahasa level JLPT terasa rumit.",
        "Bahasa Mandarin": "Pelafalan nada (tones) Mandarin yang sulit, kesukaran menghafal karakter Hanzi.",
        "Matematika Anak": "Anak cepat bosan belajar matematika, kesulitan memahami logika angka, matematika dianggap menakutkan.",
        "Coding/Tech": "Gaptek coding, tidak tahu mulai dari mana, materi tutorial online terlalu teoretis dan membosankan.",
        "Desain Canva": "Desain konten terlihat amatir, tidak punya basic desain grafis, menghabiskan waktu lama untuk membuat konten.",
        "Microsoft Excel": "Kerja lembur karena pengerjaan data manual lambat, kurang menguasai rumus Excel penting untuk kerja kantoran.",
        "Copywriting": "Sulit merangkai kata promosi yang menghasilkan penjualan, bounce rate landing page tinggi.",
        "Digital Marketing": "Biaya iklan boncos, kesulitan menjangkau target market yang tepat, bingung menentukan strategi marketing.",
        "Bisnis Online": "Bingung cara mulai jualan online, modal terbatas, takut gagal bersaing di marketplace.",
        "Persiapan CPNS": "Tingkat persaingan tes CPNS yang sangat ketat, bingung pola soal SKD/SKB, kurang latihan simulasi waktu.",
        "Kuliner/Baking": "Kue gagal mengembang/tidak enak saat eksperimen mandiri, resep online tidak akurat, modal belajar langsung mahal.",
        "Keuangan/Akuntansi": "Kesulitan menyusun laporan keuangan usaha secara rapi, bingung perhitungan payroll karyawan dan pajak.",
        "Riset & Akademik": "Kesulitan merumuskan metodologi penelitian skripsi/riset, bingung analisis data statistik."
    }
    return pain_points.get(niche, "Kesulitan menguasai skill baru secara mandiri tanpa arahan mentor, keterbatasan waktu belajar, materi kurang praktis.")

def parse_promise_benefit(niche):
    promises = {
        "TOEFL/IELTS Prep": "Garansi tembus skor 500+ dengan metode intensif, belajar 100% online dengan waktu fleksibel.",
        "Bahasa Jerman": "Garansi kursus gratis sampai lulus ujian Goethe, menguasai level A1-B2 secara cepat untuk persiapan ke Jerman.",
        "Bahasa Inggris": "Lancar ngomong bahasa Inggris dalam 6 bulan dengan media belajar interaktif (film/percakapan harian).",
        "Bahasa Arab": "Bisa membaca kitab gundul dan bercakap dasar dalam 3 bulan, modul terstruktur untuk pemula.",
        "Bahasa Jepang": "Lulus ujian JLPT N5-N3 dengan mudah menggunakan teknik visual memori Kanji.",
        "Bahasa Mandarin": "Kuasai komunikasi Mandarin dasar dan pinyin dalam 30 hari untuk kebutuhan bisnis/kuliah.",
        "Matematika Anak": "Meningkatkan kemampuan matematika anak dengan cara bermain yang menyenangkan melalui kurikulum internasional.",
        "Coding/Tech": "Menjadi junior programmer siap kerja dalam 12 minggu tanpa background IT sekalipun.",
        "Desain Canva": "Bikin desain promosi keren dan profesional dalam 5 menit hanya menggunakan handphone/Canva.",
        "Microsoft Excel": "Kuasai 25 rumus Excel andalan HRD untuk selesaikan pekerjaan kantor 10x lebih cepat.",
        "Copywriting": "Menulis copy iklan yang hipnotik dan menaikkan konversi penjualan hingga 300%.",
        "Digital Marketing": "Kuasai Facebook/TikTok Ads untuk mendatangkan ribuan leads matang siap beli tanpa boncos.",
        "Bisnis Online": "Membangun bisnis online beromset jutaan rupiah dari rumah dengan modal minim dan dibimbing sampai menghasilkan.",
        "Persiapan CPNS": "Lulus seleksi CPNS dengan materi soal terupdate, video pembahasan taktis, dan tryout sistem CAT.",
        "Kuliner/Baking": "Membuat aneka kue dan roti lezat standar bakery siap jual dari dapur rumah sendiri.",
        "Keuangan/Akuntansi": "Mampu menyusun laporan keuangan dan mengelola sistem payroll perusahaan secara mandiri dan cepat.",
        "Riset & Akademik": "Menyelesaikan skripsi/riset akademik lebih cepat dengan bimbingan metode penelitian yang praktis."
    }
    return promises.get(niche, "Menguasai skill praktis yang siap kerja/siap pakai dengan materi ringkas, terstruktur, dan bimbingan mentor.")

def parse_target_market(niche, copy):
    text = copy.lower()
    markets = []
    if "anak" in text or "kid" in text:
        markets.append("Orang Tua / Anak-anak")
    if "mahasiswa" in text or "kuliah" in text:
        markets.append("Mahaswisa / Akademisi")
    if "kerja" in text or "karir" in text or "profesional" in text or "karyawan" in text:
        markets.append("Karyawan / Pencari Kerja / Profesional")
    if "bisnis" in text or "umkm" in text or "owner" in text or "pengusaha" in text:
        markets.append("Pemilik Bisnis / Freelancer / Konten Kreator")
        
    if markets:
        return " & ".join(markets)
        
    # Fallbacks based on niche
    niche_markets = {
        "TOEFL/IELTS Prep": "Mahasiswa, Fresh Graduate, Pencari Kerja, Calon Pelamar Beasiswa",
        "Bahasa Jerman": "Karyawan, Mahasiswa, Calon Aupair/Ausbildung yang ingin berkarir/kuliah di Jerman",
        "Bahasa Inggris": "Karyawan, Mahasiswa, Ibu Rumah Tangga, Umum (Pemula)",
        "Bahasa Arab": "Pecinta bahasa Arab, Mahasiswa Islam, Umum",
        "Bahasa Jepang": "Wibu, Mahasiswa, Calon Pekerja Migran ke Jepang (SSW)",
        "Bahasa Mandarin": "Karyawan Ekspor-Impor, Pebisnis, Mahasiswa",
        "Matematika Anak": "Orang Tua dengan anak usia sekolah (SD/SMP)",
        "Coding/Tech": "Career Switcher, Mahasiswa IT/Non-IT, Fresh Graduate",
        "Desain Canva": "Pemilik Online Shop, Content Creator Pemula, Admin Medsos",
        "Microsoft Excel": "Karyawan Kantor, Admin, Mahasiswa Keuangan/Akuntansi",
        "Copywriting": "Pebisnis Online, Digital Marketer, Freelance Writer",
        "Digital Marketing": "Pebisnis Online, UMKM, Karyawan Marketing, Fresh Graduate",
        "Bisnis Online": "Ibu Rumah Tangga, Karyawan yang Ingin Side Hustle, Fresh Graduate",
        "Persiapan CPNS": "Pejuang CPNS/PPPK, Fresh Graduate, Tenaga Honorer",
        "Kuliner/Baking": "Ibu Rumah Tangga, Pensiunan, Calon Pengusaha Kuliner",
        "Keuangan/Akuntansi": "Pemilik Bisnis, HR & Finance Staff, Mahasiswa Akuntansi",
        "Riset & Akademik": "Mahasiswa Akhir, Peneliti, Dosen"
    }
    return niche_markets.get(niche, "Umum, Pemula, Karyawan, Mahasiswa")

def parse_format_product(copy, title):
    text = (copy + " " + title).lower()
    if "bootcamp" in text:
        return "Bootcamp Online Terjadwal"
    elif "private" in text or "1 on 1" in text or "1on1" in text:
        return "Kelas Privat 1-on-1 Online"
    elif "zoom" in text or "live" in text or "webinar" in text:
        return "Live Class via Zoom"
    elif "video" in text or "rekaman" in text or "akses selamanya" in text:
        return "Video Course (Self-paced Learning)"
    elif "ebook" in text or "pdf" in text or "buku" in text:
        return "Ebook & Panduan PDF"
    elif "template" in text:
        return "Template Digital"
    elif "aplikasi" in text or "app" in text:
        return "Aplikasi/Software Digital"
    else:
        return "Online Course (Video & Live Session)"

def parse_funnel_type(url, page_text, cta_text):
    if not url or url == "tidak terlihat":
        return "Iklan > WhatsApp"
        
    if "wa.me" in url or "api.whatsapp.com" in url or "whatsapp" in url:
        return "Iklan > WhatsApp"
        
    # Check landing page content for Checkout or WA redirections
    text = page_text.lower()
    has_wa_btn = "whatsapp" in text or "wa.me" in text or "api.whatsapp.com" in text or "hubungi kami" in text or "chat admin" in text
    has_checkout_btn = "checkout" in text or "beli sekarang" in text or "daftar sekarang" in text or "pesan sekarang" in text or "pembayaran" in text or "invoice" in text
    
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
    # If brand runs multiple ads, demand is strong
    if brand_count >= 3:
        skor_demand = 5
    elif brand_count == 2:
        skor_demand = 4
    else:
        # Heuristics based on popular niches
        if niche in ["TOEFL/IELTS Prep", "Bahasa Inggris", "Persiapan CPNS", "Digital Marketing", "Microsoft Excel"]:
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
    elif "Landing Page > WhatsApp" in funnel:
        skor_funnel = 4
    elif "Landing Page" in funnel:
        skor_funnel = 3
    else:
        skor_funnel = 2 # Simple WhatsApp CTA
        
    # Score Duplikasi (1-5)
    # How easy to create?
    # Simple templates or self-paced video courses or language classes are easy to build ethically (4 or 5)
    # Huge brand bootcamps or complex corporate training or ruangguru apps are harder (2 or 3)
    if niche in ["Desain Canva", "Microsoft Excel", "Copywriting", "Ebook & Panduan PDF", "Template Digital"]:
        skor_duplikasi = 5
    elif niche in ["Bahasa Inggris", "TOEFL/IELTS Prep", "Bahasa Arab", "Bahasa Jepang", "Persiapan CPNS"]:
        skor_duplikasi = 4
    elif niche in ["Matematika Anak", "Coding/Tech", "Digital Marketing"]:
        skor_duplikasi = 3
    else:
        skor_duplikasi = 3
        
    skor_total = skor_demand + skor_offer + skor_funnel + skor_duplikasi
    
    # Peluang duplikasi
    if skor_total >= 17:
        peluang = "Sangat potensial"
    elif skor_total >= 13:
        peluang = "Potensial"
    elif skor_total >= 9:
        peluang = "Perlu validasi tambahan"
    elif skor_total >= 5:
        peluang = "Lemah"
    else:
        peluang = "Abaika"
        
    return skor_demand, skor_offer, skor_funnel, skor_duplikasi, skor_total, peluang

def generate_recommendation(brand, niche, format_prod, price):
    recs = {
        "TOEFL/IELTS Prep": "Buat program TOEFL Prep spesifik (misal: 'TOEFL for Job Seeker BUMN' atau 'TOEFL for LPDP Scholar') dengan pricing terjangkau Rp 149k-299k. Positioning: Focus pada tips trik kilat dan simulator CAT AI.",
        "Bahasa Jerman": "Buat positioning 'Bahasa Jerman khusus Aupair / FSJ / Ausbildung' dengan paket pendampingan visa. Ini niche yang sangat kuat dibanding kursus Jerman umum.",
        "Bahasa Inggris": "Buat positioning 'English for IT Professionals' atau 'English for Customer Service' dengan media roleplay. Alternatif: Kursus 99 ribu sekali bayar dengan bonus template percakapan sehari-hari.",
        "Bahasa Arab": "Positioning 'Bahasa Arab Praktis untuk Umroh & Haji' atau 'Belajar Bahasa Arab dari Nol khusus Tadabbur Al-Quran'. Target market usia pensiunan atau keluarga Muslim.",
        "Bahasa Jepang": "Positioning 'Bahasa Jepang untuk Kaigo (Caregiver) / Tokutei Ginou' dengan modul persiapan ujian JFT-Basic.",
        "Persiapan CPNS": "Buat bimbel CPNS super-spesifik formasi tertentu (misal: 'Pejuang CPNS Kemenkumham' atau 'CPNS Kejaksaan') lengkap dengan simulasi tryout berbasis waktu. Niche khusus ini konversinya jauh lebih tinggi dibanding bimbel CPNS umum.",
        "Microsoft Excel": "Positioning 'Excel untuk Admin Kantor' atau 'Excel Dashboard untuk Data Analyst Pemula'. Tawarkan template dashboard siap pakai sebagai bonus bernilai tinggi.",
        "Desain Canva": "Buat positioning 'Canva Pro untuk Online Shop Makanan' atau 'Canva untuk Agen Properti' dengan bonus 100+ template feed siap pakai.",
        "Copywriting": "Positioning 'Copywriting Landing Page Penjualan' dengan framework formula AIDA/PAS. Berikan bonus checklist audit landing page.",
        "Digital Marketing": "Buat mini-course 'Facebook Ads khusus Lead Generation properti/jasa' dengan harga terjangkau. Hindari materi umum, fokus ke studi kasus step-by-step.",
        "Matematika Anak": "Buat kursus 'Matematika Logika untuk Anak SD' dengan gamifikasi atau boardgame PDF yang bisa dicetak orang tua."
    }
    return recs.get(niche, f"Buat versi niche dari kursus {niche} dengan positioning spesifik untuk satu target market (misal: pemula absolute atau industri tertentu) dan tawarkan mini-course sekali bayar dengan bonus template yang praktis.")

def main():
    with open("processed_ads.json", "r", encoding="utf-8") as f:
        ads = json.load(f)
        
    with open("scraped_pages.json", "r", encoding="utf-8") as f:
        pages = json.load(f)
        
    # Group ads by brand to calculate brand counts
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
        
        # Get landing page details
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
        
        # Deduce fields
        pain_point = parse_pain_point(niche)
        promise = parse_promise_benefit(niche)
        target_mkt = parse_target_market(niche, copy)
        format_prod = parse_format_product(copy, prod_name)
        
        # Funnel
        funnel = parse_funnel_type(cta_link, page_text, ad["cta_text"])
        
        # Pricing, bonuses, guarantees, testimonials, urgency, lead magnet
        price = extract_price(copy, page_text)
        bonus = extract_bonuses(copy, page_text)
        guarantee = extract_guarantee(copy, page_text)
        proof = extract_social_proof(copy, page_text)
        urgency = extract_urgency(copy, page_text)
        lead_magnet = extract_lead_magnet(copy, page_text)
        
        # Find checkout link or WA CTA
        checkout_or_wa = "tidak terlihat"
        if "wa.me" in cta_link or "api.whatsapp.com" in cta_link:
            checkout_or_wa = cta_link
        else:
            # Search page links for WA or checkout
            for l in page_links:
                href = l.get("href", "")
                if not href:
                    continue
                if "wa.me" in href or "api.whatsapp.com" in href or "whatsapp" in href:
                    checkout_or_wa = href
                    break
                elif any(x in href.lower() for x in ["checkout", "pay", "checkout-page", "order"]):
                    checkout_or_wa = href
                    # Prefer checkout over WA if found, but don't break yet if looking for better
                    
        if checkout_or_wa == "tidak terlihat" and cta_link and cta_link != "tidak terlihat":
            checkout_or_wa = cta_link
            
        # Catatan funnel
        if "Landing Page > Checkout" in funnel:
            catatan_funnel = "Iklan Facebook > Landing Page Penawaran > Form Checkout Mandiri (Sistem Pembayaran Otomatis)"
        elif "Landing Page > WhatsApp" in funnel:
            catatan_funnel = "Iklan Facebook > Landing Page Penawaran > CTA WhatsApp (Pendaftaran & Pembayaran Manual via Chat)"
        elif "WhatsApp" in funnel:
            catatan_funnel = "Iklan Facebook > Chat WhatsApp Langsung (Sales closing manual oleh CS)"
        else:
            catatan_funnel = "Iklan Facebook > Landing Page Informasi"
            
        # Indikasi Iklan Berulang
        indikasi = "ya" if brand_counts.get(brand, 1) > 1 else "tidak"
        
        # Scoring
        s_demand, s_offer, s_funnel, s_dup, s_total, peluang = determine_scores(
            niche, price, bonus, guarantee, brand_counts.get(brand, 1), funnel
        )
        
        recom = generate_recommendation(brand, niche, format_prod, price)
        
        row = {
            "no": idx + 1,
            "tanggal_riset": datetime.now().strftime("%Y-%m-%d"),
            "batch_kategori": "Batch 1: Kursus Online / Kelas Digital",
            "keyword_pencarian": kw,
            "nama_brand": brand,
            "kategori_produk": "Kursus Online / Kelas Digital",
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
        
    # Headers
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
    
    with open("batch_1_kursus_online.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(csv_rows)
        
    print(f"CSV generated with {len(csv_rows)} rows and saved to batch_1_kursus_online.csv")

if __name__ == "__main__":
    main()
