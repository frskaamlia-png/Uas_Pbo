from abc import ABC, abstractmethod
from exceptions import ValidasiProdukError


class Produk(ABC):
    def __init__(self, id_produk, nama_produk, harga, stok):
        self.id_produk = id_produk
        self.nama_produk = nama_produk
        self.harga = harga
        self.stok = stok

    @property
    def id_produk(self):
        return self.__id_produk

    @id_produk.setter
    def id_produk(self, nilai):
        self.__id_produk = nilai

    @property
    def nama_produk(self):
        return self.__nama_produk

    @nama_produk.setter
    def nama_produk(self, nilai):
        nilai = str(nilai).strip()
        if not nilai:
            raise ValidasiProdukError("Nama produk tidak boleh kosong.")
        self.__nama_produk = nilai

    @property
    def harga(self):
        return self.__harga

    @harga.setter
    def harga(self, nilai):
        try:
            nilai = float(nilai)
        except (TypeError, ValueError):
            raise ValidasiProdukError("Harga harus berupa angka.")
        if nilai <= 0:
            raise ValidasiProdukError("Harga harus lebih dari 0.")
        self.__harga = nilai

    @property
    def stok(self):
        return self.__stok

    @stok.setter
    def stok(self, nilai):
        try:
            nilai = int(nilai)
        except (TypeError, ValueError):
            raise ValidasiProdukError("Stok harus bilangan bulat.")
        if nilai < 0:
            raise ValidasiProdukError("Stok tidak boleh negatif.")
        self.__stok = nilai

    @abstractmethod
    def hitung_harga_jual(self):
        pass

    @abstractmethod
    def jenis_produk(self):
        pass

    def __str__(self):
        return f"{self.nama_produk} ({self.jenis_produk()}) - Rp{self.harga:,.0f}, stok {self.stok}"


class ProdukMakanan(Produk):
    def hitung_harga_jual(self):
        return self.harga * 1.05  # simulasi tambahan 5%

    def jenis_produk(self):
        return "Makanan"


class ProdukMinuman(Produk):
    def hitung_harga_jual(self):
        return self.harga * 1.02  # simulasi tambahan 2%

    def jenis_produk(self):
        return "Minuman"


def buat_objek_produk(id_produk, nama_produk, harga, stok, kategori):
    if kategori == "Makanan":
        return ProdukMakanan(id_produk, nama_produk, harga, stok)
    return ProdukMinuman(id_produk, nama_produk, harga, stok)
