from user import User

class Admin(User):

    def login(self):

        return True

    def menu(self):

        return "Dashboard Admin"

    def tambah_kos(self):

        return "Tambah Data Kos"

    def edit_kos(self):

        return "Edit Data Kos"

    def hapus_kos(self):

        return "Hapus Data Kos"