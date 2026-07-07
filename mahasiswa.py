from user import User

class Mahasiswa(User):

    def login(self):

        return True

    def menu(self):

        return "Dashboard Mahasiswa"

    def cari_kos(self):

        return "Cari Kos"

    def lihat_detail(self):

        return "Lihat Detail Kos"

    def tambah_favorit(self):

        return "Tambah Favorit"