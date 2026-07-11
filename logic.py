import sqlite3
from config import DATABASE


class DB_Manager:
    def __init__(self, database):
        self.database = database

    # ─── tables ────────────────────────────────────────────────────────────────

    def create_tables(self):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS biodata (
                user_id          INTEGER UNIQUE NOT NULL,
                name             TEXT NOT NULL,
                age              INTEGER NOT NULL,
                major            TEXT NOT NULL,
                interest         TEXT,
                expected_salary  TEXT
            )''')

            conn.execute('''CREATE TABLE IF NOT EXISTS loker (
                job_id           INTEGER PRIMARY KEY AUTOINCREMENT,
                position         TEXT NOT NULL,
                company          TEXT NOT NULL,
                description      TEXT,
                requirements     TEXT,
                salary           TEXT,
                major_required   TEXT NOT NULL
            )''')

            conn.execute('''CREATE TABLE IF NOT EXISTS lamaran (
                lamaran_id       INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id          INTEGER NOT NULL,
                job_id           INTEGER NOT NULL,
                cv_filename      TEXT,
                applied_at       TEXT DEFAULT (datetime('now','localtime')),
                FOREIGN KEY(job_id) REFERENCES loker(job_id)
            )''')

            conn.commit()
        print("Database berhasil dibuat!")

    # ─── helpers ───────────────────────────────────────────────────────────────

    def __execute(self, sql, data=tuple()):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute(sql, data)
            conn.commit()

    def __executemany(self, sql, data):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.executemany(sql, data)
            conn.commit()

    def __select(self, sql, data=tuple()):
        conn = sqlite3.connect(self.database)
        with conn:
            cur = conn.cursor()
            cur.execute(sql, data)
            return cur.fetchall()

    def __select_one(self, sql, data=tuple()):
        result = self.__select(sql, data)
        return result[0] if result else None

    # ─── biodata ───────────────────────────────────────────────────────────────

    def get_biodata(self, user_id):
        return self.__select_one(
            'SELECT * FROM biodata WHERE user_id = ?', (user_id,)
        )

    def upsert_biodata(self, user_id, name, age, major, interest, expected_salary):
        existing = self.get_biodata(user_id)
        if existing:
            self.__execute(
                '''UPDATE biodata
                   SET name=?, age=?, major=?, interest=?, expected_salary=?
                   WHERE user_id=?''',
                (name, age, major, interest, expected_salary, user_id)
            )
        else:
            self.__execute(
                '''INSERT INTO biodata
                   (user_id, name, age, major, interest, expected_salary)
                   VALUES (?,?,?,?,?,?)''',
                (user_id, name, age, major, interest, expected_salary)
            )

    # ─── loker ─────────────────────────────────────────────────────────────────

    def get_job(self, job_id):
        return self.__select_one(
            'SELECT * FROM loker WHERE job_id = ?', (job_id,)
        )

    def list_jobs(self, limit=10):
        return self.__select(
            'SELECT * FROM loker ORDER BY job_id LIMIT ?', (limit,)
        )

    def list_jobs_by_major(self, major, limit=10):
        return self.__select(
            '''SELECT * FROM loker
               WHERE LOWER(major_required) = LOWER(?)
               ORDER BY job_id LIMIT ?''',
            (major, limit)
        )

    def count_jobs(self):
        row = self.__select_one('SELECT COUNT(*) FROM loker')
        return row[0] if row else 0

    # ─── lamaran ───────────────────────────────────────────────────────────────

    def record_lamaran(self, user_id, job_id, cv_filename):
        self.__execute(
            '''INSERT INTO lamaran (user_id, job_id, cv_filename)
               VALUES (?,?,?)''',
            (user_id, job_id, cv_filename)
        )


# ─── career advice ──────────────────────────────────────────────────────────

KARIR_ADVICE = {
    "Teknik Informatika": [
        "Software Engineer",
        "Data Scientist",
        "DevOps Engineer",
        "Machine Learning Engineer",
        "Backend / Frontend Developer",
    ],
    "Sistem Informasi": [
        "Business Analyst",
        "ERP Consultant",
        "Product Manager",
        "Data Analyst",
    ],
    "Teknik Elektro": [
        "IoT Engineer",
        "Embedded Systems Engineer",
        "Network Engineer",
        "Telecom Engineer",
    ],
    "Desain Komunikasi Visual": [
        "UI/UX Designer",
        "Graphic Designer",
        "Illustrator",
        "Art Director",
    ],
    "Akuntansi": [
        "Auditor",
        "Tax Consultant",
        "Finance Analyst",
        "Staff Accounting",
    ],
    "Manajemen": [
        "HR Officer",
        "Marketing Executive",
        "Operations Manager",
        "Sales Executive",
    ],
    "Teknik Mesin": [
        "Mechanical Engineer",
        "Maintenance Engineer",
        "Quality Control",
        "Production Supervisor",
    ],
    "default": [
        "Administrative Staff",
        "Customer Service",
        "Field Officer",
        "Junior Analyst",
    ],
}


def get_career_advice(major):
    return KARIR_ADVICE.get(major, KARIR_ADVICE["default"])


# ─── seed data ──────────────────────────────────────────────────────────────

SAMPLE_JOBS = [
    ("Backend Developer", "PT Tokopedia",
     "Membangun layanan microservice untuk sistem pembayaran dan order.",
     "Python, PostgreSQL, REST API, minimal 2 tahun pengalaman.",
     "Rp 12.000.000 - 18.000.000",
     "Teknik Informatika"),

    ("Frontend Developer", "PT Bukalapak",
     "Mengembangkan UI dashboard seller danbuyer experience.",
     "React, TypeScript, TailwindCSS, responsif mobile-first.",
     "Rp 10.000.000 - 15.000.000",
     "Teknik Informatika"),

    ("Data Scientist", "PT Gojek",
     "Membangun model rekomendasi dan fraud detection untuk transaksi.",
     "Python, SQL, machine learning, statistika.",
     "Rp 15.000.000 - 22.000.000",
     "Teknik Informatika"),

    ("Business Analyst", "PT Bank Mandiri",
     "Analisis kebutuhan bisnis untuk aplikasi internal perbankan.",
     "SQL, Excel, BPMN, kemampuan komunikasi baik.",
     "Rp 9.000.000 - 13.000.000",
     "Sistem Informasi"),

    ("ERP Consultant", "PT SAP Indonesia",
     "Implementasi modul FICO untuk klien enterprise.",
     "SAP FICO, pemahaman akuntansi dasar.",
     "Rp 14.000.000 - 20.000.000",
     "Akuntansi"),

    ("Tax Staff", "PT Deloitte Indonesia",
     "Menyusun SPT dan tax compliance untuk klien korporasi.",
     "Brevet A/B/C, teliti, memahami perpajakan Indonesia.",
     "Rp 8.000.000 - 11.000.000",
     "Akuntansi"),

    ("UI/UX Designer", "PT Shopee",
     " Mendesain flow aplikasi mobile untuk seller dan buyer.",
     "Figma, prototyping, usability testing.",
     "Rp 9.000.000 - 14.000.000",
     "Desain Komunikasi Visual"),

    ("IoT Engineer", "PT Telkom IoT",
     "Membangun solusi smart city berbasis sensor dan edge computing.",
     "Embedded C, MQTT, AWS IoT, Linux.",
     "Rp 10.000.000 - 15.000.000",
     "Teknik Elektro"),

    ("HR Officer", "PT Unilever Indonesia",
     "Rekrutmen dan pengembangan karyawan plant dan kantor pusat.",
     "Psikologi, komunikasi, Ms. Office.",
     "Rp 7.000.000 - 10.000.000",
     "Manajemen"),

    ("Mechanical Engineer", "PT Astra Honda Motor",
     "Desain komponen mesin dan quality control produksi.",
     "AutoCAD, SolidWorks, pemahaman manufaktur.",
     "Rp 8.000.000 - 12.000.000",
     "Teknik Mesin"),
]


# ─── bootstrap ──────────────────────────────────────────────────────────────

if __name__ == '__main__':
    manager = DB_Manager(DATABASE)
    manager.create_tables()

    conn = sqlite3.connect(DATABASE)
    with conn:
        conn.executemany(
            '''INSERT OR IGNORE INTO loker
               (position, company, description, requirements, salary, major_required)
               VALUES (?,?,?,?,?,?)''',
            SAMPLE_JOBS
        )
        conn.commit()
    print(f"{len(SAMPLE_JOBS)} lowongan contoh berhasil ditambahkan!")