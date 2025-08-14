# Tk UI Generator (Tkinter)
Project ini adalah generator UI desktop untuk Python (Tkinter) dengan fitur drag & drop elemen ke canvas, inspector properti, manajemen aset gambar, preview, dan ekspor kode Python siap-pakai.

## Menjalankan
```
python app.py
```
Butuh Python 3.9+.

## Fitur
- Palette widget (Label, Button, Entry, Frame, Canvas, Checkbutton, Radiobutton, Text, Image)
- Drag pada canvas untuk memindahkan elemen (snap-to-grid)
- Inspector untuk mengubah teks, posisi/ukuran, warna, font
- Manajer aset gambar: import gambar lalu double-click untuk menambah ke canvas, atau drag sederhana
- Preview runtime (Menu → File → Preview)
- Export ke file Python tunggal (+ folder `assets/` otomatis disalin)

## Struktur
- `app.py` – Entry point aplikasi
- `core/` – Model data, tema, utilitas
- `ui/` – Palette, Canvas, Inspector, Menu bar
- `assets/` – Manajemen aset + copy saat export
- `export/` – Exporter yang merakit kode Tkinter
- `io/` – Simpan/Muat proyek `.tkui`
- `runtime/` – Preview dari model saat ini

## Lisensi
MIT
