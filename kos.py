from database import Database

class Kos:

    def __init__(self):

        self.db = Database()

    def semua_kos(self):

        conn = self.db.get_connection()

        cursor = conn.cursor()

        cursor.execute("SELECT * FROM kos")

        data = cursor.fetchall()

        conn.close()

        return data

    def total_kos(self):

        conn = self.db.get_connection()

        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM kos")

        total = cursor.fetchone()[0]

        conn.close()

        return total