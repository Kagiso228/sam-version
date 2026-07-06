import sqlite3

DB_NAME = "ahv_office.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS executive_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        position TEXT,
        role_description TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS departments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        status TEXT,
        approval_status TEXT,
        department_head TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS provincial_groups (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        province TEXT NOT NULL,
        coordinator TEXT,
        status TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        department TEXT,
        project_owner TEXT,
        status TEXT,
        priority TEXT,
        start_date TEXT,
        deadline TEXT,
        requires_iyk_approval TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task_title TEXT NOT NULL,
        linked_project TEXT,
        assigned_to TEXT,
        department TEXT,
        priority TEXT,
        status TEXT,
        due_date TEXT,
        requires_iyk_approval TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS volunteers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        province TEXT,
        department TEXT,
        role TEXT,
        phone TEXT,
        email TEXT,
        profile_photo_path TEXT,
        video_bio_path TEXT,
        paperwork_status TEXT,
        nda_signed TEXT,
        volunteer_form_signed TEXT,
        ip_agreement_signed TEXT,
        popia_consent_signed TEXT,
        id_copy_received TEXT,
        iyk_review_status TEXT,
        status TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS meetings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        meeting_date TEXT,
        meeting_type TEXT,
        attendees TEXT,
        decisions TEXT,
        action_items TEXT,
        responsible_person TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS approvals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_title TEXT NOT NULL,
        category TEXT,
        submitted_by TEXT,
        submitted_date TEXT,
        status TEXT,
        decision_date TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS collaborations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        institution_name TEXT NOT NULL,
        contact_person TEXT,
        collaboration_type TEXT,
        status TEXT,
        requires_iyk_approval TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS publications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        publication_type TEXT,
        lead_author TEXT,
        department TEXT,
        status TEXT,
        requires_iyk_approval TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS performance_reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        person_name TEXT NOT NULL,
        person_category TEXT,
        position_or_role TEXT,
        department TEXT,
        province TEXT,
        review_period TEXT,
        reviewer TEXT,
        task_completion INTEGER,
        attendance INTEGER,
        communication INTEGER,
        research_contribution INTEGER,
        department_participation INTEGER,
        protocol_discipline INTEGER,
        documentation_contribution INTEGER,
        overall_score REAL,
        strengths TEXT,
        areas_for_improvement TEXT,
        recommendations TEXT,
        review_date TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS archives (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        archive_category TEXT,
        department TEXT,
        author_owner TEXT,
        linked_project TEXT,
        file_path TEXT,
        file_type TEXT,
        keywords TEXT,
        confidentiality_level TEXT,
        approval_status TEXT,
        archive_date TEXT,
        notes TEXT
    )
    """)

    conn.commit()
    conn.close()


def insert_if_empty(table, rows, columns):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]

    if count == 0:
        placeholders = ",".join(["?"] * len(columns))
        column_names = ",".join(columns)

        cursor.executemany(
            f"INSERT INTO {table} ({column_names}) VALUES ({placeholders})",
            rows
        )

    conn.commit()
    conn.close()


def seed_data():
    executive_members = [
        (
            "HSRM Imboni Dr Uzwi-Lezwe Radebe",
            "Founder and Chairman",
            "Founder of AHV, foundational revelatory authority, and final approving authority for major projects, tasks and collaborations."
        ),
        (
            "Thembi Tulwana",
            "AHV President",
            "Provides senior institutional leadership and supports the continuity of AHV."
        ),
        (
            "Nkululeko Mfecane",
            "AHV Chairperson",
            "Provides executive coordination and institutional leadership."
        ),
        (
            "Dr Khumbulani Sibanda",
            "Deputy Chairperson and Senior Researcher",
            "Leads AHV departments, research direction, and methodology."
        ),
        (
            "Sam Langa",
            "Senior Researcher, Administrator and Data Analyst",
            "Runs the AHV Office, coordinates protocol, administration, data, records and operational reporting."
        ),
        (
            "Mlandeli Tshidiso",
            "Senior Researcher and Department Head",
            "Supports senior research and departmental leadership."
        ),
        (
            "Phumelele Mvumvu",
            "Researcher",
            "Supports AHV research activities."
        ),
        (
            "Thuli KaNongwadi",
            "Researcher",
            "Supports AHV research activities."
        ),
        (
            "Gugulethu Nsele",
            "Researcher",
            "Supports AHV research activities."
        ),
        (
            "Palesa Hloele",
            "Researcher",
            "Supports AHV research activities."
        ),
    ]

    insert_if_empty(
        "executive_members",
        executive_members,
        ["full_name", "position", "role_description"]
    )

    departments = [
        (
            "AHV Social Links Team",
            "Active",
            "Approved",
            "",
            "Approved project group."
        ),
        (
            "AHV Abrahamic Faith Books Team",
            "Active",
            "Approved",
            "",
            "Approved project group."
        ),
        (
            "Department of Astrology and Cosmology",
            "Active",
            "Approved",
            "",
            "AIS Astrology and Cosmology department."
        ),
        (
            "Department of Translations",
            "Active",
            "Approved",
            "",
            "Approved translations department."
        ),
        (
            "AHV Data Centre",
            "Pending",
            "Pending IYK Approval",
            "Sam Langa",
            "Proposed central data, archive and institutional memory department."
        ),
        (
            "AHV Scribes for Documentation and Preservation",
            "Pending",
            "Pending IYK Approval",
            "",
            "Proposed documentation and preservation team."
        ),
        (
            "Podcast and Media Department",
            "Pending",
            "Pending IYK Approval",
            "",
            "Proposed podcast, media and public communication department."
        ),
        (
            "AHV Legal Researchers",
            "Pending",
            "Pending IYK Approval",
            "",
            "Proposed legal research unit."
        ),
        (
            "AHV AIS in Psychology",
            "Pending",
            "Pending IYK Approval",
            "",
            "Proposed AIS and psychology research department."
        ),
    ]

    insert_if_empty(
        "departments",
        departments,
        ["name", "status", "approval_status", "department_head", "notes"]
    )


def upgrade_volunteers_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(volunteers)")
    existing_columns = [col[1] for col in cursor.fetchall()]

    new_columns = {
        "phone": "TEXT",
        "email": "TEXT",
        "profile_photo_path": "TEXT",
        "video_bio_path": "TEXT",
        "paperwork_status": "TEXT",
        "nda_signed": "TEXT",
        "volunteer_form_signed": "TEXT",
        "ip_agreement_signed": "TEXT",
        "popia_consent_signed": "TEXT",
        "id_copy_received": "TEXT",
        "iyk_review_status": "TEXT"
    }

    for column, col_type in new_columns.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE volunteers ADD COLUMN {column} {col_type}"
            )

    conn.commit()
    conn.close()


def get_table(table_name):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(f"SELECT * FROM {table_name} ORDER BY id DESC")
    rows = cursor.fetchall()

    conn.close()
    return rows


def get_columns(table_name):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [col[1] for col in cursor.fetchall()]

    conn.close()
    return columns


def insert_record(table_name, data):
    conn = connect_db()
    cursor = conn.cursor()

    columns = list(data.keys())
    values = list(data.values())

    placeholders = ",".join(["?"] * len(columns))
    column_names = ",".join(columns)

    cursor.execute(
        f"INSERT INTO {table_name} ({column_names}) VALUES ({placeholders})",
        values
    )

    conn.commit()
    conn.close()


def update_record(table_name, record_id, data):
    conn = connect_db()
    cursor = conn.cursor()

    columns = list(data.keys())
    values = list(data.values())

    set_clause = ", ".join([f"{column}=?" for column in columns])
    values.append(record_id)

    cursor.execute(
        f"UPDATE {table_name} SET {set_clause} WHERE id=?",
        values
    )

    conn.commit()
    conn.close()


def get_record_by_id(table_name, record_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        f"SELECT * FROM {table_name} WHERE id=?",
        (record_id,)
    )

    row = cursor.fetchone()

    conn.close()
    return row