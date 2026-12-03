import streamlit as st
import json
import csv
import io
import time
import random
from datetime import datetime

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Document to Data AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
html, body, [class*="css"] { font-family: "Segoe UI", system-ui, sans-serif; }

/* ── Sidebar ── */
[data-testid="stSidebar"] { background: #0f1117; }
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stFileUploader label { color: #94a3b8 !important; }

/* ── Chat bubbles ── */
.bubble-wrapper { display: flex; margin-bottom: 1rem; }
.bubble-wrapper.user  { justify-content: flex-end; }
.bubble-wrapper.agent { justify-content: flex-start; }

.bubble {
    max-width: 72%;
    padding: 0.75rem 1rem;
    border-radius: 1.25rem;
    line-height: 1.6;
    font-size: 0.93rem;
    white-space: pre-wrap;
    word-break: break-word;
}
.bubble.user  { background:#2563eb; color:#fff; border-bottom-right-radius:0.25rem; }
.bubble.agent { background:#1e293b; color:#e2e8f0; border-bottom-left-radius:0.25rem; }

.avatar {
    width: 32px; height: 32px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem; flex-shrink: 0;
}
.avatar.user  { background:#1d4ed8; margin-left:0.5rem; }
.avatar.agent { background:#7c3aed; margin-right:0.5rem; }

.msg-time { font-size: 0.72rem; color: #64748b; margin-top: 0.25rem; text-align: right; }

/* ── Typing indicator ── */
.typing { display: flex; align-items: center; gap: 4px; padding: 0.5rem 1rem; }
.typing span {
    width: 8px; height: 8px; border-radius: 50%; background: #7c3aed;
    animation: blink 1.4s infinite;
}
.typing span:nth-child(2) { animation-delay: 0.2s; }
.typing span:nth-child(3) { animation-delay: 0.4s; }
@keyframes blink { 0%,80%,100%{opacity:0.2} 40%{opacity:1} }

/* ── JSON viewer ── */
.json-block {
    background: #0d1117;
    border: 1px solid #30363d;
    border-radius: 0.75rem;
    padding: 1rem;
    font-family: "Cascadia Code", "Fira Code", monospace;
    font-size: 0.82rem;
    color: #58a6ff;
    overflow-x: auto;
    margin-top: 0.5rem;
}

/* ── Status badge ── */
.badge {
    display: inline-block;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
}
.badge-green  { background:#052e16; color:#4ade80; }
.badge-blue   { background:#0c1a2e; color:#60a5fa; }
.badge-purple { background:#1a0533; color:#c084fc; }
.badge-yellow { background:#1c1500; color:#fbbf24; }

/* ── Layer indicator ── */
.layer-row {
    display: flex; align-items: center; gap: 0.5rem;
    padding: 0.4rem 0;
    border-bottom: 1px solid #1e293b;
    font-size: 0.82rem;
}
.layer-dot { width:10px; height:10px; border-radius:50%; flex-shrink:0; }

/* ── Chat input override ── */
div[data-testid="stChatInput"] textarea {
    background: #1e293b !important;
    color: #e2e8f0 !important;
    border-color: #334155 !important;
}

/* ── Section header ── */
.section-header {
    font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase;
    color: #64748b; margin: 1rem 0 0.4rem;
}

/* ── Download btn ── */
.stDownloadButton > button {
    background: #0f172a !important;
    border: 1px solid #334155 !important;
    color: #94a3b8 !important;
    border-radius: 0.5rem !important;
    font-size: 0.8rem !important;
}
.stDownloadButton > button:hover { border-color: #7c3aed !important; color: #c084fc !important; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  SIMULATED EXTRACTION ENGINE
# ─────────────────────────────────────────────
EXTRACTION_TEMPLATES = {
    "Invoice / Faktur": {
        "document_type": "invoice",
        "extraction_schema": "invoice_v2",
        "prompt_layers_used": ["L1","L2","L3","L4","L5"],
        "confidence_score": None,
        "processing_time_ms": None,
        "data": {
            "invoice_number": "INV-2024-00847",
            "invoice_date": "2024-11-28",
            "due_date": "2024-12-28",
            "vendor": {
                "name": "PT Teknologi Nusantara",
                "tax_id": "01.234.567.8-901.000",
                "address": "Jl. Sudirman No. 45, Jakarta Selatan, 12190",
                "phone": "+62-21-5550199",
                "email": "billing@teknologinusantara.co.id"
            },
            "buyer": {
                "name": "PT Maju Bersama Tbk",
                "tax_id": "98.765.432.1-000.001",
                "address": "Kawasan SCBD Lot 11A, Jakarta Selatan, 12190"
            },
            "line_items": [
                {"description": "Lisensi Software ERP — Enterprise (12 bulan)", "qty": 1, "unit_price": 48000000, "total": 48000000},
                {"description": "Implementasi & Konfigurasi", "qty": 40, "unit_price": 750000, "total": 30000000},
                {"description": "Pelatihan Tim (3 hari)", "qty": 1, "unit_price": 12500000, "total": 12500000},
                {"description": "Support & Maintenance (3 bulan)", "qty": 3, "unit_price": 2500000, "total": 7500000},
            ],
            "subtotal": 98000000,
            "tax_rate_percent": 11,
            "tax_amount": 10780000,
            "grand_total": 108780000,
            "currency": "IDR",
            "payment_method": "Transfer Bank — BCA 123-456-7890",
            "notes": "Pembayaran paling lambat 30 hari setelah tanggal invoice."
        }
    },
    "Kontrak / Perjanjian": {
        "document_type": "legal_contract",
        "extraction_schema": "contract_v1",
        "prompt_layers_used": ["L1","L2","L3","L4","L5","L6"],
        "confidence_score": None,
        "processing_time_ms": None,
        "data": {
            "contract_title": "Perjanjian Kerja Sama Pengembangan Perangkat Lunak",
            "contract_number": "PKS/2024/IT/0112",
            "execution_date": "2024-10-01",
            "effective_date": "2024-10-15",
            "expiry_date": "2025-10-14",
            "parties": [
                {"role": "Pihak Pertama", "name": "PT Digital Solusi Indonesia", "represented_by": "Budi Santoso", "title": "Direktur Utama"},
                {"role": "Pihak Kedua",  "name": "CV Kreatif Tech", "represented_by": "Sari Dewi", "title": "Direktur"}
            ],
            "scope_of_work": [
                "Pengembangan aplikasi mobile Android & iOS",
                "Integrasi dengan sistem ERP klien",
                "Penyediaan API dokumentasi",
                "Pemeliharaan selama 6 bulan pasca go-live"
            ],
            "total_contract_value": 850000000,
            "payment_schedule": [
                {"milestone": "Penandatanganan kontrak", "percentage": 30, "amount": 255000000},
                {"milestone": "Delivery prototype", "percentage": 30, "amount": 255000000},
                {"milestone": "UAT selesai", "percentage": 25, "amount": 212500000},
                {"milestone": "Go-live", "percentage": 15, "amount": 127500000},
            ],
            "governing_law": "Hukum Republik Indonesia",
            "dispute_resolution": "Badan Arbitrase Nasional Indonesia (BANI)",
            "key_clauses": ["Kerahasiaan (Pasal 8)", "Force Majeure (Pasal 12)", "Penalti keterlambatan 0.1%/hari (Pasal 7)"],
            "summary": "Kontrak pengembangan software senilai Rp 850 juta antara PT Digital Solusi Indonesia dan CV Kreatif Tech, berlaku 1 tahun mulai Oktober 2024. Mencakup pengembangan aplikasi mobile, integrasi ERP, dan 6 bulan pemeliharaan."
        }
    },
    "Laporan Keuangan": {
        "document_type": "financial_report",
        "extraction_schema": "financial_v3",
        "prompt_layers_used": ["L1","L2","L3","L4","L5"],
        "confidence_score": None,
        "processing_time_ms": None,
        "data": {
            "report_type": "Laporan Laba Rugi",
            "company": "PT Sejahtera Abadi Tbk",
            "period": "Q3 2024 (Jul–Sep)",
            "currency": "IDR (dalam jutaan)",
            "income_statement": {
                "revenue": {"product_sales": 128500, "service_revenue": 34200, "other_income": 2800, "total": 165500},
                "cost_of_goods_sold": 89300,
                "gross_profit": 76200,
                "operating_expenses": {
                    "salary_benefits": 18500,
                    "marketing": 7200,
                    "general_admin": 5800,
                    "depreciation": 3100,
                    "total": 34600
                },
                "ebitda": 44700,
                "operating_income_ebit": 41600,
                "interest_expense": 2100,
                "tax_expense": 9875,
                "net_income": 29625
            },
            "key_ratios": {
                "gross_margin_percent": 46.1,
                "net_margin_percent": 17.9,
                "ebitda_margin_percent": 27.0,
            },
            "yoy_comparison": {"revenue_growth_percent": 12.4, "net_income_growth_percent": 8.7},
            "auditor_note": "Laporan telah direview oleh tim internal. Audit eksternal Q3 dijadwalkan Desember 2024."
        }
    },
    "Formulir KYC": {
        "document_type": "kyc_form",
        "extraction_schema": "kyc_v2",
        "prompt_layers_used": ["L1","L2","L3","L4","L5"],
        "confidence_score": None,
        "processing_time_ms": None,
        "data": {
            "form_id": "KYC-2024-BNS-00291",
            "submission_date": "2024-11-15",
            "customer_type": "individual",
            "personal_info": {
                "full_name": "Ahmad Rizky Pratama",
                "id_type": "KTP",
                "id_number": "3171XXXXXXXXXXXX",
                "date_of_birth": "1990-04-22",
                "nationality": "Indonesia",
                "occupation": "Software Engineer",
                "employer": "PT Inovasi Teknologi",
                "annual_income_range": "Rp 300–600 juta",
                "tax_id_npwp": "12.345.678.9-012.345"
            },
            "address": {
                "street": "Jl. Kebon Jeruk No. 12, RT 004/RW 007",
                "city": "Jakarta Barat",
                "province": "DKI Jakarta",
                "postal_code": "11530"
            },
            "risk_assessment": {
                "pep_status": False,
                "sanctions_check": "CLEAR",
                "risk_level": "LOW",
                "source_of_funds": "Gaji dan investasi",
                "purpose_of_account": "Tabungan dan investasi jangka panjang"
            },
            "documents_submitted": ["KTP", "NPWP", "Slip Gaji 3 bulan terakhir", "Rekening Koran 6 bulan"],
            "verification_status": "APPROVED",
            "reviewed_by": "Tim Compliance — Cabang Jakarta Pusat"
        }
    },
    "Surat Jalan / Shipping": {
        "document_type": "delivery_order",
        "extraction_schema": "logistics_v1",
        "prompt_layers_used": ["L1","L2","L3","L4"],
        "confidence_score": None,
        "processing_time_ms": None,
        "data": {
            "do_number": "DO/2024/JKT/08847",
            "shipment_date": "2024-11-29",
            "expected_delivery": "2024-12-02",
            "carrier": "JNE Express — Layanan YES",
            "tracking_number": "JNE2024112908847",
            "shipper": {
                "company": "PT Gudang Utama Logistik",
                "contact": "Pak Hendra",
                "phone": "+62-811-9988-7766",
                "address": "Kawasan Industri MM2100 Blok O-5, Bekasi"
            },
            "consignee": {
                "company": "Toko Elektronik Maju",
                "contact": "Bu Lina",
                "phone": "+62-812-3344-5566",
                "address": "Jl. Mangga Besar Raya No. 88, Jakarta Barat"
            },
            "items": [
                {"sku": "LAP-LENX1-001", "description": "Laptop Lenovo ThinkPad X1 Carbon", "qty": 5, "weight_kg": 1.1, "total_weight_kg": 5.5},
                {"sku": "MON-DELL27-002", "description": "Monitor Dell 27\" 4K", "qty": 10, "weight_kg": 4.2, "total_weight_kg": 42.0},
                {"sku": "KEY-LOG-003",   "description": "Keyboard Logitech MX Keys", "qty": 15, "weight_kg": 0.8, "total_weight_kg": 12.0},
            ],
            "total_packages": 30,
            "total_weight_kg": 59.5,
            "declared_value_idr": 125750000,
            "insurance": True,
            "special_instructions": "Barang elektronik — handle with care. Jangan ditumpuk."
        }
    },
}

LAYER_COLORS = {
    "L1": "#6366f1", "L2": "#0ea5e9", "L3": "#10b981",
    "L4": "#f59e0b", "L5": "#ef4444", "L6": "#a855f7",
}
LAYER_NAMES = {
    "L1": "System Prompt",
    "L2": "Document Context",
    "L3": "Schema Definition",
    "L4": "Extraction Instruction",
    "L5": "Validation & Correction",
    "L6": "Summarization",
}

AGENT_GREETINGS = [
    "Halo! Saya **Document to Data AI Agent** 🧠\n\nSaya siap mengekstrak dan mentransformasi dokumen Anda menjadi data terstruktur (JSON/CSV) yang siap dianalisis.\n\n**Cara menggunakan:**\n1. Upload dokumen di sidebar kiri (PDF, DOCX, gambar, dll.)\n2. Pilih tipe dokumen\n3. Ketik perintah atau klik tombol **Proses Dokumen**\n\nApa yang dapat saya bantu hari ini?",
]

QUICK_PROMPTS = [
    "📄 Proses dokumen yang sudah diupload",
    "📊 Tampilkan hasil dalam format CSV",
    "🔍 Jelaskan confidence score ekstraksi",
    "⚙️ Bagaimana cara kerja Prompt Layering?",
    "📋 Apa saja field yang diekstrak?",
    "🔄 Reset dan upload dokumen baru",
]


# ─────────────────────────────────────────────
#  HELPER FUNCTIONS
# ─────────────────────────────────────────────
def get_timestamp():
    return datetime.now().strftime("%H:%M")


def dict_to_csv(data: dict) -> str:
    """Flatten nested dict to CSV rows."""
    rows = []
    def flatten(obj, prefix=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                flatten(v, f"{prefix}{k}.")
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                flatten(item, f"{prefix}[{i}].")
        else:
            rows.append({"field": prefix.rstrip("."), "value": str(obj)})
    flatten(data)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=["field", "value"])
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def simulate_processing(doc_type: str):
    """Return enriched extraction result with simulated metrics."""
    template = EXTRACTION_TEMPLATES.get(doc_type)
    if not template:
        return None
    result = json.loads(json.dumps(template))  # deep copy
    result["confidence_score"] = round(random.uniform(88.5, 96.8), 1)
    result["processing_time_ms"] = random.randint(820, 2400)
    result["timestamp"] = datetime.now().isoformat()
    result["iteration_used"] = "Iterasi 5 — Multi-Pass RAG"
    return result


def render_message(role: str, content: str, timestamp: str = ""):
    """Render a single chat bubble."""
    if role == "user":
        st.markdown(f"""
<div class="bubble-wrapper user">
    <div>
        <div class="bubble user">{content}</div>
        <div class="msg-time">{timestamp}</div>
    </div>
    <div class="avatar user">👤</div>
</div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
<div class="bubble-wrapper agent">
    <div class="avatar agent">🧠</div>
    <div>
        <div class="bubble agent">{content}</div>
        <div class="msg-time">{timestamp}</div>
    </div>
</div>""", unsafe_allow_html=True)


def render_json_result(result: dict):
    """Render structured extraction result with tabs."""
    if not result:
        return

    tab_json, tab_csv, tab_meta = st.tabs(["📋 JSON Output", "📊 CSV Output", "📈 Metadata & Metrics"])

    with tab_json:
        json_str = json.dumps(result["data"], indent=2, ensure_ascii=False)
        st.markdown(f'<div class="json-block">{json_str}</div>', unsafe_allow_html=True)
        st.download_button(
            label="⬇ Download JSON",
            data=json_str,
            file_name=f"extraction_{result['document_type']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True,
        )

    with tab_csv:
        csv_str = dict_to_csv(result["data"])
        st.markdown("**Preview (10 baris pertama):**")
        lines = csv_str.split("\n")
        preview = "\n".join(lines[:11])
        st.code(preview, language="text")
        st.download_button(
            label="⬇ Download CSV",
            data=csv_str,
            file_name=f"extraction_{result['document_type']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with tab_meta:
        c1, c2, c3 = st.columns(3)
        c1.metric("🎯 Confidence Score", f"{result['confidence_score']}%")
        c2.metric("⚡ Processing Time", f"{result['processing_time_ms']} ms")
        c3.metric("🔄 Iterasi Pipeline", result["iteration_used"].split("—")[0].strip())

        st.markdown('<p class="section-header">Prompt Layers Aktif</p>', unsafe_allow_html=True)
        for layer in result["prompt_layers_used"]:
            color = LAYER_COLORS.get(layer, "#888")
            name  = LAYER_NAMES.get(layer, layer)
            st.markdown(f"""
<div class="layer-row">
    <div class="layer-dot" style="background:{color}"></div>
    <span style="color:{color};font-weight:700">{layer}</span>
    <span style="color:#94a3b8">— {name}</span>
    <span class="badge badge-green" style="margin-left:auto">✓ Executed</span>
</div>""", unsafe_allow_html=True)

        st.markdown(f"""
<br>
<div style="font-size:0.8rem;color:#475569">
    <b>Timestamp:</b> {result['timestamp']}<br>
    <b>Schema:</b> {result['extraction_schema']}<br>
    <b>Pipeline:</b> {result['iteration_used']}
</div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  AGENT RESPONSE LOGIC
# ─────────────────────────────────────────────
def agent_response(user_input: str, state: dict) -> tuple[str, dict | None]:
    """Return (text_reply, extraction_result_or_None)."""
    inp = user_input.lower().strip()

    # ── PROCESS / EXTRACTION triggers ──
    process_triggers = ["proses", "ekstrak", "analisis", "process", "extract", "baca dokumen", "scan", "parsing"]
    if any(t in inp for t in process_triggers) or inp == "📄 proses dokumen yang sudah diupload":
        if not state.get("uploaded"):
            return (
                "Belum ada dokumen yang diupload. 📂\n\n"
                "Silakan upload file terlebih dahulu melalui panel **Upload Dokumen** di sidebar kiri, "
                "kemudian pilih tipe dokumen yang sesuai.",
                None
            )
        doc_type = state.get("doc_type", "Invoice / Faktur")
        result = simulate_processing(doc_type)
        reply = (
            f"✅ **Ekstraksi selesai!**\n\n"
            f"Dokumen **{state.get('filename', 'dokumen')}** berhasil diproses sebagai **{doc_type}**.\n\n"
            f"🎯 Confidence Score: **{result['confidence_score']}%**\n"
            f"⚡ Waktu pemrosesan: **{result['processing_time_ms']} ms**\n"
            f"🧩 Prompt layers aktif: **{', '.join(result['prompt_layers_used'])}**\n\n"
            f"Hasil ekstraksi ditampilkan di bawah. Gunakan tab **JSON** atau **CSV** untuk melihat dan mendownload data."
        )
        return reply, result

    # ── CSV format ──
    if "csv" in inp or "tabel" in inp or inp == "📊 tampilkan hasil dalam format csv":
        if not state.get("last_result"):
            return "Belum ada hasil ekstraksi. Silakan proses dokumen terlebih dahulu.", None
        return "Data CSV sudah tersedia di tab **📊 CSV Output** di bawah hasil ekstraksi terakhir. Klik tombol **⬇ Download CSV** untuk mengunduhnya.", None

    # ── Confidence score explanation ──
    if "confidence" in inp or "akurasi" in inp or "skor" in inp or inp == "🔍 jelaskan confidence score ekstraksi":
        return (
            "**Confidence Score** mengukur seberapa yakin AI Agent terhadap hasil ekstraksi.\n\n"
            "| Range | Interpretasi |\n"
            "|---|---|\n"
            "| **95–100%** | Ekstraksi sangat akurat, siap digunakan |\n"
            "| **88–94%** | Akurasi tinggi, review ringan disarankan |\n"
            "| **75–87%** | Perlu validasi manual untuk field kritis |\n"
            "| **< 75%** | Kualitas dokumen rendah, re-scan disarankan |\n\n"
            "Score dihitung berdasarkan: konsistensi field, kelengkapan skema, dan hasil layer **L5 — Validation & Correction**."
        ), None

    # ── Prompt layering explanation ──
    if "prompt" in inp or "layer" in inp or "cara kerja" in inp or inp == "⚙️ bagaimana cara kerja prompt layering?":
        return (
            "**Prompt Layering** adalah strategi berlapis yang digunakan untuk memastikan ekstraksi akurat:\n\n"
            "🔵 **L1 — System Prompt** · Mendefinisikan peran AI & format output\n"
            "🩵 **L2 — Document Context** · Menyuntikkan tipe & metadata dokumen\n"
            "🟢 **L3 — Schema Definition** · Mendefinisikan field yang harus diekstrak\n"
            "🟡 **L4 — Extraction Instruction** · Instruksi step-by-step cara membaca dokumen\n"
            "🔴 **L5 — Validation & Correction** · Verifikasi & koreksi hasil ekstraksi\n"
            "🟣 **L6 — Summarization** · Ringkasan naratif (opsional, untuk kontrak)\n\n"
            "Setiap iterasi pipeline menggunakan kombinasi layer yang berbeda — akurasi meningkat dari 55% (Iterasi 1) hingga **91–94%** (Iterasi 5 dengan RAG)."
        ), None

    # ── Fields ──
    if "field" in inp or "kolom" in inp or "apa saja" in inp or inp == "📋 apa saja field yang diekstrak?":
        doc_type = state.get("doc_type", "Invoice / Faktur")
        template = EXTRACTION_TEMPLATES.get(doc_type, {})
        fields = list(template.get("data", {}).keys())
        field_list = "\n".join([f"• `{f}`" for f in fields])
        return (
            f"Untuk tipe dokumen **{doc_type}**, field yang diekstrak adalah:\n\n"
            f"{field_list}\n\n"
            "Field ini didefinisikan oleh **L3 — Schema Definition Prompt** dan dapat dikustomisasi sesuai kebutuhan bisnis."
        ), None

    # ── Reset ──
    if "reset" in inp or "baru" in inp or inp == "🔄 reset dan upload dokumen baru":
        return (
            "Siap! 🔄 Silakan upload dokumen baru melalui sidebar kiri.\n\n"
            "Session telah direset. Pilih tipe dokumen yang sesuai setelah upload."
        ), None

    # ── Greeting ──
    if any(g in inp for g in ["halo", "hi", "hello", "hai", "selamat"]):
        return "Halo! 👋 Saya siap membantu mengekstrak data dari dokumen Anda. Upload dokumen di sidebar dan ketik **proses dokumen** untuk memulai.", None

    # ── Help ──
    if "help" in inp or "bantuan" in inp or "bisa apa" in inp:
        return (
            "Berikut yang dapat saya lakukan:\n\n"
            "📄 **Ekstraksi dokumen** → ketik *proses* atau *ekstrak*\n"
            "📊 **Export CSV/JSON** → tersedia setelah proses selesai\n"
            "🔍 **Penjelasan confidence score** → ketik *confidence*\n"
            "⚙️ **Cara kerja prompt layering** → ketik *prompt layer*\n"
            "📋 **Daftar field yang diekstrak** → ketik *apa saja field*\n"
            "🔄 **Reset session** → ketik *reset*"
        ), None

    # ── Fallback ──
    return (
        "Saya memahami pertanyaan Anda. 🤔\n\n"
        "Untuk memulai ekstraksi, upload dokumen di sidebar dan ketik **\"proses dokumen\"**.\n"
        "Atau ketik **\"bantuan\"** untuk melihat semua perintah yang tersedia."
    ), None


# ─────────────────────────────────────────────
#  AI AGENT CHAT LOGIC
# ─────────────────────────────────────────────

DEFAULT_SYSTEM_PROMPT = (
    "Kamu adalah AI Assistant yang cerdas, ramah, dan membantu. "
    "Jawab pertanyaan pengguna secara jelas, ringkas, dan akurat dalam Bahasa Indonesia. "
    "Jika tidak tahu jawabannya, katakan dengan jujur."
)

AI_AGENT_PERSONAS = {
    "🧠 Document AI Expert": (
        "Kamu adalah ahli ekstraksi dokumen berbasis AI. "
        "Spesialisasimu adalah menganalisis invoice, kontrak, laporan keuangan, formulir KYC, dan dokumen bisnis lainnya. "
        "Berikan penjelasan teknis yang detail namun mudah dipahami. Gunakan Bahasa Indonesia."
    ),
    "💼 Business Analyst": (
        "Kamu adalah Business Analyst berpengalaman. "
        "Bantu pengguna memahami data bisnis, laporan keuangan, KPI, dan tren pasar. "
        "Berikan insight yang actionable dan relevan. Gunakan Bahasa Indonesia."
    ),
    "⚖️ Legal Document Reviewer": (
        "Kamu adalah asisten hukum AI yang berpengalaman dalam mereview kontrak dan dokumen legal. "
        "Identifikasi klausul penting, risiko, dan rekomendasi. "
        "Selalu ingatkan bahwa review ini bukan pengganti konsultasi hukum profesional. Gunakan Bahasa Indonesia."
    ),
    "📊 Data Scientist": (
        "Kamu adalah Data Scientist yang ahli dalam analitik data, statistik, dan machine learning. "
        "Bantu pengguna memahami pola data, interpretasi metrik, dan rekomendasi analisis. "
        "Gunakan Bahasa Indonesia dan berikan contoh konkret."
    ),
    "🤖 Custom (Edit Bebas)": "",
}

def ai_agent_reply(user_msg: str, history: list, system_prompt: str, temperature: float) -> str:
    """
    Simulated AI agent reply.
    In production, replace this body with a real LLM API call
    (e.g. OpenAI, Gemini, watsonx) using `system_prompt` and `history`.
    `temperature` controls response creativity (0.0 = focused, 1.0 = creative).
    """
    msg = user_msg.lower().strip()

    # ── Greeting ──
    if any(w in msg for w in ["halo", "hi", "hello", "hai", "selamat pagi", "selamat siang", "selamat malam"]):
        return (
            "Halo! 👋 Senang bertemu dengan Anda.\n\n"
            "Saya adalah AI Agent yang siap membantu menjawab pertanyaan Anda. "
            "Silakan tanyakan apa saja — saya akan berusaha memberikan jawaban terbaik! 😊"
        )

    # ── Siapa kamu ──
    if any(w in msg for w in ["siapa kamu", "kamu itu apa", "apa itu ai agent", "perkenalkan"]):
        persona_line = f"\n\nSaat ini saya dikonfigurasi sebagai: **{st.session_state.get('ai_agent_persona', '🧠 Document AI Expert')}**."
        return (
            "Saya adalah **AI Agent** yang ditenagai teknologi Large Language Model (LLM). 🤖\n\n"
            "Kemampuan saya meliputi:\n"
            "• Menjawab pertanyaan umum & teknis\n"
            "• Menganalisis dokumen dan data bisnis\n"
            "• Memberikan penjelasan, ringkasan, dan rekomendasi\n"
            "• Membantu brainstorming dan problem-solving"
            + persona_line
        )

    # ── System prompt ──
    if any(w in msg for w in ["system prompt", "instruksi", "konfigurasi", "prompt kamu"]):
        sp = st.session_state.get("ai_system_prompt", DEFAULT_SYSTEM_PROMPT)
        return (
            f"Berikut adalah **System Prompt** yang sedang aktif:\n\n"
            f"```\n{sp}\n```\n\n"
            "System Prompt mendefinisikan peran, gaya komunikasi, dan batasan saya sebagai AI Agent. "
            "Anda dapat mengubahnya di panel **Konfigurasi** di sidebar kiri."
        )

    # ── Tentang dokumen ──
    if any(w in msg for w in ["invoice", "faktur", "kontrak", "perjanjian", "laporan keuangan", "kyc", "surat jalan"]):
        return (
            "Tentu! Saya bisa membantu menganalisis berbagai jenis dokumen bisnis. 📄\n\n"
            "**Dokumen yang saya kuasai:**\n"
            "• **Invoice/Faktur** — ekstraksi nomor, tanggal, item, total, pajak\n"
            "• **Kontrak/Perjanjian** — identifikasi para pihak, klausul kunci, nilai, tenggat waktu\n"
            "• **Laporan Keuangan** — analisis P&L, neraca, rasio keuangan, tren\n"
            "• **Formulir KYC** — verifikasi identitas, profil risiko, status compliance\n"
            "• **Surat Jalan/Shipping** — pelacakan pengiriman, item, berat, nilai barang\n\n"
            "Untuk ekstraksi dokumen secara langsung, gunakan tab **📄 Document Extractor**."
        )

    # ── LLM / AI ──
    if any(w in msg for w in ["llm", "gpt", "gemini", "watsonx", "model", "large language model", "ai"]):
        return (
            "**Large Language Model (LLM)** adalah model AI yang dilatih pada dataset teks skala besar "
            "untuk memahami dan menghasilkan bahasa alami. 🧠\n\n"
            "**Model populer yang dapat diintegrasikan:**\n"
            "| Model | Provider | Keunggulan |\n"
            "|---|---|---|\n"
            "| GPT-4o | OpenAI | Reasoning kuat, multimodal |\n"
            "| Gemini 1.5 Pro | Google | Konteks panjang (1M token) |\n"
            "| Llama 3 | Meta | Open-source, on-premise |\n"
            "| Granite | IBM watsonx | Enterprise, compliance |\n\n"
            "Platform ini dirancang untuk dapat terhubung ke model mana pun melalui REST API."
        )

    # ── RAG ──
    if any(w in msg for w in ["rag", "retrieval", "augmented generation", "vector"]):
        return (
            "**Retrieval-Augmented Generation (RAG)** adalah teknik yang menggabungkan pencarian dokumen "
            "relevan dengan kemampuan generasi LLM. 🔍\n\n"
            "**Alur kerja RAG:**\n"
            "1. Dokumen dipecah menjadi *chunk* kecil\n"
            "2. Setiap chunk dikonversi menjadi *vector embedding*\n"
            "3. Saat ada query, chunk paling relevan diambil (*retrieval*)\n"
            "4. Chunk tersebut disuntikkan ke konteks LLM sebagai grounding\n"
            "5. LLM menghasilkan jawaban berdasarkan konteks faktual\n\n"
            "Hasilnya: jawaban yang akurat, faktual, dan dapat di-*trace* ke sumbernya."
        )

    # ── Prompt engineering ──
    if any(w in msg for w in ["prompt engineering", "few-shot", "chain of thought", "cot", "zero-shot"]):
        return (
            "**Prompt Engineering** adalah seni merancang instruksi optimal untuk LLM. 🎯\n\n"
            "**Teknik utama:**\n"
            "• **Zero-shot** — instruksi langsung tanpa contoh\n"
            "• **Few-shot** — berikan 2–5 contoh input-output di dalam prompt\n"
            "• **Chain-of-Thought (CoT)** — minta model menjelaskan alur berpikir step-by-step\n"
            "• **Role prompting** — tetapkan peran spesifik ('Kamu adalah ahli hukum...')\n"
            "• **Prompt chaining** — output satu prompt menjadi input prompt berikutnya\n\n"
            "Platform ini menggunakan **Prompt Layering** (L1–L6) yang merupakan evolusi dari teknik-teknik di atas."
        )

    # ── Bantuan ──
    if any(w in msg for w in ["bantuan", "help", "bisa apa", "fitur", "kemampuan"]):
        return (
            "Berikut yang dapat saya bantu di tab **AI Agent** ini: 🤖\n\n"
            "💬 **Percakapan umum** — tanya apa saja dalam Bahasa Indonesia\n"
            "📄 **Analisis dokumen** — diskusi tentang invoice, kontrak, laporan\n"
            "🧠 **Edukasi AI/LLM** — penjelasan tentang LLM, RAG, Prompt Engineering\n"
            "📊 **Business insight** — interpretasi data dan tren bisnis\n"
            "⚙️ **Konfigurasi agent** — ubah System Prompt & persona di sidebar\n\n"
            "**Tips:** Ubah persona agent di sidebar kiri untuk respons yang lebih spesifik sesuai kebutuhan Anda!"
        )

    # ── Fallback cerdas dengan variasi berbasis temperature ──
    fallback_responses = [
        (
            "Pertanyaan yang menarik! 🤔\n\n"
            "Berdasarkan konteks yang Anda berikan, saya perlu informasi lebih detail untuk memberikan jawaban yang akurat. "
            "Bisakah Anda menjelaskan lebih spesifik apa yang ingin Anda ketahui?\n\n"
            "Atau coba tanyakan tentang: **dokumen bisnis**, **AI/LLM**, **RAG**, atau **Prompt Engineering**."
        ),
        (
            "Terima kasih atas pertanyaannya! 😊\n\n"
            "Saya sedang dalam mode simulasi dan belum terhubung ke LLM eksternal secara langsung. "
            "Namun saya bisa membantu dengan topik seputar **dokumen AI**, **ekstraksi data**, dan **analitik bisnis**.\n\n"
            "Ketik **'bantuan'** untuk melihat semua topik yang saya kuasai."
        ),
    ]
    idx = 0 if temperature < 0.5 else 1
    return fallback_responses[idx]


# ─────────────────────────────────────────────
#  SESSION STATE INIT
# ─────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "agent", "content": AGENT_GREETINGS[0], "time": get_timestamp()}
    ]
if "app_state" not in st.session_state:
    st.session_state.app_state = {
        "uploaded": False,
        "filename": None,
        "doc_type": "Invoice / Faktur",
        "last_result": None,
    }
if "last_extraction" not in st.session_state:
    st.session_state.last_extraction = None

# AI Agent tab state
if "ai_chat_history" not in st.session_state:
    st.session_state.ai_chat_history = []
if "ai_system_prompt" not in st.session_state:
    st.session_state.ai_system_prompt = DEFAULT_SYSTEM_PROMPT
if "ai_agent_persona" not in st.session_state:
    st.session_state.ai_agent_persona = "🧠 Document AI Expert"
if "ai_temperature" not in st.session_state:
    st.session_state.ai_temperature = 0.7
if "ai_agent_active" not in st.session_state:
    st.session_state.ai_agent_active = True


# ─────────────────────────────────────────────
#  SIDEBAR  (context-aware per active tab)
# ─────────────────────────────────────────────
# We track which tab is "active" via a query param workaround:
# the sidebar sections are shown always, but grouped clearly.
with st.sidebar:
    st.markdown("## 🧠 Document to Data AI")
    st.markdown('<p style="color:#64748b;font-size:0.82rem">Transformasi dokumen → data terstruktur</p>', unsafe_allow_html=True)
    st.divider()

    # ── Section: Document Extractor ──
    st.markdown('<p class="section-header">📄 Document Extractor</p>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Pilih file dokumen",
        type=["pdf", "docx", "doc", "png", "jpg", "jpeg", "xlsx", "xls", "txt"],
        help="Mendukung: PDF, Word, gambar scan, Excel, teks biasa",
    )

    if uploaded_file:
        st.session_state.app_state["uploaded"] = True
        st.session_state.app_state["filename"] = uploaded_file.name
        file_size_kb = len(uploaded_file.getvalue()) / 1024
        st.markdown(f"""
<div style="background:#0f2d1a;border:1px solid #166534;border-radius:0.5rem;padding:0.6rem 0.75rem;margin-top:0.5rem">
    <span class="badge badge-green">✓ File siap</span><br>
    <span style="font-size:0.8rem;color:#86efac;margin-top:0.3rem;display:block">
        📎 {uploaded_file.name}<br>
        📦 {file_size_kb:.1f} KB
    </span>
</div>""", unsafe_allow_html=True)

    st.markdown('<p class="section-header" style="margin-top:1rem">Tipe Dokumen</p>', unsafe_allow_html=True)
    doc_type = st.selectbox(
        "Pilih tipe dokumen",
        list(EXTRACTION_TEMPLATES.keys()),
        index=0,
        label_visibility="collapsed",
    )
    st.session_state.app_state["doc_type"] = doc_type

    st.markdown('<p class="section-header">Status Pipeline</p>', unsafe_allow_html=True)
    layers = EXTRACTION_TEMPLATES[doc_type]["prompt_layers_used"]
    for layer in ["L1","L2","L3","L4","L5","L6"]:
        active = layer in layers
        color  = LAYER_COLORS[layer] if active else "#2d3748"
        label  = LAYER_NAMES[layer]
        badge  = f'<span class="badge badge-green">ON</span>' if active else f'<span style="color:#374151;font-size:0.72rem">—</span>'
        st.markdown(f"""
<div class="layer-row">
    <div class="layer-dot" style="background:{color}"></div>
    <span style="color:{color if active else '#4b5563'};font-size:0.8rem">{layer}</span>
    <span style="color:{'#94a3b8' if active else '#374151'};font-size:0.78rem"> {label}</span>
    <div style="margin-left:auto">{badge}</div>
</div>""", unsafe_allow_html=True)

    if st.button("🗑 Reset Percakapan Extractor", use_container_width=True):
        st.session_state.messages = [
            {"role": "agent", "content": AGENT_GREETINGS[0], "time": get_timestamp()}
        ]
        st.session_state.app_state = {
            "uploaded": False, "filename": None,
            "doc_type": doc_type, "last_result": None,
        }
        st.session_state.last_extraction = None
        st.rerun()

    st.divider()

    # ── Section: AI Agent Config ──
    st.markdown('<p class="section-header">🤖 AI Agent — Konfigurasi</p>', unsafe_allow_html=True)

    # Persona selector
    st.markdown('<p style="font-size:0.78rem;color:#94a3b8;margin-bottom:0.2rem">Persona Agent</p>', unsafe_allow_html=True)
    selected_persona = st.selectbox(
        "Persona",
        list(AI_AGENT_PERSONAS.keys()),
        index=list(AI_AGENT_PERSONAS.keys()).index(st.session_state.ai_agent_persona),
        label_visibility="collapsed",
        key="persona_select",
    )
    if selected_persona != st.session_state.ai_agent_persona:
        st.session_state.ai_agent_persona = selected_persona
        if selected_persona != "🤖 Custom (Edit Bebas)":
            st.session_state.ai_system_prompt = AI_AGENT_PERSONAS[selected_persona]
        st.rerun()

    # System prompt editor
    st.markdown('<p style="font-size:0.78rem;color:#94a3b8;margin:0.6rem 0 0.2rem">System Prompt</p>', unsafe_allow_html=True)
    new_sp = st.text_area(
        "System Prompt",
        value=st.session_state.ai_system_prompt,
        height=130,
        label_visibility="collapsed",
        key="sp_editor",
        placeholder="Definisikan peran dan instruksi AI Agent di sini...",
    )
    if new_sp != st.session_state.ai_system_prompt:
        st.session_state.ai_system_prompt = new_sp
        st.session_state.ai_agent_persona = "🤖 Custom (Edit Bebas)"

    # Temperature slider
    st.markdown('<p style="font-size:0.78rem;color:#94a3b8;margin:0.6rem 0 0.1rem">Temperature (Kreativitas)</p>', unsafe_allow_html=True)
    temperature = st.slider(
        "Temperature",
        min_value=0.0, max_value=1.0,
        value=st.session_state.ai_temperature,
        step=0.05,
        label_visibility="collapsed",
        key="temp_slider",
    )
    st.session_state.ai_temperature = temperature
    temp_label = "🧊 Fokus & Presisi" if temperature < 0.35 else ("⚖️ Seimbang" if temperature < 0.7 else "🔥 Kreatif & Ekspresif")
    st.markdown(f'<p style="font-size:0.75rem;color:#64748b;text-align:center">{temp_label} ({temperature:.2f})</p>', unsafe_allow_html=True)

    # Agent status toggle
    st.markdown('<p style="font-size:0.78rem;color:#94a3b8;margin:0.6rem 0 0.2rem">Status Agent</p>', unsafe_allow_html=True)
    agent_active = st.toggle("Agent Aktif", value=st.session_state.ai_agent_active, key="agent_toggle")
    st.session_state.ai_agent_active = agent_active
    status_html = (
        '<span class="badge badge-green">🟢 Online — Siap Merespons</span>'
        if agent_active else
        '<span class="badge badge-yellow">🟡 Offline — Tidak Merespons</span>'
    )
    st.markdown(status_html, unsafe_allow_html=True)

    # Agent stats
    total_turns = len(st.session_state.ai_chat_history)
    st.markdown(f"""
<div style="margin-top:0.75rem;font-size:0.78rem;color:#64748b">
    💬 Total pesan: <b style="color:#94a3b8">{total_turns}</b><br>
    🧩 Model: <b style="color:#94a3b8">Simulated LLM</b><br>
    📐 Max tokens: <b style="color:#94a3b8">4096</b>
</div>""", unsafe_allow_html=True)

    if st.button("🗑 Reset Chat AI Agent", use_container_width=True, key="reset_ai"):
        st.session_state.ai_chat_history = []
        st.rerun()


# ─────────────────────────────────────────────
#  MAIN LAYOUT  —  TWO TABS
# ─────────────────────────────────────────────
tab_extractor, tab_agent = st.tabs(["📄 Document Extractor", "🤖 AI Agent"])


# ══════════════════════════════════════════════
#  TAB 1 — DOCUMENT EXTRACTOR  (existing UI)
# ══════════════════════════════════════════════
with tab_extractor:
    st.markdown("## 💬 Document to Data AI — Interactive Chat")
    st.markdown(
        '<p style="color:#64748b;font-size:0.88rem;margin-top:-0.5rem">'
        'AI Agent yang mengekstrak, mentransformasi, dan menstrukturisasi dokumen menjadi JSON/CSV siap pakai.'
        '</p>',
        unsafe_allow_html=True
    )

    # ── Quick action buttons ──
    st.markdown('<p class="section-header">Quick Actions</p>', unsafe_allow_html=True)
    cols = st.columns(3)
    quick_input = None
    for i, prompt in enumerate(QUICK_PROMPTS):
        if cols[i % 3].button(prompt, use_container_width=True, key=f"quick_{i}"):
            quick_input = prompt

    st.divider()

    # ── Chat history ──
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.messages:
            render_message(msg["role"], msg["content"], msg.get("time", ""))
            if msg.get("extraction"):
                render_json_result(msg["extraction"])

    # ── Chat input ──
    user_input = st.chat_input(
        "Ketik perintah atau pertanyaan... (contoh: proses dokumen)",
        key="extractor_chat_input",
    )

    if quick_input:
        user_input = quick_input

    if user_input:
        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "time": get_timestamp(),
        })
        with st.spinner("🧠 Agent sedang memproses..."):
            time.sleep(random.uniform(0.6, 1.4))
            reply, extraction = agent_response(user_input, st.session_state.app_state)
        if extraction:
            st.session_state.app_state["last_result"] = extraction
            st.session_state.last_extraction = extraction
        st.session_state.messages.append({
            "role": "agent",
            "content": reply,
            "time": get_timestamp(),
            "extraction": extraction,
        })
        st.rerun()


# ══════════════════════════════════════════════
#  TAB 2 — AI AGENT  (new interactive chat)
# ══════════════════════════════════════════════
with tab_agent:
    # ── Header ──
    col_title, col_badge = st.columns([6, 2])
    with col_title:
        st.markdown("## 🤖 AI Agent — Chat Interaktif")
        st.markdown(
            '<p style="color:#64748b;font-size:0.88rem;margin-top:-0.5rem">'
            'Ajukan pertanyaan apa saja — AI Agent akan merespons secara langsung dalam percakapan.'
            '</p>',
            unsafe_allow_html=True,
        )
    with col_badge:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.session_state.ai_agent_active:
            st.markdown('<span class="badge badge-green" style="float:right">🟢 Agent Online</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="badge badge-yellow" style="float:right">🟡 Agent Offline</span>', unsafe_allow_html=True)

    # ── Active config info bar ──
    persona_name = st.session_state.ai_agent_persona
    temp_val     = st.session_state.ai_temperature
    st.markdown(f"""
<div style="background:#0f172a;border:1px solid #1e293b;border-radius:0.6rem;
            padding:0.6rem 1rem;margin-bottom:1rem;display:flex;gap:1.5rem;
            font-size:0.8rem;color:#94a3b8;flex-wrap:wrap">
    <span>🎭 <b>Persona:</b> {persona_name}</span>
    <span>🌡️ <b>Temperature:</b> {temp_val:.2f}</span>
    <span>📐 <b>Model:</b> Simulated LLM</span>
    <span>💬 <b>Pesan:</b> {len(st.session_state.ai_chat_history)}</span>
</div>""", unsafe_allow_html=True)

    # ── Welcome message if chat is empty ──
    if not st.session_state.ai_chat_history:
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(
                f"Halo! 👋 Saya **AI Agent** dengan persona **{persona_name}**.\n\n"
                "Silakan tanyakan apa saja — saya siap membantu Anda dalam percakapan yang natural dan informatif.\n\n"
                "**Contoh pertanyaan:**\n"
                "- *Apa itu RAG (Retrieval-Augmented Generation)?*\n"
                "- *Jelaskan perbedaan invoice dan purchase order*\n"
                "- *Bagaimana cara kerja Prompt Engineering?*\n"
                "- *Siapa kamu dan apa yang bisa kamu lakukan?*"
            )

    # ── Render existing chat history ──
    for turn in st.session_state.ai_chat_history:
        with st.chat_message("user", avatar="👤"):
            st.markdown(turn["user"])
            st.markdown(f'<span style="font-size:0.72rem;color:#475569">{turn.get("time","")}</span>', unsafe_allow_html=True)
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(turn["assistant"])
            st.markdown(f'<span style="font-size:0.72rem;color:#475569">{turn.get("resp_time","")}</span>', unsafe_allow_html=True)

    # ── Chat input ──
    ai_user_input = st.chat_input(
        "Ketik pertanyaan Anda di sini...",
        key="ai_agent_chat_input",
        disabled=not st.session_state.ai_agent_active,
    )

    if ai_user_input:
        # Show user message immediately
        with st.chat_message("user", avatar="👤"):
            st.markdown(ai_user_input)
            st.markdown(f'<span style="font-size:0.72rem;color:#475569">{get_timestamp()}</span>', unsafe_allow_html=True)

        # Simulate thinking + stream response
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("🧠 Memproses..."):
                time.sleep(random.uniform(0.5, 1.2))
                ai_reply = ai_agent_reply(
                    ai_user_input,
                    st.session_state.ai_chat_history,
                    st.session_state.ai_system_prompt,
                    st.session_state.ai_temperature,
                )
            st.markdown(ai_reply)
            resp_time = get_timestamp()
            st.markdown(f'<span style="font-size:0.72rem;color:#475569">{resp_time}</span>', unsafe_allow_html=True)

        # Persist turn
        st.session_state.ai_chat_history.append({
            "user":      ai_user_input,
            "assistant": ai_reply,
            "time":      get_timestamp(),
            "resp_time": resp_time,
        })
        st.rerun()
