import os
import re
import secrets
import smtplib
import sqlite3
import uuid
from email.message import EmailMessage
from functools import wraps

from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "college_complaints.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads", "winners")
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}

app = Flask(__name__)

app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "change-this-secret-key-before-deployment",
)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB max upload

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get(
    "ADMIN_PASSWORD",
    "ChangeThisPassword123!",
)


# ==================================================
# COLLEGE INFORMATION
# ==================================================

COLLEGE_NAME = "Government Engineering College Hassan"
COLLEGE_MOTTO = "To Reach The Unreached"
COLLEGE_ESTABLISHED = "2007"
COLLEGE_AFFILIATION = "Visvesvaraya Technological University (VTU), Belagavi"

COLLEGE_TIMING = "9:00 AM to 5:00 PM"
LIBRARY_TIMING = "9:00 AM to 4:00 PM"

PRINCIPAL = "Dr. Girish D P"
AIML_HOD = "Shylaja N S"
STUDENT_WELFARE = "Roopashree"

COLLEGE_ADDRESS = (
    "Opposite Dairy Circle, B.M. Road, "
    "Hassan, Karnataka - 573201"
)

COLLEGE_PHONE = "08172-240444"
COLLEGE_FAX = "08172-240644"
COLLEGE_EMAIL = "gechassan@gmail.com"
COLLEGE_ALT_EMAIL = "principal@gechassan.ac.in"

COLLEGE_WEBSITE = (
    "https://gec.karnataka.gov.in/gechassan/public/en"
)

COLLEGE_VISION = (
    "To reach the unreached by making quality engineering and technical "
    "education accessible, affordable, and impactful for students from "
    "rural, diverse, and economically weaker backgrounds."
)

COLLEGE_MISSION_POINTS = [
    "Deliver equitable, merit-based B.E. education under KCET and VTU standards.",
    "Build practical engineering competence through laboratories, projects, and skill training.",
    "Nurture ethical values, leadership qualities, and career readiness.",
    "Engage with regional industry and communities via technical workshops and seminars.",
]

THIRD_YEAR_FEES = "₹36,010"

DEPARTMENTS = [
    {
        "code": "CSE",
        "name": "Computer Science and Engineering",
        "degree": "B.E.",
        "summary": "Core computing, algorithms, software systems, and modern application engineering.",
    },
    {
        "code": "AIML",
        "name": "Artificial Intelligence and Machine Learning",
        "degree": "B.E.",
        "summary": "AI, data visualization, distributed computing, and intelligent systems (HOD: Shylaja N S).",
    },
    {
        "code": "ECE",
        "name": "Electronics and Communication Engineering",
        "degree": "B.E.",
        "summary": "VLSI, embedded systems, communication networks, and signal processing.",
    },
    {
        "code": "ME",
        "name": "Mechanical Engineering",
        "degree": "B.E.",
        "summary": "Design, thermal engineering, manufacturing processes, and CAD/CAM labs.",
    },
    {
        "code": "CE",
        "name": "Civil Engineering",
        "degree": "B.E.",
        "summary": "Structural analysis, geotechnical engineering, surveying, and sustainable infrastructure.",
    },
    {
        "code": "BS",
        "name": "Basic Sciences",
        "degree": "Foundation",
        "summary": "Engineering Mathematics, Applied Physics, and Chemistry supporting first-year B.E.",
    },
]

CAMPUS_HIGHLIGHTS = [
    {
        "label": "Institution Type",
        "value": "Govt. of Karnataka (DTE)",
    },
    {
        "label": "Admissions",
        "value": "Merit-based via KCET / KEA",
    },
    {
        "label": "Programs",
        "value": "5 B.E. Branches + Basic Sciences",
    },
    {
        "label": "Official Email",
        "value": COLLEGE_EMAIL,
    },
]

FACULTY = [
    "Shylaja N S",
    "Deeksha",
    "Shirshika",
    "Sahana",
    "Chiranth",
    "Likith",
]

SUBJECTS = [
    "Software Engineering and Project Management",
    "Computer Network",
    "Theory of Computation",
    "Data Visualization",
    "Distributed System",
    "Environmental Studies and E-Waste Management",
    "Research Methodology",
]

EVENTS = {
    "Freshers Day": "September",
    "Kannada Rajyotsava": "November",
    "Avishkaar & Inter-College Hackathons": "Annual",
    "College Fest": "April",
    "Project & Innovation Expo": "May",
    "Farewell Day": "June",
}

EVENT_DETAILS = [
    {
        "id": "freshers-day",
        "title": "Freshers Day",
        "month": "September",
        "short_month": "SEP",
        "category": "Campus Welcome",
        "summary": "Warm welcome celebration introducing first-year B.E. students to campus life, departments, clubs, and senior peers.",
        "highlights": [
            "Welcome address by the Principal & HODs",
            "Student cultural performances and ice-breaker sessions",
            "Introduction to technical clubs and student welfare support",
        ],
    },
    {
        "id": "kannada-rajyotsava",
        "title": "Kannada Rajyotsava",
        "month": "November",
        "short_month": "NOV",
        "category": "Cultural",
        "summary": "Annual celebration honoring Karnataka statehood, heritage, literature, and student cultural talent.",
        "highlights": [
            "Flag hoisting and traditional cultural showcase",
            "Student music, folk arts, and literary competitions",
            "Campus-wide faculty and student participation",
        ],
    },
    {
        "id": "avishkaar-hackathon",
        "title": "Avishkaar & Inter-College Hackathons",
        "month": "Annual",
        "short_month": "TECH",
        "category": "Hackathon",
        "summary": "High-energy 24-hour coding sprints and innovation challenges—highlighted by GEC Hassan's 1st Place (₹35,000) win at Avishkaar Tech Fest 2026!",
        "highlights": [
            "AI/ML, Smart Campus, IoT, and Full-Stack problem tracks",
            "Hands-on prototyping, mentoring, and live jury pitches",
            "Prepares student teams for SIH and national hackathons",
        ],
    },
    {
        "id": "college-fest",
        "title": "College Fest",
        "month": "April",
        "short_month": "APR",
        "category": "Annual Fest",
        "summary": "GEC Hassan's flagship cultural, literary, sports, and technical festival bringing every department together.",
        "highlights": [
            "Inter-departmental technical quizzes and coding contests",
            "Stage performances, music, and athletic tournaments",
            "Awards and recognition for student achievers",
        ],
    },
    {
        "id": "project-expo",
        "title": "Project & Innovation Expo",
        "month": "May",
        "short_month": "MAY",
        "category": "Innovation",
        "summary": "Showcase of engineering prototypes, AI software solutions, and final-year capstone projects.",
        "highlights": [
            "Live project demonstrations across CSE, AIML, ECE, ME, and CE",
            "Faculty and industry mentor evaluation",
            "Recognition for best innovative prototypes",
        ],
    },
    {
        "id": "farewell-day",
        "title": "Farewell Day",
        "month": "June",
        "short_month": "JUN",
        "category": "Campus Life",
        "summary": "Heartfelt send-off for graduating final-year B.E. students celebrating memories and future journeys.",
        "highlights": [
            "Graduating batch reflections and appreciation",
            "Cultural tributes by junior batches",
            "Alumni networking and campus keepsakes",
        ],
    },
]

ADMISSION_DOCUMENTS = [
    "Aadhaar Card",
    "BPL Card, if applicable",
    "Caste and Income Certificate, if applicable",
    "2nd PUC Marks Card",
    "10th Marks Card",
]

