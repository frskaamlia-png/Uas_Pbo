import mysql.connector
from mysql.connector import Error
from models import buat_objek_produk
from exceptions import ValidasiProdukError


class Database:
    def __init__(self, host="localhost", user="root", password="", database="uas_coftie"):
        self.konfigurasi = {
            "host": host, "user": user,
            "password": password, "database": database
        }
        try:
            self.conn = mysql.connector.connect(**self.konfigurasi)
        except Error as e:
            raise ConnectionError(
                "Koneksi MySQL gagal. Pastikan Laragon/MySQL aktif, database uas_coftie "
                "tersedia, dan username/password benar. Detail: " + str(e)
            )
        self.pastikan_kolom_kategori()

    def pastikan_kolom_kategori(self):
        cursor = self.conn.cursor()
        try:
            cursor.execute("SHOW COLUMNS FROM produk LIKE 'kategori'")
            if cursor.fetchone() is None:
                cursor.execute(
                    "ALTER TABLE produk ADD kategori VARCHAR(20) "
                    "NOT NULL DEFAULT 'Minuman'"
                )
                self.conn.commit()
        finally:
            cursor.close()

    def ambil_semua_produk(self):
        cursor = self.conn.cursor()
        try:
            cursor.execute(
                "SELECT id_produk, nama_produk, harga, stok, kategori "
                "FROM produk ORDER BY id_produk"
            )
            return [
                buat_objek_produk(idp, nama, harga, stok, kategori)
                for idp, nama, harga, stok, kategori in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def tambah_produk(self, produk):
        cursor = self.conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO produk (nama_produk, harga, stok, kategori) "
                "VALUES (%s, %s, %s, %s)",
                (produk.nama_produk, produk.hitung_harga_jual(),
                 produk.stok, produk.jenis_produk())
            )
            self.conn.commit()
        except Error:
            self.conn.rollback()
            raise
        finally:
            cursor.close()

    def ubah_produk(self, id_produk, produk):
        cursor = self.conn.cursor()
        try:
            cursor.execute(
                "UPDATE produk SET nama_produk=%s, harga=%s, stok=%s, kategori=%s "
                "WHERE id_produk=%s",
                (produk.nama_produk, produk.hitung_harga_jual(),
                 produk.stok, produk.jenis_produk(), id_produk)
            )
            self.conn.commit()
            if cursor.rowcount == 0:
                raise ValidasiProdukError("Produk tidak ditemukan atau tidak ada perubahan.")
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cursor.close()

    def hapus_produk(self, id_produk):
        cursor = self.conn.cursor()
        try:
            cursor.execute("DELETE FROM produk WHERE id_produk=%s", (id_produk,))
            self.conn.commit()
            if cursor.rowcount == 0:
                raise ValidasiProdukError("Produk tidak ditemukan.")
        except Error:
            self.conn.rollback()
            raise
        finally:
            cursor.close()

    def tutup(self):
        if self.conn and self.conn.is_connected():
            self.conn.close()
