from flask import Flask, render_template, request, redirect, session, flash
import mysql.connector

from database import Database
from kos import Kos
from admin import Admin
from mahasiswa import Mahasiswa

app = Flask(__name__)
app.secret_key = "smartkos2026"

db = Database()

def get_connection():
    return db.get_connection()


def cek_login():

    if "username" not in session:
        return False

    return True

@app.route("/", methods=["GET", "POST"])
def login():

    error = None

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        admin = Admin(username, password)

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                username,
                role
            FROM users
            WHERE username = %s
            AND password = %s
            """,
            (username, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:

            session["username"] = user[0]
            session["role"] = user[1]

            if user[1] == "admin":
                return redirect("/admin")

            else:
                return redirect("/dashboard")

        else:

            error = "Username atau Password salah!"

    return render_template(
        "login.html",
        error=error
    )
@app.route("/dashboard")
def dashboard():

    if not cek_login():
        return redirect("/")

    kampus = request.args.get("kampus")
    budget = request.args.get("budget")
    keyword = request.args.get("keyword")
    sort = request.args.get("sort")

    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT
            id,
            nama_kos,
            jenis_kos,
            harga,
            kampus_tujuan,
            rating,
            foto
        FROM kos
        WHERE 1=1
    """

    params = []

    if keyword:
        query += " AND nama_kos LIKE %s"
        params.append(f"%{keyword}%")

    if kampus and kampus != "Semua Kampus":
        query += " AND kampus_tujuan = %s"
        params.append(kampus)

    if budget:
        query += " AND harga <= %s"
        params.append(int(budget))

    if sort == "harga_asc":
        query += " ORDER BY harga ASC"

    elif sort == "harga_desc":
        query += " ORDER BY harga DESC"

    elif sort == "rating":
        query += " ORDER BY rating DESC"

    cursor.execute(query, params)
    data = cursor.fetchall()

    # Statistik
    cursor.execute("SELECT COUNT(*) FROM kos")
    total_kos = cursor.fetchone()[0]

    cursor.execute("SELECT MAX(rating) FROM kos")
    rating_tertinggi = cursor.fetchone()[0]

    cursor.execute("SELECT MIN(harga) FROM kos")
    harga_termurah = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM favorit")
    total_favorit = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        kos=data,
        total_kos=total_kos,
        rating_tertinggi=rating_tertinggi,
        harga_termurah=harga_termurah,
        total_favorit=total_favorit,
        username=session.get("username")
    )