KCET_BRANCH_SUGGESTIONS = [
    {
        "code": "CSE",
        "name": "Computer Science and Engineering",
        "interest": "software",
        "gm_min_rank": 45000,
        "gm_max_rank": 78000,
        "rank_range_label": "~45,000 – 78,000 (GM)",
        "career_focus": "Software engineering, cloud systems, full-stack development, and IT placements.",
    },
    {
        "code": "AIML",
        "name": "Artificial Intelligence and Machine Learning",
        "interest": "ai",
        "gm_min_rank": 40000,
        "gm_max_rank": 88000,
        "rank_range_label": "~40,000 – 88,000 (GM)",
        "career_focus": "AI engineering, machine learning, data visualization, and intelligent automation.",
    },
    {
        "code": "ECE",
        "name": "Electronics and Communication Engineering",
        "interest": "electronics",
        "gm_min_rank": 56000,
        "gm_max_rank": 112900,
        "rank_range_label": "~56,000 – 1,12,900 (GM)",
        "career_focus": "VLSI, embedded IoT systems, telecommunications, and software/IT roles.",
    },
    {
        "code": "ME",
        "name": "Mechanical Engineering",
        "interest": "mechanical",
        "gm_min_rank": 149000,
        "gm_max_rank": 178600,
        "rank_range_label": "~1,49,000 – 1,78,600 (GM)",
        "career_focus": "Design, manufacturing, robotics/CAD, automotive, and core engineering.",
    },
    {
        "code": "CE",
        "name": "Civil Engineering",
        "interest": "civil",
        "gm_min_rank": 147000,
        "gm_max_rank": 243500,
        "rank_range_label": "~1,47,000 – 2,43,500 (GM)",
        "career_focus": "Structural design, infrastructure projects, smart cities, and government engineering services.",
    },
]

KCET_COUNSELLING_STEPS = [
    "Complete KEA document verification with original 10th/2nd PUC marks cards, Aadhaar, and category/SNQ certificates.",
    "During KEA Option Entry, order preferred GEC Hassan branches (CSE, AIML, ECE, ME, CE) carefully from top choice downward.",
    "Review Mock Allotment results closely and reorder options before final locking for Round 1, Round 2, and Extended Round.",
    "Check SNQ (Supernumerary Quota) and Government of Karnataka scholarship/fee reimbursement eligibility during reporting.",
]

PLACEMENT_OFFICER = "Mr. Annaiah H."

PLACEMENT_COMPANIES = [
    "Infosys",
    "TCS",
    "Wipro",
    "Accenture",
    "HCL",
    "Oracle",
    "L&T",
    "SLK Software",
    "Amazon",
]

PLACEMENT_MODULES = [
    {
        "title": "Aptitude & Employability Prep",
        "detail": "Structured quantitative aptitude, logical reasoning, and CoCubes assessment readiness starting from the 3rd year.",
    },
    {
        "title": "Communication Skill Training Lab",
        "detail": "Dedicated communication lab sessions, group discussions, resume clinics, and HR mock interviews.",
    },
    {
        "title": "Coding & Technical Readiness",
        "detail": "Programming drills, core CS/ECE/Engineering interview prep, seminar halls, and online test labs.",
    },
    {
        "title": "Internships & Industry Tie-ups",
        "detail": "Practical skill training, guest seminars, and regional tie-ups including GTTC Hassan initiatives.",
    },
]

HACKATHON_TRACKS = [
    {
        "title": "AI & Machine Learning",
        "detail": "Intelligent assistants, predictive analytics, computer vision, and generative AI solutions.",
    },
    {
        "title": "Smart Campus & Full-Stack Web",
        "detail": "Student portals, grievance automation, campus resource tools, and scalable web apps.",
    },
    {
        "title": "IoT, Robotics & Embedded Tech",
        "detail": "Hardware prototypes, sensor networks, automation, and sustainable engineering builds.",
    },
    {
        "title": "Cloud & Cybersecurity",
        "detail": "Secure authentication, resilient APIs, distributed systems, and privacy-first architecture.",
    },
]

HACKATHON_OPPORTUNITIES = [
    "Avishkaar Tech Fest Hackathons (JNNCE) — GEC Hassan won 1st Place & ₹35,000 in 2026!",
    "Smart India Hackathon (SIH) — National problem-solving sprints via campus internal selection.",
    "VTU & Inter-Collegiate Coding Contests — Team-based algorithmic and full-stack competitions.",
    "Annual Department Project Expos — Prototype showcases across CSE, AIML, ECE, ME, and CE.",
]

ALLOWED_COMPLAINT_CATEGORIES = {
    "Academic",
    "Examination",
    "Hostel",
    "Library",
    "Transport",
    "Infrastructure",
    "Faculty",
    "Other",
}

ALLOWED_NOTIFICATION_CATEGORIES = [
    "General",
    "Examination",
    "Admission",
    "Events",
    "Placement",
    "Urgent",
]

ALLOWED_WINNER_CATEGORIES = [
    "Academic",
    "Technical",
    "Sports",
    "Cultural",
    "Placement",
    "Innovation",
]

DEFAULT_NOTIFICATIONS = [
    (
        "Official Circulars & Portal Updates",
        "Stay updated with campus announcements, VTU exam timetables, and department circulars posted here and on the official GEC Hassan portal.",
        "General",
    ),
    (
        "KCET & Admission Document Verification",
        "Prospective students should keep Aadhaar Card, 10th & 2nd PUC marks cards, and applicable category/income certificates ready as per KEA schedules.",
        "Admission",
    ),
    (
        "VTU Examination & Revaluation Notices",
        "Students are advised to check VTU notifications and department notice boards regularly for internal assessment and semester exam schedules.",
        "Examination",
    ),
    (
        "Avishkaar Hackathon Win & Upcoming Tech Events",
        "Congratulations to our GEC Hassan student team for winning 1st Place (₹35,000) at Avishkaar Tech Fest 2026! Explore upcoming hackathons and campus events.",
        "Events",
    ),
]

DEFAULT_WINNERS = [
    (
        "1st Place — Avishkaar Tech Fest 2026 Hackathon (₹35,000)",
        "GEC Hassan Student Team",
        "Avishkaar Tech Fest 2026 (JNNCE)",
        "Technical",
        "2026",
        "GEC Hassan team winning First Place and ₹35,000 cash prize at the Avishkaar Tech Fest 2026 Hackathon.",
        "avishkaar_hackathon_award.jpg",
    ),
    (
        "Avishkaar Hackathon 1st Place — Campus Felicitation",
        "GEC Hassan Hackathon Winners",
        "GEC Hassan & Avishkaar Tech Fest 2026",
        "Academic",
        "2026",
        "Department trophy and achievement certificate presentation celebrating the GEC Hassan winning team.",
        "avishkaar_campus_felicitation.jpg",
    ),
    (
        "GEC Hassan Achievers & Tech Team",
        "GEC Hassan Students",
        "Campus Tech & Innovation Team",
        "Innovation",
        "2026",
        "Student achievers and hackathon participants representing Government Engineering College Hassan.",
        "gec_hackathon_team.jpg",
    ),
]


# ==================================================
# DATABASE
# ==================================================

