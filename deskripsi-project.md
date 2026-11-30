# Document to Data AI — Project Overview

> Transformasi dokumen tidak terstruktur menjadi data terstruktur yang siap dianalisis menggunakan kecerdasan buatan.

---

## Ringkasan Project

**Document to Data AI** adalah platform berbasis kecerdasan buatan yang dirancang untuk mengotomasi proses ekstraksi, transformasi, dan strukturisasi data dari berbagai jenis dokumen — seperti PDF, Word, gambar pindaian, invoice, laporan keuangan, dan formulir — menjadi format data terstruktur yang dapat langsung digunakan untuk analitik, pelaporan, dan integrasi sistem.

Project ini memanfaatkan teknologi Large Language Models (LLM), Optical Character Recognition (OCR), dan pipeline pemrosesan dokumen cerdas untuk menghilangkan kebutuhan entri data manual, mengurangi kesalahan manusia, dan mempercepat siklus pengambilan keputusan berbasis data.

| Aspek | Detail |
|---|---|
| **Teknologi Utama** | LLM (GPT/Gemini/watsonx), OCR, NLP Pipeline, RAG, REST API, JSON/CSV output |
| **Output Utama** | JSON terstruktur, tabel CSV, database-ready records, metadata dokumen, laporan ringkasan otomatis |
| **Input Dokumen** | PDF, DOCX, PNG/JPG (scan), Excel, email, HTML, invoice, kontrak, formulir |
| **Model Deployment** | Cloud API, on-premise, hybrid — terintegrasi dengan pipeline data perusahaan |

---

## Problem Statements

1. **Data terkunci dalam dokumen tidak terstruktur.**
   Sebagian besar informasi bisnis tersimpan dalam PDF, email, dan dokumen Word yang sulit diproses secara otomatis, menyebabkan bottleneck dalam pipeline data.

2. **Proses manual yang lambat dan rawan kesalahan.**
   Tim data entry menghabiskan waktu berjam-jam mengekstrak informasi dari dokumen secara manual, dengan tingkat kesalahan yang tinggi dan konsistensi yang rendah.

3. **Ketidakkonsistenan format dokumen.**
   Setiap vendor, departemen, atau mitra bisnis memiliki format dokumen yang berbeda-beda, sehingga sulit membangun satu pipeline pemrosesan yang universal.

4. **Keterlambatan pengambilan keputusan.**
   Karena data tidak langsung tersedia dalam format terstruktur, proses analitik dan pelaporan menjadi lambat, menghambat respons bisnis yang cepat.

5. **Skalabilitas rendah.**
   Solusi manual tidak dapat mengikuti pertumbuhan volume dokumen, terutama di industri yang memproses ribuan dokumen per hari seperti perbankan, asuransi, dan logistik.

6. **Kurangnya auditabilitas dan lacak balik data.**
   Proses ekstraksi manual sering tidak mendokumentasikan asal-usul data, membuat audit dan compliance menjadi tantangan besar.

---

## Target Users

| Segmen | Kebutuhan |
|---|---|
| **Tim Keuangan & Akuntansi** | Memproses invoice, laporan keuangan, dan bukti transaksi secara otomatis untuk rekonsiliasi dan audit. |
| **Tim Legal & Compliance** | Mengekstrak klausul penting dari kontrak dan regulasi untuk analisis risiko dan pemantauan kepatuhan. |
| **Tim Data & Analytics** | Membutuhkan data terstruktur siap pakai dari berbagai sumber dokumen untuk pemodelan dan reporting. |
| **Lembaga Perbankan & Asuransi** | Memproses formulir aplikasi, klaim, KYC dokumen, dan laporan nasabah secara massal dan akurat. |
| **Industri Logistik & Supply Chain** | Ekstraksi data dari surat jalan, dokumen bea cukai, dan purchase order untuk visibilitas rantai pasok. |
| **Institusi Pendidikan & Riset** | Mengolah publikasi ilmiah, laporan akademik, dan dataset dokumen untuk keperluan penelitian. |

---

## Prompt Layering

Strategi prompt berlapis digunakan untuk memastikan ekstraksi data yang akurat, konsisten, dan kontekstual dari dokumen dengan berbagai tingkat kompleksitas.

