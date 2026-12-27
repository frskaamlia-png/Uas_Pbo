# UAS PBO - Sistem Kasir dan Katalog UMKM Coftie

## File proyek
- `models.py`: abstract class Produk, dua subclass, encapsulation, polymorphism, dan `__str__`.
- `exceptions.py`: custom exception.
- `database.py`: koneksi MySQL dan CRUD.
- `main.py`: GUI Tkinter berbasis class.

## Menjalankan
1. Jalankan MySQL/Laragon.
2. Pastikan database `uas_coftie` dan tabel `produk` sudah tersedia.
3. Buka terminal pada folder proyek.
4. Instal konektor: `py -m pip install mysql-connector-python`
5. Jika MySQL memakai password, ubah `password=""` pada konfigurasi di `main.py`.
6. Jalankan: `py main.py`

Program menambahkan kolom `kategori` pada tabel `produk` jika belum ada. Data lama tidak dihapus.

## Aturan harga simulasi
- Makanan: harga dasar + 5%.
- Minuman: harga dasar + 2%.

Persentase ini merupakan aturan simulasi untuk menunjukkan polymorphism dan dapat disesuaikan.