def get_db_connection():
    """Return a SQLite connection configured with dict-like Row access."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def seed_default_data(conn):
    """Seed initial notifications and sample winners once using app_meta flags."""
    seeded_notices = conn.execute(
        "SELECT value FROM app_meta WHERE key = 'seeded_notifications_v1'"
    ).fetchone()

    if not seeded_notices:
        existing_count = conn.execute(
            "SELECT COUNT(*) FROM notifications"
        ).fetchone()[0]
        if existing_count == 0:
            conn.executemany(
                """
                INSERT INTO notifications (title, message, category, is_active)
                VALUES (?, ?, ?, 1)
                """,
                DEFAULT_NOTIFICATIONS,
            )
        conn.execute(
            "INSERT OR IGNORE INTO app_meta (key, value) VALUES ('seeded_notifications_v1', '1')"
        )

    seeded_event_v2 = conn.execute(
        "SELECT value FROM app_meta WHERE key = 'seeded_event_notice_v2'"
    ).fetchone()

    if not seeded_event_v2:
        has_event_notice = conn.execute(
            "SELECT COUNT(*) FROM notifications WHERE category = 'Events'"
        ).fetchone()[0]
        if has_event_notice == 0:
            event_notice = DEFAULT_NOTIFICATIONS[-1]
            conn.execute(
                """
                INSERT INTO notifications (title, message, category, is_active)
                VALUES (?, ?, ?, 1)
                """,
                event_notice,
            )
        conn.execute(
            "INSERT OR IGNORE INTO app_meta (key, value) VALUES ('seeded_event_notice_v2', '1')"
        )

    seeded_winners = conn.execute(
        "SELECT value FROM app_meta WHERE key = 'seeded_winners_v1'"
    ).fetchone()

    if not seeded_winners:
        available_samples = [
            row
            for row in DEFAULT_WINNERS
            if os.path.isfile(os.path.join(UPLOAD_FOLDER, row[6]))
        ]
        if available_samples:
            existing_winners = conn.execute(
                "SELECT COUNT(*) FROM winners"
            ).fetchone()[0]
            if existing_winners == 0:
                conn.executemany(
                    """
                    INSERT INTO winners (
                        title, winner_name, event_name,
                        category, achievement_date, description, image_filename
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    available_samples,
                )
            conn.execute(
                "INSERT OR IGNORE INTO app_meta (key, value) VALUES ('seeded_winners_v1', '1')"
            )


def ensure_complaint_schema_and_backfill(conn):
    """Safely migrate existing complaints rows and backfill tracking notifications."""
    columns = {
        row[1]
        for row in conn.execute("PRAGMA table_info(complaints)").fetchall()
    }
    if "tracking_code" not in columns:
        conn.execute("ALTER TABLE complaints ADD COLUMN tracking_code TEXT")
    if "admin_note" not in columns:
        conn.execute("ALTER TABLE complaints ADD COLUMN admin_note TEXT NOT NULL DEFAULT ''")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaint_notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER NOT NULL,
            tracking_code TEXT NOT NULL,
            recipient_email TEXT NOT NULL,
            status TEXT NOT NULL,
            message TEXT NOT NULL,
            email_sent INTEGER NOT NULL DEFAULT 0,
            is_read INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    existing = conn.execute(
        "SELECT id, email, category, status, tracking_code FROM complaints"
    ).fetchall()
    for row in existing:
        code = row["tracking_code"]
        if not code:
            code = f"GEC-2026-{row['id']:04d}"
            conn.execute(
                "UPDATE complaints SET tracking_code = ? WHERE id = ?",
                (code, row["id"]),
            )
        notif_count = conn.execute(
            "SELECT COUNT(*) FROM complaint_notifications WHERE complaint_id = ?",
            (row["id"],),
        ).fetchone()[0]
        if notif_count == 0:
            conn.execute(
                """
                INSERT INTO complaint_notifications (
                    complaint_id, tracking_code, recipient_email, status, message, email_sent, is_read
                )
                VALUES (?, ?, ?, ?, ?, 0, 1)
                """,
                (
                    row["id"],
                    code,
                    row["email"],
                    row["status"],
                    f"Complaint {code} ({row['category']}) current status: {row['status']}.",
                ),
            )


def create_database():
    """Create database tables, upload directory, and one-time default records."""
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            category TEXT NOT NULL,
            message TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            tracking_code TEXT,
            admin_note TEXT NOT NULL DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
#HELLO
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'General',
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS winners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            winner_name TEXT NOT NULL,
            event_name TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'Academic',
            achievement_date TEXT NOT NULL DEFAULT '',
            description TEXT NOT NULL DEFAULT '',
            image_filename TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS app_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    ensure_complaint_schema_and_backfill(conn)
    seed_default_data(conn)
    conn.commit()
    conn.close()


# ==================================================
# SECURITY & FILE HELPERS
# ==================================================

def get_csrf_token():
    """Return a session-bound CSRF token, generating one if needed."""
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def is_valid_csrf():
    """Check submitted CSRF token against the session token."""
    expected = session.get("_csrf_token")
    provided = request.form.get("csrf_token", "")
    return bool(expected and provided and secrets.compare_digest(expected, provided))


@app.context_processor
def inject_template_helpers():
    """Expose CSRF token helper to all Jinja templates."""
    return {"csrf_token": get_csrf_token}


def has_valid_image_signature(file_storage):
    """Verify common image magic bytes so non-image files cannot pose as photos."""
    pos = file_storage.stream.tell()
    header = file_storage.stream.read(16)
    file_storage.stream.seek(pos)

    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return True
    if header.startswith(b"\xff\xd8\xff"):
        return True
    if header.startswith((b"GIF87a", b"GIF89a")):
        return True
    if len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP":
        return True
    return False


def save_winner_image(file_storage):
    """Validate and save an uploaded winner photo, returning the stored filename."""
    if not file_storage or not file_storage.filename:
        return None, "Please select an image file to upload."

    safe_name = secure_filename(file_storage.filename)
    if "." not in safe_name:
        return None, "Invalid image filename."

    ext = safe_name.rsplit(".", 1)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        return None, "Allowed image formats: PNG, JPG, JPEG, WEBP, GIF."

    if not has_valid_image_signature(file_storage):
        return None, "Uploaded file does not appear to be a valid image."

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    unique_name = f"{uuid.uuid4().hex}_{safe_name}"
    dest_path = os.path.join(UPLOAD_FOLDER, unique_name)
    file_storage.save(dest_path)
    return unique_name, None


def delete_winner_image(filename):
    """Delete an uploaded winner image safely inside UPLOAD_FOLDER."""
    if not filename:
        return
    base_real = os.path.realpath(UPLOAD_FOLDER)
    target_real = os.path.realpath(os.path.join(UPLOAD_FOLDER, filename))
    if os.path.commonpath([base_real, target_real]) == base_real and os.path.isfile(target_real):
        os.remove(target_real)


def fetch_active_notifications(limit=None):
    """Fetch active notifications ordered newest first."""
    conn = get_db_connection()
    query = """
        SELECT * FROM notifications
        WHERE is_active = 1
        ORDER BY created_at DESC, id DESC
    """
    params = ()
    if limit is not None:
        query += " LIMIT ?"
        params = (limit,)
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def fetch_winners(limit=None):
    """Fetch winner entries ordered newest first."""
    conn = get_db_connection()
    query = """
        SELECT * FROM winners
        ORDER BY id DESC
    """
    params = ()
    if limit is not None:
        query += " LIMIT ?"
        params = (limit,)
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def send_optional_smtp_email(to_email, subject, body):
    """Send an email notification only when SMTP_HOST is explicitly configured."""
    smtp_host = os.environ.get("SMTP_HOST", "").strip()
    if not smtp_host or not to_email:
        return False

    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_password = os.environ.get("SMTP_PASSWORD", "").strip()
    smtp_from = os.environ.get("SMTP_FROM", smtp_user or COLLEGE_EMAIL).strip()

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = smtp_from
    msg["To"] = to_email
    msg.set_content(body)

    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=5) as server:
            if os.environ.get("SMTP_TLS", "1").lower() in ("1", "true", "yes"):
                server.starttls()
            if smtp_user and smtp_password:
                server.login(smtp_user, smtp_password)
            server.send_message(msg)
        return True
    except OSError:
        return False


