import tkinter as tk
from tkinter import ttk, messagebox

from database import Database
from models import ProdukMakanan, ProdukMinuman
from exceptions import ValidasiProdukError


class AplikasiKasir(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Coftie - Manajemen Produk")
        self.geometry("950x620")
        self.minsize(850, 550)
        self.configure(bg="#F7F3EC")
        self.id_terpilih = None
        self.daftar_produk = []  # list of objects

        try:
            self.db = Database(
                host="localhost", user="root",
                password="052006",  
            )
        except Exception as e:
            messagebox.showerror("Koneksi Database", str(e))
            self.destroy()
            return

        self.buat_tampilan()
        self.tampilkan_produk()
        self.protocol("WM_DELETE_WINDOW", self.saat_ditutup)

    def buat_tampilan(self):
        tk.Label(
            self, text="COFTIE | MANAJEMEN PRODUK",
            font=("Arial", 20, "bold"), bg="#F7F3EC", fg="#594735"
        ).pack(pady=(18, 4))
        tk.Label(
            self, text="Aplikasi katalog produk UMKM Coftie",
            bg="#F7F3EC", fg="#786B5D"
        ).pack(pady=(0, 12))

        form = tk.LabelFrame(
            self, text="Form Data Produk", padx=14, pady=12,
            bg="#F7F3EC", fg="#594735"
        )
        form.pack(fill="x", padx=22, pady=5)

        tk.Label(form, text="Nama Produk", bg="#F7F3EC").grid(row=0, column=0, sticky="w", padx=5, pady=7)
        self.ent_nama = tk.Entry(form, width=28)
        self.ent_nama.grid(row=0, column=1, padx=5, pady=7)

        tk.Label(form, text="Harga Dasar (Rp)", bg="#F7F3EC").grid(row=0, column=2, sticky="w", padx=5, pady=7)
        self.ent_harga = tk.Entry(form, width=20)
        self.ent_harga.grid(row=0, column=3, padx=5, pady=7)

        tk.Label(form, text="Stok", bg="#F7F3EC").grid(row=1, column=0, sticky="w", padx=5, pady=7)
        self.ent_stok = tk.Entry(form, width=28)
        self.ent_stok.grid(row=1, column=1, padx=5, pady=7)

        tk.Label(form, text="Kategori", bg="#F7F3EC").grid(row=1, column=2, sticky="w", padx=5, pady=7)
        self.cmb_kategori = ttk.Combobox(
            form, values=["Makanan", "Minuman"], state="readonly", width=18
        )
        self.cmb_kategori.grid(row=1, column=3, padx=5, pady=7)
        self.cmb_kategori.current(0)
        self.cmb_kategori.bind("<<ComboboxSelected>>", self.perbarui_preview)
        self.ent_harga.bind("<KeyRelease>", self.perbarui_preview)

        self.lbl_preview = tk.Label(
            form, text="Harga jual: -", bg="#F7F3EC",
            fg="#594735", font=("Arial", 9, "italic")
        )
        self.lbl_preview.grid(row=2, column=0, columnspan=4, sticky="w", padx=5, pady=5)

        tombol = tk.Frame(self, bg="#F7F3EC")
        tombol.pack(fill="x", padx=22, pady=10)
        tk.Button(tombol, text="Tambah", width=13, bg="#6D8B62", fg="white", command=self.tambah).pack(side="left", padx=4)
        tk.Button(tombol, text="Ubah", width=13, bg="#B58B50", fg="white", command=self.ubah).pack(side="left", padx=4)
        tk.Button(tombol, text="Hapus", width=13, bg="#A65345", fg="white", command=self.hapus).pack(side="left", padx=4)
        tk.Button(tombol, text="Bersihkan", width=13, command=self.bersihkan).pack(side="left", padx=4)
        tk.Button(tombol, text="Refresh", width=13, command=self.tampilkan_produk).pack(side="left", padx=4)

        area = tk.Frame(self, bg="#F7F3EC")
        area.pack(fill="both", expand=True, padx=22, pady=(5, 18))
        kolom = ("id", "nama", "kategori", "harga", "stok")
        self.tabel = ttk.Treeview(area, columns=kolom, show="headings", height=13)
        for kol, teks in [
            ("id", "ID"), ("nama", "Nama Produk"), ("kategori", "Kategori"),
            ("harga", "Harga Jual (Rp)"), ("stok", "Stok")
        ]:
            self.tabel.heading(kol, text=teks)
        self.tabel.column("id", width=55, anchor="center")
        self.tabel.column("nama", width=280)
        self.tabel.column("kategori", width=130, anchor="center")
        self.tabel.column("harga", width=160, anchor="e")
        self.tabel.column("stok", width=90, anchor="center")
        self.tabel.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(area, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tabel.bind("<<TreeviewSelect>>", self.pilih_baris)

    def buat_objek_dari_form(self):
        nama = self.ent_nama.get()
        harga = self.ent_harga.get()
        stok = self.ent_stok.get()
        if self.cmb_kategori.get() == "Makanan":
            return ProdukMakanan(None, nama, harga, stok)
        return ProdukMinuman(None, nama, harga, stok)

    def perbarui_preview(self, event=None):
        try:
            harga = float(self.ent_harga.get())
            if harga <= 0:
                raise ValueError
            faktor = 1.05 if self.cmb_kategori.get() == "Makanan" else 1.02
            self.lbl_preview.config(text=f"Harga jual: Rp{harga * faktor:,.0f}")
        except ValueError:
            self.lbl_preview.config(text="Harga jual: -")

    def tampilkan_produk(self):
        try:
            self.daftar_produk = self.db.ambil_semua_produk()
        except Exception as e:
            messagebox.showerror("Kesalahan", str(e))
        else:
            for item in self.tabel.get_children():
                self.tabel.delete(item)
            for produk in self.daftar_produk:
                self.tabel.insert("", "end", values=(
                    produk.id_produk, produk.nama_produk, produk.jenis_produk(),
                    f"{produk.harga:,.0f}", produk.stok
                ))
        finally:
            pass

    def tambah(self):
        try:
            produk = self.buat_objek_dari_form()
            self.db.tambah_produk(produk)
        except (ValidasiProdukError, ValueError) as e:
            messagebox.showwarning("Validasi", str(e))
        except Exception as e:
            messagebox.showerror("Gagal Menambah", str(e))
        else:
            messagebox.showinfo("Berhasil", "Produk berhasil ditambahkan.")
            self.bersihkan()
            self.tampilkan_produk()
        finally:
            self.focus_force()

    def ubah(self):
        if self.id_terpilih is None:
            messagebox.showwarning("Pilih Data", "Pilih produk pada tabel terlebih dahulu.")
            return
        try:
            produk = self.buat_objek_dari_form()
            self.db.ubah_produk(self.id_terpilih, produk)
        except (ValidasiProdukError, ValueError) as e:
            messagebox.showwarning("Validasi", str(e))
        except Exception as e:
            messagebox.showerror("Gagal Mengubah", str(e))
        else:
            messagebox.showinfo("Berhasil", "Produk berhasil diubah.")
            self.bersihkan()
            self.tampilkan_produk()
        finally:
            self.focus_force()

    def hapus(self):
        if self.id_terpilih is None:
            messagebox.showwarning("Pilih Data", "Pilih produk pada tabel terlebih dahulu.")
            return
        if not messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus produk ini?"):
            return
        try:
            self.db.hapus_produk(self.id_terpilih)
        except Exception as e:
            messagebox.showerror(
                "Gagal Menghapus",
                "Produk mungkin sudah digunakan pada detail transaksi.\n\n" + str(e)
            )
        else:
            messagebox.showinfo("Berhasil", "Produk berhasil dihapus.")
            self.bersihkan()
            self.tampilkan_produk()
        finally:
            self.focus_force()

    def pilih_baris(self, event=None):
        pilihan = self.tabel.selection()
        if not pilihan:
            return
        nilai = self.tabel.item(pilihan[0], "values")
        self.id_terpilih = int(nilai[0])
        self.ent_nama.delete(0, tk.END)
        self.ent_nama.insert(0, nilai[1])
        self.cmb_kategori.set(nilai[2])
        self.ent_harga.delete(0, tk.END)
        harga_jual = float(str(nilai[3]).replace(",", ""))
        faktor = 1.05 if nilai[2] == "Makanan" else 1.02
        self.ent_harga.insert(0, str(round(harga_jual / faktor, 2)))
        self.ent_stok.delete(0, tk.END)
        self.ent_stok.insert(0, nilai[4])
        self.perbarui_preview()

    def bersihkan(self):
        self.id_terpilih = None
        self.ent_nama.delete(0, tk.END)
        self.ent_harga.delete(0, tk.END)
        self.ent_stok.delete(0, tk.END)
        self.cmb_kategori.current(0)
        self.lbl_preview.config(text="Harga jual: -")
        for item in self.tabel.selection():
            self.tabel.selection_remove(item)

    def saat_ditutup(self):
        try:
            self.db.tutup()
        finally:
            self.destroy()


if __name__ == "__main__":
    aplikasi = AplikasiKasir()
    aplikasi.mainloop()
