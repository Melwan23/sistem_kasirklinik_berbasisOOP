import random
import sqlite3


class DatabaseKlinik:
    def __init__(self, db_name="klinik_pbo.db"):
        self.__db_name = db_name
        self.init_db()

    @staticmethod
    def format_no_nota(no_nota):
        return f"NOTA-{int(no_nota):03d}"

    @staticmethod
    def parse_no_nota(input_nota):
        teks = str(input_nota).strip().upper()
        if teks.startswith("NOTA"):
            teks = teks[4:].strip()
        teks = teks.lstrip("-# ").strip()
        if not teks.isdigit():
            return None
        angka = int(teks)
        return angka if angka > 0 else None

    def _get_connection(self):
        conn = sqlite3.connect(self.__db_name)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self):
        conn = self._get_connection()
        cursor = conn.cursor()

        # 1. Tabel Akun Pasien
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS akun_pasien (
                id_pasien TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                nama_pasien TEXT NOT NULL,
                jenis_pasien TEXT NOT NULL CHECK(jenis_pasien IN ('Pasien Umum', 'Pasien BPJS', 'Pasien Asuransi')),
                no_kartu TEXT DEFAULT NULL
            )
        """)

        # 2. Tabel Akun Admin / Kasir
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS akun_admin (
                username TEXT PRIMARY KEY,
                password TEXT NOT NULL,
                nama_admin TEXT NOT NULL
            )
        """)

        # 3. Tabel Riwayat Transaksi Kasir
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transaksi (
                no_nota INTEGER PRIMARY KEY AUTOINCREMENT,
                id_pasien TEXT NOT NULL,
                biaya_tindakan REAL NOT NULL,
                biaya_obat REAL NOT NULL,
                total_bayar REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'BELUM BAYAR' CHECK(status IN ('BELUM BAYAR', 'LUNAS')),
                jenis_pasien_nota TEXT DEFAULT NULL,
                no_kartu_nota TEXT DEFAULT NULL,
                tgl_transaksi TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_pasien) REFERENCES akun_pasien(id_pasien) ON DELETE CASCADE
            )
        """)

        # Migrasi otomatis jika memakai file klinik_pbo.db versi sebelumnya
        cursor.execute("PRAGMA table_info(transaksi)")
        kolom_transaksi = {row["name"] for row in cursor.fetchall()}
        if "status" not in kolom_transaksi:
            cursor.execute("ALTER TABLE transaksi ADD COLUMN status TEXT NOT NULL DEFAULT 'LUNAS'")
        if "jenis_pasien_nota" not in kolom_transaksi:
            cursor.execute("ALTER TABLE transaksi ADD COLUMN jenis_pasien_nota TEXT DEFAULT NULL")
        if "no_kartu_nota" not in kolom_transaksi:
            cursor.execute("ALTER TABLE transaksi ADD COLUMN no_kartu_nota TEXT DEFAULT NULL")

        cursor.execute("""
            UPDATE transaksi
            SET jenis_pasien_nota = (
                    SELECT a.jenis_pasien FROM akun_pasien a WHERE a.id_pasien = transaksi.id_pasien
                ),
                no_kartu_nota = (
                    SELECT a.no_kartu FROM akun_pasien a WHERE a.id_pasien = transaksi.id_pasien
                )
            WHERE jenis_pasien_nota IS NULL
        """)

        # Bersihkan akun template lama jika masih tersisa
        cursor.execute("DELETE FROM akun_pasien WHERE username IN ('bpjs', 'asuransi', 'umum')")

        # 4. Isi 4 pasien default (Nancy, Alwan, Samudra, Izul) dengan password '123'
        cursor.execute("""
            SELECT COUNT(*) FROM akun_pasien
            WHERE LOWER(nama_pasien) IN ('nancy', 'alwan', 'samudra', 'izul')
        """)
        if cursor.fetchone()[0] == 0:
            akun_default = [
                ("P-001", "nancy", "123", "Nancy", "Pasien BPJS", "000482915"),
                ("P-002", "alwan", "123", "Alwan", "Pasien Asuransi", "POL-739204"),
                ("P-003", "samudra", "123", "Samudra", "Pasien Umum", None),
                ("P-004", "izul", "123", "Izul", "Pasien BPJS", "000918274"),
            ]
            cursor.executemany("""
                INSERT OR IGNORE INTO akun_pasien (id_pasien, username, password, nama_pasien, jenis_pasien, no_kartu)
                VALUES (?, ?, ?, ?, ?, ?)
            """, akun_default)

        # 5. Isi 1 akun admin default jika masih kosong
        cursor.execute("SELECT COUNT(*) FROM akun_admin")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO akun_admin (username, password, nama_admin)
                VALUES ('admin', 'admin123', 'Admin Kasir Klinik')
            """)

        conn.commit()
        cursor.close()
        conn.close()

    def login_pasien(self, nama_input, password):
        """Mengecek login pasien berdasarkan Nama Pasien dan Password."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM akun_pasien
            WHERE LOWER(nama_pasien) = LOWER(?)
              AND password = ?
        """, (nama_input.strip(), password.strip()))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return dict(row) if row else None

    def login_admin(self, username, password):
        """Mengecek login admin / kasir."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM akun_admin
            WHERE LOWER(username) = LOWER(?)
              AND password = ?
        """, (username.strip(), password.strip()))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return dict(row) if row else None

    def _generate_id_pasien(self, cursor):
        cursor.execute("SELECT id_pasien FROM akun_pasien")
        max_num = 0
        for row in cursor.fetchall():
            val = row["id_pasien"]
            if val and val.startswith("P-"):
                try:
                    num = int(val.split("-")[1])
                    if num > max_num:
                        max_num = num
                except (IndexError, ValueError):
                    pass
        return f"P-{max_num + 1:03d}"

    def _generate_no_kartu_random(self, cursor, jenis_pasien):
        while True:
            if jenis_pasien == "Pasien BPJS":
                nomor = f"000{random.randint(100000, 999999)}"
            else:
                nomor = f"POL-{random.randint(100000, 999999)}"

            cursor.execute("SELECT 1 FROM akun_pasien WHERE no_kartu = ?", (nomor,))
            if not cursor.fetchone():
                return nomor

    def daftar_pasien_baru(self, nama_pasien, password="123"):
        """Mendaftarkan pasien baru secara default sebagai Pasien Umum."""
        nama_clean = nama_pasien.strip()
        pass_clean = password.strip() or "123"

        if not nama_clean:
            return False, "Nama pasien wajib diisi!"

        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT 1 FROM akun_pasien WHERE LOWER(nama_pasien) = LOWER(?)", (nama_clean,))
            if cursor.fetchone():
                cursor.close()
                conn.close()
                return False, f"Nama '{nama_clean}' sudah terdaftar!"

            id_baru = self._generate_id_pasien(cursor)
            username_baru = f"{nama_clean.lower().replace(' ', '_')}_{id_baru.lower()}"

            cursor.execute("""
                INSERT INTO akun_pasien (id_pasien, username, password, nama_pasien, jenis_pasien, no_kartu)
                VALUES (?, ?, ?, ?, 'Pasien Umum', NULL)
            """, (id_baru, username_baru, pass_clean, nama_clean))

            conn.commit()
            cursor.close()
            conn.close()
            return True, f"Berhasil daftar! Silakan login dengan nama '{nama_clean}'."
        except sqlite3.Error as err:
            return False, f"Gagal mendaftar: {err}"

    def upgrade_kepesertaan(self, id_pasien, jenis_baru):
        """Mengubah Pasien Umum menjadi Pasien BPJS atau Pasien Asuransi dengan nomor acak."""
        if jenis_baru not in ("Pasien BPJS", "Pasien Asuransi"):
            return None

        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            no_kartu_acak = self._generate_no_kartu_random(cursor, jenis_baru)
            cursor.execute("""
                UPDATE akun_pasien
                SET jenis_pasien = ?, no_kartu = ?
                WHERE id_pasien = ?
            """, (jenis_baru, no_kartu_acak, id_pasien))

            conn.commit()

            cursor.execute("SELECT * FROM akun_pasien WHERE id_pasien = ?", (id_pasien,))
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            return dict(row) if row else None
        except sqlite3.Error as err:
            print(f"SQLite Upgrade Error: {err}")
            return None

    def ambil_semua_pasien(self):
        """Mengambil daftar seluruh pasien beserta jumlah transaksinya."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                a.id_pasien,
                a.nama_pasien,
                a.jenis_pasien,
                a.no_kartu,
                COUNT(t.no_nota) AS total_transaksi,
                COALESCE(SUM(CASE WHEN t.status = 'BELUM BAYAR' THEN 1 ELSE 0 END), 0) AS belum_bayar
            FROM akun_pasien a
            LEFT JOIN transaksi t ON a.id_pasien = t.id_pasien
            GROUP BY a.id_pasien, a.nama_pasien, a.jenis_pasien, a.no_kartu
            ORDER BY a.id_pasien ASC
        """)
        rows = [dict(r) for r in cursor.fetchall()]
        cursor.close()
        conn.close()
        return rows

    def ambil_semua_transaksi(self):
        """Mengambil seluruh transaksi untuk dashboard admin."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                t.no_nota,
                t.id_pasien,
                p.nama_pasien,
                COALESCE(t.jenis_pasien_nota, p.jenis_pasien) AS jenis_pasien,
                COALESCE(t.no_kartu_nota, p.no_kartu) AS no_kartu,
                t.biaya_tindakan,
                t.biaya_obat,
                t.total_bayar,
                t.status,
                t.tgl_transaksi
            FROM transaksi t
            JOIN akun_pasien p ON t.id_pasien = p.id_pasien
            ORDER BY t.no_nota DESC
        """)
        rows = [dict(r) for r in cursor.fetchall()]
        cursor.close()
        conn.close()
        return rows

    def ambil_transaksi_pasien(self, id_pasien):
        """Mengambil daftar nota milik satu pasien (BELUM BAYAR muncul paling atas)."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                t.no_nota,
                t.id_pasien,
                p.nama_pasien,
                COALESCE(t.jenis_pasien_nota, p.jenis_pasien) AS jenis_pasien,
                COALESCE(t.no_kartu_nota, p.no_kartu) AS no_kartu,
                t.biaya_tindakan,
                t.biaya_obat,
                t.total_bayar,
                t.status,
                t.tgl_transaksi
            FROM transaksi t
            JOIN akun_pasien p ON t.id_pasien = p.id_pasien
            WHERE t.id_pasien = ?
            ORDER BY CASE WHEN t.status = 'BELUM BAYAR' THEN 0 ELSE 1 END, t.no_nota DESC
        """, (id_pasien,))
        rows = [dict(r) for r in cursor.fetchall()]
        cursor.close()
        conn.close()
        return rows

    def ambil_transaksi_by_nota(self, no_nota):
        """Mengambil detail satu transaksi berdasarkan no_nota."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                t.no_nota,
                t.id_pasien,
                p.nama_pasien,
                COALESCE(t.jenis_pasien_nota, p.jenis_pasien) AS jenis_pasien,
                COALESCE(t.no_kartu_nota, p.no_kartu) AS no_kartu,
                t.biaya_tindakan,
                t.biaya_obat,
                t.total_bayar,
                t.status,
                t.tgl_transaksi
            FROM transaksi t
            JOIN akun_pasien p ON t.id_pasien = p.id_pasien
            WHERE t.no_nota = ?
        """, (no_nota,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return dict(row) if row else None

    def simpan_transaksi(
        self,
        id_pasien,
        biaya_tindakan,
        biaya_obat,
        total_bayar,
        jenis_pasien_nota=None,
        no_kartu_nota=None,
        status="BELUM BAYAR"
    ):
        """Menyimpan transaksi baru buatan admin dan mengembalikan no_nota."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO transaksi (
                    id_pasien, biaya_tindakan, biaya_obat, total_bayar,
                    status, jenis_pasien_nota, no_kartu_nota
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (id_pasien, biaya_tindakan, biaya_obat, total_bayar, status, jenis_pasien_nota, no_kartu_nota))
            no_nota = cursor.lastrowid
            conn.commit()
            cursor.close()
            conn.close()
            return no_nota
        except sqlite3.Error as err:
            print(f"SQLite Error: {err}")
            return None

    def bayar_transaksi(self, no_nota, id_pasien):
        """Mengubah status tagihan milik pasien menjadi LUNAS."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE transaksi
                SET status = 'LUNAS'
                WHERE no_nota = ? AND id_pasien = ? AND status = 'BELUM BAYAR'
            """, (no_nota, id_pasien))
            berhasil = cursor.rowcount > 0
            conn.commit()
            cursor.close()
            conn.close()
            return berhasil
        except sqlite3.Error as err:
            print(f"SQLite Bayar Error: {err}")
            return False

    def hapus_transaksi(self, no_nota):
        """Menghapus satu transaksi dari dashboard admin."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transaksi WHERE no_nota = ?", (no_nota,))
            berhasil = cursor.rowcount > 0
            conn.commit()
            cursor.close()
            conn.close()
            return berhasil
        except sqlite3.Error as err:
            print(f"SQLite Hapus Error: {err}")
            return False