def record_complaint_notification(
    conn,
    complaint_id,
    tracking_code,
    recipient_email,
    status,
    message,
    is_read=0,
):
    """Record a complaint notification in SQLite and optionally dispatch SMTP email."""
    subject = f"[{COLLEGE_NAME}] Complaint Update ({tracking_code}) — {status}"
    email_sent = 1 if send_optional_smtp_email(recipient_email, subject, message) else 0
    conn.execute(
        """
        INSERT INTO complaint_notifications (
            complaint_id, tracking_code, recipient_email, status, message, email_sent, is_read
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (complaint_id, tracking_code, recipient_email, status, message, email_sent, is_read),
    )


def suggest_kcet_branches(rank=None, interest="all", category="gm"):
    """Suggest GEC Hassan B.E. branches based on approximate historical KCET trends."""
    normalized_interest = (interest or "all").strip().lower()
    normalized_category = (category or "gm").strip().lower()

    results = []
    for branch in KCET_BRANCH_SUGGESTIONS:
        if normalized_interest != "all" and branch["interest"] != normalized_interest:
            continue

        fit_label = "Reference Range"
        if rank is not None:
            if normalized_category == "reserved":
                # Reserved category closing ranks typically extend beyond GM ranges
                if rank <= branch["gm_max_rank"] * 1.45:
                    fit_label = "Strong / Likely Fit (Check Category Cutoff)"
                elif rank <= branch["gm_max_rank"] * 2.1:
                    fit_label = "Possible in Later Rounds"
                else:
                    fit_label = "Include as Higher Preference / Verify KEA Cutoff"
            else:
                if rank <= branch["gm_min_rank"]:
                    fit_label = "Strong Chance (Within Historical GM Range)"
                elif rank <= branch["gm_max_rank"]:
                    fit_label = "Competitive Fit (Mock / Round 2–3 Range)"
                else:
                    fit_label = "Reach Option (Check Extended Round / Category)"

        results.append({
            "code": branch["code"],
            "name": branch["name"],
            "rank_range_label": branch["rank_range_label"],
            "career_focus": branch["career_focus"],
            "fit_label": fit_label,
        })

    return {
        "suggestions": results,
        "counselling_steps": KCET_COUNSELLING_STEPS,
        "disclaimer": (
            "Approximate historical General Merit (GM) KCET closing rank ranges are shown for guidance only. "
            "Reserved category cutoffs vary; confirm official current-year cutoffs on KEA (cetonline.karnataka.gov.in)."
        ),
    }
    conn.close()
    return rows


# ==================================================
# CHATBOT HELPER
# ==================================================

def contains_any(message, phrases):
    """Match whole words/phrases using regex boundaries to avoid substring false positives."""
    for phrase in phrases:
        pattern = r"\b" + re.escape(phrase) + r"\b"
        if re.search(pattern, message):
            return True
    return False


# ==================================================
# CHATBOT RESPONSE ENGINE
# ==================================================

def get_bot_reply(message):
    """Generate a rule-based chatbot reply enriched with live notices and winners."""
    message = message.lower().strip()
    message = re.sub(r"[^a-z0-9₹ ]", " ", message)
    message = re.sub(r"\s+", " ", message).strip()

    if not message:
        return "Please enter your question."

    # COMPLAINT TRACKING & NOTIFICATIONS (checked before general notice board)

    if contains_any(message, [
        "complaint",
        "complaints",
        "complaint status",
        "complaint notification",
        "complaint notifications",
        "track complaint",
        "tracking id",
        "grievance",
    ]):
        return (
            "Student Complaint & Notification System:\n\n"
            "• Submit a concern in the Complaints section to receive a unique Tracking ID (e.g., GEC-2026-0001).\n"
            "• Automatic notification logs are generated on submission and whenever the Admin updates status (Pending, In Progress, Resolved) or adds remarks.\n"
            "• Use the 'Track Complaint & Notifications' box in the Complaints section with your Tracking ID or email to view live updates."
        )

    # NOTIFICATIONS / NOTICES / ANNOUNCEMENTS (LIVE FROM DB)

    if contains_any(message, [
        "notice",
        "notices",
        "notification",
        "notifications",
        "announcement",
        "announcements",
        "circular",
        "circulars",
        "latest updates",
        "updates",
        "news",
    ]):
        notices = fetch_active_notifications(limit=5)
        if not notices:
            return (
                "There are currently no active notices on the college notice board. "
                f"You can also check the official portal at {COLLEGE_WEBSITE}."
            )
        lines = [
            f"• [{item['category']}] {item['title']}: {item['message']}"
            for item in notices
        ]
        return (
            "Here are the latest active college notices:\n\n"
            + "\n".join(lines)
            + "\n\nCheck the Notice Board section on this page for full details."
        )

    # WINNERS / ACHIEVEMENTS / PHOTOS (LIVE FROM DB)

    if contains_any(message, [
        "winner",
        "winners",
        "achievement",
        "achievements",
        "award",
        "awards",
        "prize",
        "prizes",
        "trophy",
        "trophies",
        "winner photos",
        "photos",
        "photo",
        "gallery",
    ]):
        winners = fetch_winners(limit=5)
        if not winners:
            return (
                "No winner entries have been published in the gallery yet. "
                "Administrators can upload winner photos from the Admin Dashboard."
            )
        lines = [
            f"• {item['title']} — {item['winner_name']} ({item['event_name']}, {item['category']})"
            for item in winners
        ]
        return (
            "Recent college winners and achievements:\n\n"
            + "\n".join(lines)
            + "\n\nScroll to the Winners & Achievements gallery to view the photos."
        )

    # VISION / MISSION / MOTTO

    if contains_any(message, [
        "vision",
        "mission",
        "motto",
        "objective",
        "reach the unreached",
        "aim of college",
    ]):
        return (
            f"Motto: \"{COLLEGE_MOTTO}\"\n\n"
            f"Vision: {COLLEGE_VISION}\n\n"
            "Mission highlights:\n"
            + "\n".join(f"• {point}" for point in COLLEGE_MISSION_POINTS)
        )

    # COLLEGE NAME

    if contains_any(message, [
        "college name",
        "name of college",
        "which college",
        "about college",
        "gec hassan",
    ]):
        return (
            f"{COLLEGE_NAME} was established in {COLLEGE_ESTABLISHED} by the "
            "Government of Karnataka (Department of Technical Education). "
            f"Motto: \"{COLLEGE_MOTTO}\". Affiliated to {COLLEGE_AFFILIATION} "
            "and approved by AICTE."
        )

    # PRINCIPAL

    if contains_any(message, [
        "principal",
        "head of college",
        "who is the principal",
    ]):
        return f"The Principal of the college is {PRINCIPAL}."

    # AIML HOD

    if contains_any(message, [
        "aiml hod",
        "hod of aiml",
        "aiml head",
        "head of aiml",
        "who is the hod",
        "hod",
    ]):
        return f"The AIML HOD is {AIML_HOD}."

    # STUDENT WELFARE

    if contains_any(message, [
        "student welfare",
        "welfare officer",
        "student welfare officer",
    ]):
        return f"The Student Welfare Officer is {STUDENT_WELFARE}."

    # FACULTY

    if contains_any(message, [
        "faculty",
        "faculties",
        "teaching staff",
        "teachers",
        "lecturers",
        "aiml staff",
        "faculty names",
        "staff names",
    ]):
        return (
            "The AIML faculty members listed in the college information are:\n\n"
            + "\n".join(f"• {name}" for name in FACULTY)
        )

    # COLLEGE TIMING

    if contains_any(message, [
        "college timing",
        "college timings",
        "college time",
        "working hours",
        "college open",
        "college closing time",
    ]):
        return f"The college timing is {COLLEGE_TIMING}."

    # LIBRARY FACILITIES (checked before general library timing)

    if contains_any(message, [
        "library facilities",
        "library facility",
        "library resources",
        "library books",
        "digital library",
        "e journals",
        "online library",
        "opac",
    ]):
        return (
            "The library provides engineering learning resources, book collections, "
            "an Online Public Access Catalogue (OPAC), automated library services, "
            "and access to VTU Consortium e-resources. Contact the librarian for access details."
        )

    # LIBRARY TIMING

    if contains_any(message, [
        "library",
        "library timing",
        "library timings",
        "library hours",
        "library closing time",
    ]):
        return f"The library timing is {LIBRARY_TIMING}."

    # HOSTEL (checked before general fee)

    if contains_any(message, [
        "hostel",
        "hostel facility",
        "hostel fees",
        "accommodation",
    ]):
        return (
            "For hostel availability, eligibility, fees and accommodation rules, "
            "please contact the college office or Student Welfare section."
        )

    # SCHOLARSHIP (checked before general fee)

    if contains_any(message, [
        "scholarship",
        "scholarships",
        "fee reimbursement",
        "bpl scholarship",
        "government scholarship",
    ]):
        return (
            "Students may be eligible for Government of Karnataka scholarships or "
            "fee reimbursement depending on the applicable scheme. "
            "Please contact the Student Welfare Officer for current details."
        )

    # THIRD YEAR FEES

    if contains_any(message, [
        "fee",
        "fees",
        "third year fee",
        "3rd year fee",
        "third year fees",
        "3rd year fees",
        "engineering fee",
    ]):
        return (
            f"The third-year fee provided in the college information is {THIRD_YEAR_FEES}. "
            "For other years or categories, please contact the college office."
        )

    # SUBJECTS

    if contains_any(message, [
        "subjects",
        "subject names",
        "syllabus",
        "third year subjects",
        "3rd year subjects",
        "what do students study",
        "which subjects",
    ]):
        return (
            "The subjects listed in the college information are:\n\n"
            + "\n".join(f"• {subject}" for subject in SUBJECTS)
        )

    # HACKATHONS & INNOVATION

    if contains_any(message, [
        "hackathon",
        "hackathons",
        "hackthon",
        "hackthons",
        "avishkaar",
        "smart india hackathon",
        "sih",
        "coding competition",
        "project expo",
    ]):
        return (
            "Hackathons & Innovation at GEC Hassan:\n\n"
            "• Highlight: GEC Hassan students won 1st Place (₹35,000) at the Avishkaar Tech Fest 2026 Hackathon (JNNCE)!\n"
            "• Focus Tracks: AI & Machine Learning, Smart Campus & Full-Stack Web, IoT & Robotics, Cloud & Cybersecurity.\n"
            "• Opportunities: Smart India Hackathon (SIH), VTU & Inter-Collegiate Hackathons, and Department Project Expos.\n\n"
            "Check the Hackathons & Winners sections on this page to see photos and preparation tips."
        )

    # INDIVIDUAL EVENTS

    for event, month in EVENTS.items():
        if contains_any(message, [event.lower()]):
            return (
                f"{event} is generally celebrated in {month}. "
                "Please check the Notice Board for the exact date."
            )

    # EVENTS

    if contains_any(message, [
        "events",
        "event",
        "college events",
        "festivals",
        "college functions",
        "annual events",
        "cultural events",
    ]):
        return (
            "The college events and their months are:\n\n"
            + "\n".join(f"• {event} – {month}" for event, month in EVENTS.items())
            + "\n\nExact dates are announced by the college."
        )

    # ADMISSION DOCUMENTS (checked before general admission process)

    if contains_any(message, [
        "documents",
        "required documents",
        "admission documents",
        "documents for admission",
        "what documents",
        "certificate required",
        "admission certificate",
    ]):
        return (
            "The admission document checklist provided is:\n\n"
            + "\n".join(f"• {document}" for document in ADMISSION_DOCUMENTS)
            + "\n\nSome documents depend on your admission category. "
            "Confirm the current year's official requirements with KEA."
        )

    # KCET SUGGESTION & CUTOFF GUIDANCE (checked before general admission process)

    if contains_any(message, [
        "kcet",
        "kcet suggestion",
        "kcet rank",
        "cutoff",
        "cut off",
        "option entry",
        "mock allotment",
        "which branch",
        "snq",
        "counselling",
        "counseling",
    ]):
        branch_lines = [
            f"• {b['code']} ({b['name']}): {b['rank_range_label']}"
            for b in KCET_BRANCH_SUGGESTIONS
        ]
        return (
            "KCET Admission & Branch Suggestions for GEC Hassan (approx. GM historical trends):\n\n"
            + "\n".join(branch_lines)
            + "\n\nTips: Use KEA Option Entry priority order carefully, verify Mock Allotment, and check SNQ/category eligibility. "
            "Use the interactive KCET Branch Suggestion tool in the Admission section or verify current-year cutoffs on KEA."
        )

    # ADMISSION PROCESS

    if contains_any(message, [
        "admission",
        "admissions",
        "how to join",
        "how to apply",
        "eligibility",
        "engineering admission",
        "cet",
        "kea",
        "intake",
        "seats",
    ]):
        return (
            "Admissions to Government Engineering College Hassan follow the "
            "Karnataka Examinations Authority (KEA / KCET) merit-based counselling process. "
            "Use the interactive KCET Suggestion helper in the Admission section to explore branches "
            "by rank and interest, and verify official dates on the KEA portal."
        )

    # PLACEMENT CELL (checked before general placement companies)

    if contains_any(message, [
        "placement cell",
        "training placement",
        "training and placement",
        "placement officer",
        "tpo",
        "internship",
        "internships",
    ]):
        return (
            f"The Training & Placement Cell is led by Placement Officer {PLACEMENT_OFFICER}. "
            "Facilities include a Communication Skill Training Lab, CoCubes employability assessments, "
            "seminar halls, online test labs, coding/aptitude prep starting in 3rd year, and industry tie-ups like GTTC Hassan."
        )

    # INTERVIEW SUPPORT (checked before general placement companies)

    if contains_any(message, [
        "interview",
        "interview preparation",
        "placement preparation",
        "aptitude",
        "technical interview",
        "resume",
        "mock interview",
        "career guidance",
    ]):
        return (
            "Training & Placement preparation modules include:\n\n"
            "• Quantitative aptitude and logical reasoning (with CoCubes practice)\n"
            "• Computer programming and technical subject prep\n"
            "• Communication Skill Training Lab & group discussions\n"
            "• Resume clinics, HR & technical mock interviews\n\n"
            f"Contact Placement Officer {PLACEMENT_OFFICER} / Training & Placement Cell for schedules."
        )

    # PLACEMENT COMPANIES

    if contains_any(message, [
        "placement",
        "placements",
        "companies",
        "recruitment",
        "which companies",
        "companies visit",
        "placement companies",
        "recruiters",
    ]):
        return (
            "Recruiters and industry partners associated with GEC Hassan placement drives include:\n\n"
            + "\n".join(f"• {company}" for company in PLACEMENT_COMPANIES)
            + f"\n\nPlacement Officer: {PLACEMENT_OFFICER}. Recruitment participation varies by year; "
            "contact the Training & Placement Cell for active drive schedules."
        )

    # EXAMINATIONS

    if contains_any(message, [
        "exam",
        "exams",
        "examination",
        "examinations",
        "exam timetable",
        "time table",
        "results",
        "internal marks",
        "semester",
        "revaluation",
    ]):
        return (
            "For examination timetables, internal assessment, semester results, and "
            "revaluation, please check the Notice Board, latest VTU notifications, "
            "or contact your department."
        )

    # COLLEGE HISTORY

    if contains_any(message, [
        "history",
        "established",
        "establishment",
        "when started",
        "year of establishment",
    ]):
        return (
            f"{COLLEGE_NAME} was established in {COLLEGE_ESTABLISHED} by the "
            "Government of Karnataka. It is affiliated with Visvesvaraya Technological "
            "University (VTU), Belagavi, and approved by AICTE."
        )

    # AFFILIATION

    if contains_any(message, [
        "affiliation",
        "affiliated",
        "vtu",
        "university",
        "aicte",
        "approval",
    ]):
        return (
            f"{COLLEGE_NAME} is affiliated with {COLLEGE_AFFILIATION} "
            "and approved by AICTE."
        )

    # DEPARTMENTS / BRANCHES

    if contains_any(message, [
        "departments",
        "department",
        "branches",
        "branch",
        "engineering branches",
        "which branches",
        "courses",
        "courses offered",
        "programs",
        "basic sciences",
    ]):
        dept_lines = [
            f"• {d['name']} ({d['code']}) — {d['degree']}"
            for d in DEPARTMENTS
        ]
        return (
            "Departments at Government Engineering College Hassan:\n\n"
            + "\n".join(dept_lines)
            + "\n\nPlease contact the college office for current sanctioned intake details."
        )

    # CAMPUS FACILITIES

    if contains_any(message, [
        "facilities",
        "campus facilities",
        "infrastructure",
        "college infrastructure",
        "laboratory",
        "laboratories",
        "computer lab",
        "internet facility",
        "campus",
    ]):
        return (
            "Campus facilities include department laboratories, computer centers, "
            "library with OPAC & VTU Consortium e-resources, internet connectivity, "
            "Student Welfare support, and the Training & Placement Cell."
        )

    # EMERGENCY

    if contains_any(message, [
        "emergency",
        "emergency contact",
        "urgent help",
        "emergency number",
        "accident",
        "medical emergency",
    ]):
        return (
            "For urgent assistance on campus, contact the college office "
            f"at {COLLEGE_PHONE} or approach the college administration. "
            "For immediate emergencies in India, call 112."
        )

    # CONTACT INFORMATION

    if contains_any(message, [
        "contact",
        "college phone",
        "college number",
        "office number",
        "phone number",
        "phone",
        "fax",
        "email",
        "email address",
        "college email",
        "college address",
        "address",
        "college location",
        "location",
        "where is college",
    ]):
        return (
            f"College: {COLLEGE_NAME}\n"
            f"Address: {COLLEGE_ADDRESS}\n"
            f"Phone: {COLLEGE_PHONE} | Fax: {COLLEGE_FAX}\n"
            f"Email: {COLLEGE_EMAIL} / {COLLEGE_ALT_EMAIL}\n"
            f"Website: {COLLEGE_WEBSITE}"
        )

    # WEBSITE

    if contains_any(message, [
        "website",
        "official website",
        "college portal",
        "college web",
        "portal",
    ]):
        return f"Visit the official college portal:\n{COLLEGE_WEBSITE}"

    # GREETING (checked after specific intents so "hi what are the notices" answers directly)

    if contains_any(message, [
        "hello",
        "hi",
        "hey",
        "good morning",
        "good afternoon",
        "good evening",
    ]):
        return (
            f"Hello! Welcome to {COLLEGE_NAME}. "
            "I am your college virtual assistant. You can ask me about "
            "departments, vision & mission, latest notices, winner achievements, "
            "timings, fees, admissions, or placements. How can I assist you today?"
        )

    # THANK YOU

    if contains_any(message, ["thank", "thanks", "thank you"]):
        return (
            "You're welcome! I am happy to help. "
            "Feel free to ask another college-related question."
        )

    # GOODBYE

    if contains_any(message, ["bye", "goodbye", "see you"]):
        return (
            f"Thank you for contacting {COLLEGE_NAME}. "
            "Have a great day!"
        )

    # UNKNOWN QUESTION

    return (
        "Sorry, I don't have that information in my current college "
        "database. Please check the Notice Board, contact the concerned department, "
        f"or reach the college office at {COLLEGE_PHONE} / {COLLEGE_EMAIL}."
    )


# ==================================================
# ADMIN LOGIN DECORATOR
# ==================================================

def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


# ==================================================
# ERROR HANDLERS
# ==================================================

@app.errorhandler(413)
def handle_large_upload(_error):
    flash("Uploaded file is too large. Maximum allowed size is 5 MB.", "error")
    if session.get("admin_logged_in"):
        return redirect(url_for("admin") + "#winners-panel")
    return redirect(url_for("home"))


# ==================================================
# HOME PAGE & PUBLIC API
# ==================================================

@app.route("/")
def home():
    notices = fetch_active_notifications()
    winners = fetch_winners()
    featured_event_notice = next(
        (item for item in notices if item["category"] == "Events"),
        notices[0] if notices else None,
    )
    return render_template(
        "index.html",
        college={
            "name": COLLEGE_NAME,
            "motto": COLLEGE_MOTTO,
            "established": COLLEGE_ESTABLISHED,
            "affiliation": COLLEGE_AFFILIATION,
            "timing": COLLEGE_TIMING,
            "library_timing": LIBRARY_TIMING,
            "principal": PRINCIPAL,
            "aiml_hod": AIML_HOD,
            "student_welfare": STUDENT_WELFARE,
            "address": COLLEGE_ADDRESS,
            "phone": COLLEGE_PHONE,
            "fax": COLLEGE_FAX,
            "email": COLLEGE_EMAIL,
            "alt_email": COLLEGE_ALT_EMAIL,
            "website": COLLEGE_WEBSITE,
            "fees": THIRD_YEAR_FEES,
            "vision": COLLEGE_VISION,
            "mission_points": COLLEGE_MISSION_POINTS,
        },
        departments=DEPARTMENTS,
        campus_highlights=CAMPUS_HIGHLIGHTS,
        faculty=FACULTY,
        subjects=SUBJECTS,
        events=EVENTS,
        event_details=EVENT_DETAILS,
        featured_event_notice=featured_event_notice,
        admission_documents=ADMISSION_DOCUMENTS,
        kcet_branches=KCET_BRANCH_SUGGESTIONS,
        kcet_steps=KCET_COUNSELLING_STEPS,
        placement_officer=PLACEMENT_OFFICER,
        placement_companies=PLACEMENT_COMPANIES,
        placement_modules=PLACEMENT_MODULES,
        hackathon_tracks=HACKATHON_TRACKS,
        hackathon_opportunities=HACKATHON_OPPORTUNITIES,
        notifications=notices,
        winners=winners,
    )


@app.route("/api/kcet-suggest", methods=["GET"])
def api_kcet_suggest():
    raw_rank = request.args.get("rank", "").strip()
    interest = request.args.get("interest", "all").strip()
    category = request.args.get("category", "gm").strip()

    rank = None
    if raw_rank:
        try:
            rank = int(raw_rank)
            if rank <= 0:
                return jsonify({"error": "Please enter a positive KCET rank."}), 400
        except ValueError:
            return jsonify({"error": "KCET rank must be a whole number."}), 400

    return jsonify(suggest_kcet_branches(rank=rank, interest=interest, category=category))


@app.route("/api/complaint-status", methods=["GET"])
def api_complaint_status():
    tracking_code = request.args.get("tracking_code", "").strip().upper()
    email = request.args.get("email", "").strip().lower()

    if not tracking_code and not email:
        return jsonify({
            "error": "Enter your Tracking ID (e.g., GEC-2026-0001) or registered email."
        }), 400

    conn = get_db_connection()
    if tracking_code and email:
        rows = conn.execute(
            """
            SELECT * FROM complaints
            WHERE UPPER(tracking_code) = ? AND LOWER(email) = ?
            ORDER BY id DESC
            """,
            (tracking_code, email),
        ).fetchall()
    elif email:
        rows = conn.execute(
            """
            SELECT * FROM complaints
            WHERE LOWER(email) = ?
            ORDER BY id DESC
            """,
            (email,),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT * FROM complaints
            WHERE UPPER(tracking_code) = ?
            ORDER BY id DESC
            """,
            (tracking_code,),
        ).fetchall()

    results = []
    include_student_name = bool(email)
    for row in rows:
        logs = conn.execute(
            """
            SELECT status, message, created_at
            FROM complaint_notifications
            WHERE complaint_id = ?
            ORDER BY id DESC
            """,
            (row["id"],),
        ).fetchall()
        results.append({
            "tracking_code": row["tracking_code"] or f"GEC-2026-{row['id']:04d}",
            "student_name": row["name"] if include_student_name else "Verified Reporter",
            "category": row["category"],
            "status": row["status"],
            "admin_note": row["admin_note"] or "",
            "created_at": row["created_at"],
            "notifications": [
                {
                    "status": log["status"],
                    "message": log["message"],
                    "created_at": log["created_at"],
                }
                for log in logs
            ],
        })

    conn.close()
    return jsonify({"complaints": results})


