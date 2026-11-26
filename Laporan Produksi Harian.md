# Laporan Produksi Harian

Aplikasi desktop sederhana dan profesional untuk mencatat laporan produksi harian.

## Fitur

- Dashboard ringkas dengan total laporan, total target, total hasil, rata-rata pencapaian, dan total reject.
- Form input tanggal, target produksi, hasil produksi, produk reject, operator, mesin, dan jam produksi.
- Perhitungan otomatis persentase pencapaian target.
- Ringkasan produk baik, rasio reject, dan total jam produksi.
- Riwayat laporan yang dapat dipilih untuk diedit.
- Hapus laporan terpilih.
- Export laporan ke CSV yang dapat dibuka di Excel atau Google Sheets.
- Data tersimpan otomatis secara lokal di `laporan_produksi.db`.

## Cara menjalankan

Jalankan file `run.sh`, atau gunakan perintah berikut dari folder ini:

```bash
python3 laporan_produksi_harian.py
```

Di Windows, jalankan `run.bat` dengan klik dua kali atau lewat Command Prompt.

## Format data

Tanggal menggunakan format `YYYY-MM-DD`, contoh `2026-08-13`. Angka dapat ditulis menggunakan titik sebagai desimal. Produk reject tidak boleh lebih besar dari hasil produksi.
