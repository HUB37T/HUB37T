<img src="assets/hero.png" alt="Banner profil: Hubert Cendana, HUB37T. AI/ML, Computer Vision, Network Infrastructure, 5G, AI-RAN. Satu garis kobalt berbelok seperti jalur pada diagram teknis." width="100%">

## Hubert Cendana · `HUB37T`

Saya membangun sistem berbasis machine learning dari ujung ke ujung: alur MLOps untuk memprediksi hujan, computer vision untuk mengenali sampah dan menghitung kendaraan, serta antarmuka web yang membuat hasilnya bisa dipakai.

&nbsp;

## Proyek pilihan

### [MLOps Rain Prediction](https://github.com/HUB37T/MLOps-Rain-Prediction)

Sistem eksperimental untuk memperkirakan kemungkinan hujan tiga jam ke depan di Kota Malang. Hasilnya bukan peringatan cuaca resmi, dan alurnya dibangun supaya setiap langkah bisa diulang dan ditelusuri:

1. **Pengambilan data.** Skrip ingestion mengambil data cuaca per jam dari Open-Meteo dan menyimpannya dengan timestamp pada nama file, sehingga data lama tidak tertimpa.
2. **Pembersihan.** Data mentah divalidasi dan dibersihkan; data yang gagal validasi dipisahkan ke folder karantina.
3. **Model.** Fitur diolah, model dilatih, lalu versinya dicatat di MLflow Model Registry. Dataset dilacak dengan DVC, dan workflow GitHub Actions menjalankan ulang pelatihan serta validasi metrik sebelum kandidat model didaftarkan.
4. **Penyajian.** Backend FastAPI menyajikan hasil prediksi, dan dashboard React menampilkannya. Seluruh layanan berjalan lewat Docker Compose.

Stack: Python, scikit-learn, MLflow, DVC, FastAPI, React, TypeScript, Vite, Docker Compose, GitHub Actions.

&nbsp;

### [WasteNot AI](https://github.com/waste-not-app/waste-not-ai)

Komponen AI untuk platform WasteNot, repositori milik organisasi `waste-not-app`. YOLO mendeteksi kandidat objek dari foto, lalu pengguna mengonfirmasi objeknya. Setelah itu sistem memberi satu rekomendasi penanganan (Reduce, Reuse, Recycle, atau Trash) berdasarkan panduan yang sudah ditinjau. Gemini membantu menyusun hasil terstruktur, yang divalidasi lagi terhadap bukti dari panduan.

Kontribusi saya di repo ini: 25 commit, terutama eksperimen penyetelan YOLO, audit dataset, dan penyiapan bundel model.

Stack: Python, FastAPI, YOLO11 (Ultralytics), Gemini, Docker.

&nbsp;

### [TRAQ / Vehicle Tracking](https://github.com/HUB37T/Vehicle-Tracking)

Aplikasi untuk menganalisis rekaman kamera diam: menghitung mobil, motor, bus, dan truk yang melintasi garis virtual dari dua arah, lalu menampilkan indikasi kemacetan pada area yang dipilih. YOLO mendeteksi kendaraan, ByteTrack menjaga ID tiap kendaraan antarframe, dan Streamlit menjadi antarmukanya. Proyek ini dibuat sebagai tugas akhir mata kuliah Pengolahan Citra Digital dan Visi Komputer.

Stack: Python, YOLO, ByteTrack, Streamlit.