@app.route("/api/notifications", methods=["GET"])
def api_notifications():
    notices = fetch_active_notifications()
    return jsonify({
        "notifications": [
            {
                "id": item["id"],
                "title": item["title"],
                "message": item["message"],
                "category": item["category"],
                "created_at": item["created_at"],
            }
            for item in notices
        ]
    })


# ==================================================
# CHAT API
# ==================================================

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({"reply": "Please enter your question."}), 400

    if len(message) > 1000:
        return jsonify({"reply": "Please enter a shorter question."}), 400

    return jsonify({"reply": get_bot_reply(message)})


# ==================================================
# COMPLAINT SUBMISSION
# ==================================================

@app.route("/submit-complaint", methods=["POST"])
def submit_complaint():
    if not is_valid_csrf():
        flash("Session expired. Please try submitting again.", "error")
        return redirect(url_for("home") + "#complaint")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    category = request.form.get("category", "").strip()
    message = request.form.get("message", "").strip()

    if not all([name, email, category, message]):
        flash("Please fill in all fields.", "error")
        return redirect(url_for("home") + "#complaint")

    if len(name) > 100 or len(email) > 150:
        flash("Name or email exceeds maximum length.", "error")
        return redirect(url_for("home") + "#complaint")

    if category not in ALLOWED_COMPLAINT_CATEGORIES:
        flash("Please select a valid complaint category.", "error")
        return redirect(url_for("home") + "#complaint")

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        flash("Please enter a valid email address.", "error")
        return redirect(url_for("home") + "#complaint")

    if len(message) > 3000:
        flash("Complaint message is too long.", "error")
        return redirect(url_for("home") + "#complaint")

    conn = get_db_connection()
    cursor = conn.execute(
        """
        INSERT INTO complaints (name, email, category, message)
        VALUES (?, ?, ?, ?)
        """,
        (name, email, category, message),
    )
    complaint_id = cursor.lastrowid
    tracking_code = f"GEC-2026-{complaint_id:04d}"
    conn.execute(
        "UPDATE complaints SET tracking_code = ? WHERE id = ?",
        (tracking_code, complaint_id),
    )
    record_complaint_notification(
        conn,
        complaint_id,
        tracking_code,
        email,
        "Pending",
        f"Complaint {tracking_code} ({category}) received and queued for review.",
        is_read=0,
    )
    conn.commit()
    conn.close()

    flash(
        f"Your complaint has been submitted! Tracking ID: {tracking_code}. "
        "Track status updates in the Complaint Tracker below.",
        "success",
    )
    return redirect(url_for("home") + "#complaint")