@app.route("/admin")
def admin_dashboard():

    if not cek_login():
        return redirect("/")

    if session.get("role") != "admin":
        return redirect("/dashboard")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            nama_kos,
            jenis_kos,
            harga,
            kampus_tujuan,
            rating
        FROM kos
    """)

    data = cursor.fetchall()

    conn.close()

    return render_template(
        "admin.html",
        kos=data,
        username=session.get("username")
    )

@app.route("/tambah_kos", methods=["GET", "POST"])
def tambah_kos():

    if not cek_login():
        return redirect("/")

    if session.get("role") != "admin":
        return redirect("/dashboard")

    if request.method == "POST":

        nama = request.form["nama"]
        jenis = request.form["jenis"]
        harga = request.form["harga"]
        alamat = request.form["alamat"]
        fasilitas = request.form["fasilitas"]
        kampus = request.form["kampus"]
        rating = request.form["rating"]
        foto = request.form["foto"]
        no_hp = request.form["no_hp"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO kos
            (
                nama_kos,
                jenis_kos,
                harga,
                alamat,
                fasilitas,
                kampus_tujuan,
                rating,
                foto,
                no_hp
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            nama,
            jenis,
            harga,
            alamat,
            fasilitas,
            kampus,
            rating,
            foto,
            no_hp
        ))

        conn.commit()
        conn.close()

        flash("✅ Data kos berhasil ditambahkan!", "success")

        return redirect("/admin")

    return render_template("tambah_kos.html")

@app.route("/rekomendasi")
def rekomendasi():

    if not cek_login():
        return redirect("/")

    conn = get_connection()
    cursor = conn.cursor()

    # Top 5 Kos Terbaik
    cursor.execute("""
        SELECT
            id,
            nama_kos,
            jenis_kos,
            harga,
            kampus_tujuan,
            rating,
            foto
        FROM kos
        ORDER BY rating DESC, harga ASC
        LIMIT 5
    """)

    data = cursor.fetchall()

    # Statistik
    cursor.execute("SELECT COUNT(*) FROM kos")
    total_kos = cursor.fetchone()[0]

    cursor.execute("SELECT MAX(rating) FROM kos")
    rating_tertinggi = cursor.fetchone()[0]

    cursor.execute("SELECT MIN(harga) FROM kos")
    harga_termurah = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM favorit")
    total_favorit = cursor.fetchone()[0]

    jumlah_hasil = len(data)

    conn.close()

    return render_template(
        "dashboard.html",
        kos=data,
        total_kos=total_kos,
        rating_tertinggi=rating_tertinggi,
        harga_termurah=harga_termurah,
        total_favorit=total_favorit,
        jumlah_hasil=jumlah_hasil,
        username=session.get("username")
    )

@app.route("/logout")
def logout():

    session.clear()

    flash("👋 Berhasil logout!", "info")

    return redirect("/")

@app.route("/detail/<int:id>")
def detail(id):

    if not cek_login():
        return redirect("/")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            nama_kos,
            jenis_kos,
            harga,
            alamat,
            fasilitas,
            kampus_tujuan,
            rating,
            foto,
            no_hp
        FROM kos
        WHERE id = %s
    """, (id,))

    kos = cursor.fetchone()

    conn.close()

    return render_template(
        "detail.html",
        kos=kos,
        username=session.get("username")
    )
@app.route("/favorit/<int:id>")
def favorit(id):

    if not cek_login():
        return redirect("/")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM favorit WHERE id_kos = %s",
        (id,)
    )

    cek = cursor.fetchone()

    if not cek:

        cursor.execute(
            "INSERT INTO favorit (id_kos) VALUES (%s)",
            (id,)
        )

        conn.commit()

        flash(
            "✅ Kos berhasil ditambahkan ke favorit!",
            "success"
        )

    else:

        flash(
            "⚠️ Kos sudah ada di favorit!",
            "warning"
        )

    conn.close()

    return redirect("/dashboard")

@app.route("/daftar_favorit")
def daftar_favorit():

    if not cek_login():
        return redirect("/")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            kos.id,
            kos.nama_kos,
            kos.jenis_kos,
            kos.harga,
            kos.rating,
            kos.foto
        FROM favorit
        JOIN kos
        ON favorit.id_kos = kos.id
    """)

    data = cursor.fetchall()

    conn.close()

    return render_template(
        "favorit.html",
        favorit=data
    )
@app.route("/hapus_favorit/<int:id>")
def hapus_favorit(id):

    if not cek_login():
        return redirect("/")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM favorit WHERE id_kos = %s",
        (id,)
    )

    conn.commit()
    conn.close()

    flash(
        "🗑️ Favorit berhasil dihapus!",
        "danger"
    )

    return redirect("/daftar_favorit")

@app.route("/register", methods=["GET", "POST"])
def register():

    error = None

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # Buat object Mahasiswa (OOP)
        mahasiswa = Mahasiswa(username, password)

        conn = get_connection()
        cursor = conn.cursor()

        # Cek username sudah ada
        cursor.execute(
            "SELECT * FROM users WHERE username = %s",
            (username,)
        )

        cek = cursor.fetchone()

        if cek:

            conn.close()

            error = "Username sudah digunakan!"

            return render_template(
                "register.html",
                error=error
            )

        # Simpan user baru
        cursor.execute(
            """
            INSERT INTO users
            (username, password)
            VALUES (%s, %s)
            """,
            (username, password)
        )

        conn.commit()
        conn.close()

        flash(
            "✅ Registrasi berhasil, silakan login!",
            "success"
        )

        return redirect("/")

    return render_template(
        "register.html",
        error=error
    )
    
@app.route("/about")
def about():

    return render_template("about.html")

if __name__ == "__main__":
    app.run(debug=True)