| Layer | Nama Layer | Fungsi | Tipe |
|---|---|---|---|
| **L1** | System Prompt | Mendefinisikan peran AI sebagai ekstraktor dokumen terstruktur, menetapkan format output (JSON/CSV), bahasa, dan batasan halusinasi. | Static |
| **L2** | Document Context Prompt | Menyuntikkan tipe dokumen (invoice, kontrak, laporan), metadata, dan instruksi khusus sesuai kategori dokumen yang diproses. | Dynamic |
| **L3** | Schema Definition Prompt | Mendefinisikan skema data output — field yang harus diekstrak, tipe data, nilai wajib/opsional, dan format validasi. | Dynamic |
| **L4** | Extraction Instruction Prompt | Memberikan instruksi langkah demi langkah cara membaca, memahami, dan mengekstrak bagian spesifik dari konten dokumen. | Chained |
| **L5** | Validation & Correction Prompt | Memverifikasi konsistensi hasil ekstraksi, mendeteksi nilai yang tidak masuk akal, dan melakukan koreksi otomatis sebelum output final. | Chained |
| **L6** | Summarization Prompt | Menghasilkan ringkasan naratif dari dokumen sebagai pelengkap data terstruktur untuk pemahaman konteks yang lebih luas. | Optional |

---

## Iterasi Prompt

### ✅ Iterasi 1 — Baseline Extraction
Prompt sederhana satu tahap: *"Ekstrak informasi penting dari dokumen ini dan kembalikan dalam format JSON."*
Hasil: akurasi 55–65%, banyak field hilang dan format tidak konsisten.

### ✅ Iterasi 2 — Typed Document Prompt
Prompt dibedakan berdasarkan tipe dokumen (invoice vs kontrak vs laporan). Ditambahkan contoh few-shot per kategori.
Akurasi naik ke **72–78%**.

### ✅ Iterasi 3 — Schema-Driven Extraction
Skema JSON target disuntikkan ke dalam prompt, model diminta mengisi field sesuai skema. Ditambahkan instruksi *"jika tidak ditemukan, isi null"*.
Akurasi naik ke **83–87%**.

### ✅ Iterasi 4 — Chain-of-Thought Validation
Ditambahkan layer validasi: model diminta menjelaskan alasan ekstraksi setiap field (CoT), lalu hasil divalidasi oleh prompt kedua. Halusinasi berkurang signifikan.
Akurasi **89–92%**.

### ✅ Iterasi 5 — Multi-Pass dengan RAG
Dokumen panjang dipecah menjadi chunk, diproses dengan Retrieval-Augmented Generation (RAG). Konteks relevan diambil per query. Mendukung dokumen 100+ halaman.
Akurasi **91–94%**.

### 🔲 Iterasi 6 — Self-Healing Pipeline *(Planned)*
Pipeline yang mampu mendeteksi kegagalan ekstraksi secara otomatis, memilih strategi prompt alternatif, dan melakukan retry dengan konteks tambahan.
Target akurasi **95%+**.

---

## Potensi Pengembangan di Masa Depan

### 1. Multimodal Processing
Kemampuan memproses dokumen yang menggabungkan teks, tabel, grafik, dan gambar secara simultan menggunakan model Vision-Language.

### 2. Real-time Streaming
Pemrosesan dokumen secara real-time dari email, WhatsApp, atau sistem ERP langsung ke pipeline data tanpa intervensi manual.

### 3. Fine-tuned Domain Model
Model LLM yang di-fine-tune khusus per industri (medis, hukum, keuangan) untuk akurasi ekstraksi yang jauh lebih tinggi.

### 4. Knowledge Graph Output
Transformasi dokumen menjadi knowledge graph terstruktur untuk mendukung semantic search dan analitik relasional antar entitas.

### 5. Federated & On-Device AI
Pemrosesan dokumen sensitif langsung di perangkat pengguna tanpa mengirim data ke cloud, memenuhi regulasi privasi (GDPR, UU PDP).

### 6. Agentic Document Workflow
AI agent yang tidak hanya mengekstrak data, tetapi juga mengambil tindakan — mengisi formulir, memperbarui database, mengirim notifikasi secara otonom.

---

*Dibuat dengan IBM Bob*