# ==================================================
# ADMIN LOGIN
# ==================================================

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    if request.method == "POST":
        if not is_valid_csrf():
            flash("Invalid form session. Please try again.", "error")
            return render_template("login.html")

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if (
            secrets.compare_digest(username, ADMIN_USERNAME)
            and secrets.compare_digest(password, ADMIN_PASSWORD)
        ):
            session.clear()
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))

        flash("Invalid username or password.", "error")

    return render_template("login.html")


# ==================================================
# ADMIN DASHBOARD
# ==================================================

@app.route("/admin")
@admin_required
def admin():
    conn = get_db_connection()

    complaints = conn.execute(
        """
        SELECT * FROM complaints
        ORDER BY created_at DESC, id DESC
        """
    ).fetchall()

    notifications = conn.execute(
        """
        SELECT * FROM notifications
        ORDER BY created_at DESC, id DESC
        """
    ).fetchall()

    winners = conn.execute(
        """
        SELECT * FROM winners
        ORDER BY id DESC
        """
    ).fetchall()

    complaint_notifications = conn.execute(
        """
        SELECT * FROM complaint_notifications
        ORDER BY id DESC
        LIMIT 20
        """
    ).fetchall()

    unread_complaint_alerts = conn.execute(
        "SELECT COUNT(*) FROM complaint_notifications WHERE is_read = 0"
    ).fetchone()[0]

    conn.close()

    total = len(complaints)
    pending = sum(1 for item in complaints if item["status"] == "Pending")
    progress = sum(1 for item in complaints if item["status"] == "In Progress")
    resolved = sum(1 for item in complaints if item["status"] == "Resolved")
    active_notices = sum(1 for item in notifications if item["is_active"])

    return render_template(
        "admin.html",
        complaints=complaints,
        notifications=notifications,
        winners=winners,
        complaint_notifications=complaint_notifications,
        unread_complaint_alerts=unread_complaint_alerts,
        notification_categories=ALLOWED_NOTIFICATION_CATEGORIES,
        winner_categories=ALLOWED_WINNER_CATEGORIES,
        total=total,
        pending=pending,
        progress=progress,
        resolved=resolved,
        active_notices=active_notices,
        winners_count=len(winners),
    )


