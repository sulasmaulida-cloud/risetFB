import csv
import json
import os

def load_csv(filename):
    if not os.path.exists(filename):
        return []
    with open(filename, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

def main():
    batch1 = load_csv("batch_1_kursus_online.csv")
    batch2 = load_csv("batch_2_ebook_panduan_pdf.csv")
    batch3 = load_csv("batch_3_template_digital.csv")
    batch4 = load_csv("batch_4_platform_funnels.csv")
    batch5 = load_csv("batch_5_speech_delay.csv")
    
    print(f"Loaded {len(batch1)} rows from Batch 1.")
    print(f"Loaded {len(batch2)} rows from Batch 2.")
    print(f"Loaded {len(batch3)} rows from Batch 3.")
    print(f"Loaded {len(batch4)} rows from Batch 4.")
    print(f"Loaded {len(batch5)} rows from Batch 5.")
    
    merged = []
    # Merge and standardize
    for idx, row in enumerate(batch1 + batch2 + batch3 + batch4 + batch5):
        # Convert numeric fields to actual numbers for easier JS sorting/filtering
        try:
            skor_demand = int(row.get("skor_demand", 0))
            skor_offer = int(row.get("skor_offer", 0))
            skor_funnel = int(row.get("skor_funnel", 0))
            skor_duplikasi = int(row.get("skor_duplikasi", 0))
            skor_total = int(row.get("skor_total", 0))
        except ValueError:
            skor_demand = skor_offer = skor_funnel = skor_duplikasi = skor_total = 0
            
        merged.append({
            "id": idx + 1,
            "tanggal_riset": row.get("tanggal_riset", ""),
            "batch_kategori": row.get("batch_kategori", ""),
            "keyword_pencarian": row.get("keyword_pencarian", ""),
            "nama_brand": row.get("nama_brand", ""),
            "kategori_produk": row.get("kategori_produk", ""),
            "niche": row.get("niche", ""),
            "nama_produk": row.get("nama_produk", ""),
            "status_iklan": row.get("status_iklan", ""),
            "tanggal_mulai_iklan": row.get("tanggal_mulai_iklan", ""),
            "platform_iklan": row.get("platform_iklan", ""),
            "copy_utama": row.get("copy_utama", ""),
            "hook_awal": row.get("hook_awal", ""),
            "pain_point": row.get("pain_point", ""),
            "promise_benefit": row.get("promise_benefit", ""),
            "target_market": row.get("target_market", ""),
            "format_produk": row.get("format_produk", ""),
            "cta": row.get("cta", ""),
            "link_iklan": row.get("link_iklan", ""),
            "link_landing_page": row.get("link_landing_page", ""),
            "jenis_funnel": row.get("jenis_funnel", ""),
            "harga_terlihat": row.get("harga_terlihat", ""),
            "bonus": row.get("bonus", ""),
            "garansi": row.get("garansi", ""),
            "bukti_sosial": row.get("bukti_sosial", ""),
            "urgensi": row.get("urgensi", ""),
            "lead_magnet": row.get("lead_magnet", ""),
            "checkout_or_wa": row.get("checkout_or_wa", ""),
            "catatan_funnel": row.get("catatan_funnel", ""),
            "indikasi_iklan_berulang": row.get("indikasi_iklan_berulang", ""),
            "skor_demand": skor_demand,
            "skor_offer": skor_offer,
            "skor_funnel": skor_funnel,
            "skor_duplikasi": skor_duplikasi,
            "skor_total": skor_total,
            "peluang_duplikasi": row.get("peluang_duplikasi", ""),
            "catatan_rekomendasi": row.get("catatan_rekomendasi", "")
        })
        
    with open("dashboard_data.json", "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=4, ensure_ascii=False)
        
    print(f"Successfully merged {len(merged)} records into dashboard_data.json")

if __name__ == "__main__":
    main()