# ==================================================
# UPDATE COMPLAINT STATUS
# ==================================================

@app.route("/update-status/<int:complaint_id>", methods=["POST"])
@admin_required
def update_status(complaint_id):
    if not is_valid_csrf():
        flash("Invalid request token. Please try again.", "error")
        return redirect(url_for("admin") + "#complaints-panel")

    status = request.form.get("status", "")
    admin_note = request.form.get("admin_note", "").strip()[:500]
    allowed_statuses = ["Pending", "In Progress", "Resolved"]

    if status not in allowed_statuses:
        flash("Invalid status.", "error")
        return redirect(url_for("admin") + "#complaints-panel")

    conn = get_db_connection()
    row = conn.execute(
        "SELECT id, email, category, tracking_code FROM complaints WHERE id = ?",
        (complaint_id,),
    ).fetchone()

    if not row:
        conn.close()
        flash("Complaint not found.", "error")
        return redirect(url_for("admin") + "#complaints-panel")

    tracking_code = row["tracking_code"] or f"GEC-2026-{complaint_id:04d}"
    conn.execute(
        """
        UPDATE complaints
        SET status = ?,
            admin_note = CASE WHEN ? != '' THEN ? ELSE admin_note END
        WHERE id = ?
        """,
        (status, admin_note, admin_note, complaint_id),
    )
    note_suffix = f" Note: {admin_note}" if admin_note else ""
    record_complaint_notification(
        conn,
        complaint_id,
        tracking_code,
        row["email"],
        status,
        f"Complaint {tracking_code} ({row['category']}) updated to {status}.{note_suffix}",
        is_read=1,
    )
    conn.commit()
    conn.close()

    flash(
        f"Complaint {tracking_code} updated to {status} and student notification recorded.",
        "success",
    )

    return redirect(url_for("admin") + "#complaints-panel")


@app.route("/admin/complaint-notifications/mark-read", methods=["POST"])
@admin_required
def mark_complaint_notifications_read():
    if not is_valid_csrf():
        flash("Invalid request token. Please try again.", "error")
        return redirect(url_for("admin") + "#complaints-panel")

    conn = get_db_connection()
    conn.execute("UPDATE complaint_notifications SET is_read = 1 WHERE is_read = 0")
    conn.commit()
    conn.close()
    flash("Complaint alerts marked as read.", "success")
    return redirect(url_for("admin") + "#complaints-panel")


# ==================================================
# ADMIN: NOTIFICATIONS MANAGEMENT
# ==================================================

@app.route("/admin/notifications/add", methods=["POST"])
@admin_required
def add_notification():
    if not is_valid_csrf():
        flash("Invalid request token. Please try again.", "error")
        return redirect(url_for("admin") + "#notifications-panel")

    title = request.form.get("title", "").strip()
    category = request.form.get("category", "General").strip()
    message = request.form.get("message", "").strip()

    if not title or not message:
        flash("Please provide both a notice title and message.", "error")
        return redirect(url_for("admin") + "#notifications-panel")

    if len(title) > 150 or len(message) > 1500:
        flash("Notice title or message exceeds maximum length.", "error")
        return redirect(url_for("admin") + "#notifications-panel")

    if category not in ALLOWED_NOTIFICATION_CATEGORIES:
        category = "General"

    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO notifications (title, message, category, is_active)
        VALUES (?, ?, ?, 1)
        """,
        (title, message, category),
    )
    conn.commit()
    conn.close()

    flash("Notification published to the college notice board.", "success")
    return redirect(url_for("admin") + "#notifications-panel")


@app.route("/admin/notifications/<int:notification_id>/toggle", methods=["POST"])
@admin_required
def toggle_notification(notification_id):
    if not is_valid_csrf():
        flash("Invalid request token. Please try again.", "error")
        return redirect(url_for("admin") + "#notifications-panel")

    conn = get_db_connection()
    cursor = conn.execute(
        """
        UPDATE notifications
        SET is_active = CASE WHEN is_active = 1 THEN 0 ELSE 1 END
        WHERE id = ?
        """,
        (notification_id,),
    )
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        flash("Notification not found.", "error")
    else:
        flash("Notification visibility updated.", "success")

    return redirect(url_for("admin") + "#notifications-panel")


@app.route("/admin/notifications/<int:notification_id>/delete", methods=["POST"])
@admin_required
def delete_notification(notification_id):
    if not is_valid_csrf():
        flash("Invalid request token. Please try again.", "error")
        return redirect(url_for("admin") + "#notifications-panel")

    conn = get_db_connection()
    cursor = conn.execute(
        "DELETE FROM notifications WHERE id = ?",
        (notification_id,),
    )
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        flash("Notification not found.", "error")
    else:
        flash("Notification deleted.", "success")

    return redirect(url_for("admin") + "#notifications-panel")


# ==================================================
# ADMIN: WINNERS PHOTOS MANAGEMENT
# ==================================================

@app.route("/admin/winners/add", methods=["POST"])
@admin_required
def add_winner():
    if not is_valid_csrf():
        flash("Invalid request token. Please try again.", "error")
        return redirect(url_for("admin") + "#winners-panel")

    title = request.form.get("title", "").strip()
    winner_name = request.form.get("winner_name", "").strip()
    event_name = request.form.get("event_name", "").strip()
    category = request.form.get("category", "Academic").strip()
    achievement_date = request.form.get("achievement_date", "").strip()
    description = request.form.get("description", "").strip()
    photo = request.files.get("photo")

    if not all([title, winner_name, event_name]):
        flash("Please fill in title, winner name, and event name.", "error")
        return redirect(url_for("admin") + "#winners-panel")

    if len(title) > 150 or len(winner_name) > 150 or len(event_name) > 150 or len(description) > 1000:
        flash("One or more winner fields exceed maximum length.", "error")
        return redirect(url_for("admin") + "#winners-panel")

    if category not in ALLOWED_WINNER_CATEGORIES:
        category = "Academic"

    image_filename, err = save_winner_image(photo)
    if err:
        flash(err, "error")
        return redirect(url_for("admin") + "#winners-panel")

    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO winners (
            title, winner_name, event_name,
            category, achievement_date, description, image_filename
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            title,
            winner_name,
            event_name,
            category,
            achievement_date[:40],
            description,
            image_filename,
        ),
    )
    conn.commit()
    conn.close()

    flash("Winner photo added to the gallery.", "success")
    return redirect(url_for("admin") + "#winners-panel")


@app.route("/admin/winners/<int:winner_id>/delete", methods=["POST"])
@admin_required
def delete_winner(winner_id):
    if not is_valid_csrf():
        flash("Invalid request token. Please try again.", "error")
        return redirect(url_for("admin") + "#winners-panel")

    conn = get_db_connection()
    row = conn.execute(
        "SELECT image_filename FROM winners WHERE id = ?",
        (winner_id,),
    ).fetchone()

    if not row:
        conn.close()
        flash("Winner entry not found.", "error")
        return redirect(url_for("admin") + "#winners-panel")

    conn.execute("DELETE FROM winners WHERE id = ?", (winner_id,))
    conn.commit()
    conn.close()

    delete_winner_image(row["image_filename"])
    flash("Winner entry deleted.", "success")
    return redirect(url_for("admin") + "#winners-panel")


# ==================================================
# LOGOUT
# ==================================================

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


create_database()


# ==================================================
# START APPLICATION
# ==================================================

if __name__ == "__main__":
    debug_enabled = os.environ.get("FLASK_DEBUG", "1").lower() in ("1", "true", "yes")
    app.run(debug=debug_enabled)
