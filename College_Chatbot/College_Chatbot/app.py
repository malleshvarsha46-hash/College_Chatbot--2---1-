import os
import re
import secrets
import smtplib
import sqlite3
import uuid
from email.message import EmailMessage
from functools import wraps

from flask import (  # type: ignore[import-not-found]
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)


def secure_filename(filename):
    """Sanitize an uploaded filename without requiring a separate import."""
    filename = filename.replace("\\", "_").replace("/", "_")
    filename = re.sub(r"[^A-Za-z0-9_.-]", "_", filename)
    filename = filename.strip("._")
    return filename or "unnamed"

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

KCET_PREDICTOR_CATEGORIES = [
    {"value": "GM", "label": "GM (General Merit)"},
    {"value": "1G", "label": "1G (Category 1 General)"},
    {"value": "2A", "label": "2A (Category 2A General)"},
    {"value": "2B", "label": "2B (Category 2B General)"},
    {"value": "3A", "label": "3A (Category 3A General)"},
    {"value": "3B", "label": "3B (Category 3B General)"},
    {"value": "SC", "label": "SC (Scheduled Caste General)"},
    {"value": "ST", "label": "ST (Scheduled Tribe General)"},
]

KCET_CATEGORY_MAP = {
    "GM": "GM",
    "1G": "1G",
    "2A": "2AG",
    "2B": "2BG",
    "3A": "3AG",
    "3B": "3BG",
    "SC": "SCG",
    "ST": "STG",
}

KCET_PREDICTOR_BRANCHES = [
    {"code": "CSE", "name": "Computer Science and Engineering"},
    {"code": "AIML", "name": "Artificial Intelligence and Machine Learning"},
    {"code": "ECE", "name": "Electronics and Communication Engineering"},
    {"code": "EEE", "name": "Electrical and Electronics Engineering"},
    {"code": "CE", "name": "Civil Engineering"},
    {"code": "ME", "name": "Mechanical Engineering"},
]

KCET_BRANCH_NAME_MAP = {b["code"]: b["name"] for b in KCET_PREDICTOR_BRANCHES}

# Previous-year KCET 2024 published reference closing ranks.
# Format: (college_name, college_type, location, branch_code, branch_name,
#          category, cutoff_rank, cutoff_year, round_name, is_exact, source_note)
# Rows with is_exact=0 reflect published approximate ranges (cutoff_rank stores upper bound of range).
# No fabricated reserved-category cutoffs are stored; missing categories fall back transparently to GM reference.
DEFAULT_KCET_CUTOFFS = [
    # Government Engineering College (GEC), Hassan — KCET 2024
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CSE", "Computer Science and Engineering", "GM", 42464, "2024", "Final/R2 Ref", 1, "Approx. closing rank 41,166–42,464"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CSE", "Computer Science and Engineering", "1G", 50475, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CSE", "Computer Science and Engineering", "2AG", 45905, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CSE", "Computer Science and Engineering", "2BG", 48472, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CSE", "Computer Science and Engineering", "3AG", 36988, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CSE", "Computer Science and Engineering", "3BG", 43791, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CSE", "Computer Science and Engineering", "SCG", 79776, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CSE", "Computer Science and Engineering", "STG", 66096, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "AIML", "Artificial Intelligence and Machine Learning", "GM", 46961, "2024", "Final Ref", 1, "KEA 2024 published GM closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ECE", "Electronics and Communication Engineering", "GM", 55310, "2024", "Final Ref", 1, "KEA 2024 published GM closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ECE", "Electronics and Communication Engineering", "1G", 67748, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ECE", "Electronics and Communication Engineering", "2AG", 62397, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ECE", "Electronics and Communication Engineering", "2BG", 55023, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ECE", "Electronics and Communication Engineering", "3AG", 51228, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ECE", "Electronics and Communication Engineering", "3BG", 51762, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ECE", "Electronics and Communication Engineering", "SCG", 100243, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ECE", "Electronics and Communication Engineering", "STG", 100473, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ME", "Mechanical Engineering", "GM", 128696, "2024", "Final Ref", 1, "KEA 2024 published GM closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ME", "Mechanical Engineering", "1G", 158542, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ME", "Mechanical Engineering", "2AG", 159863, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ME", "Mechanical Engineering", "2BG", 148965, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ME", "Mechanical Engineering", "3AG", 136064, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ME", "Mechanical Engineering", "3BG", 152986, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ME", "Mechanical Engineering", "SCG", 195398, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "ME", "Mechanical Engineering", "STG", 216471, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CE", "Civil Engineering", "GM", 270729, "2024", "Extended/Final", 1, "Later/extended round closing ref"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CE", "Civil Engineering", "1G", 128786, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CE", "Civil Engineering", "2AG", 143644, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CE", "Civil Engineering", "2BG", 143466, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CE", "Civil Engineering", "3AG", 129626, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CE", "Civil Engineering", "3BG", 128364, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CE", "Civil Engineering", "SCG", 168278, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),
    ("Government Engineering College (GEC), Hassan", "Government", "Hassan", "CE", "Civil Engineering", "STG", 175581, "2024", "Round 1", 1, "KEA 2024 Round 1 closing rank"),

    # Malnad College of Engineering (MCE), Hassan — KCET 2024 GM
    ("Malnad College of Engineering (MCE), Hassan", "Aided / Autonomous", "Hassan", "CSE", "Computer Science and Engineering", "GM", 93738, "2024", "Final Ref", 1, "Varies across aided/unaided KEA codes"),
    ("Malnad College of Engineering (MCE), Hassan", "Aided / Autonomous", "Hassan", "AIML", "Artificial Intelligence and Machine Learning", "GM", 94576, "2024", "Final Ref", 1, "Varies across aided/unaided KEA codes"),
    ("Malnad College of Engineering (MCE), Hassan", "Aided / Autonomous", "Hassan", "ECE", "Electronics and Communication Engineering", "GM", 100933, "2024", "Final Ref", 1, "Varies across aided/unaided KEA codes"),
    ("Malnad College of Engineering (MCE), Hassan", "Aided / Autonomous", "Hassan", "ME", "Mechanical Engineering", "GM", 272889, "2024", "Extended/Final", 1, "Published 2024 closing rank"),
    ("Malnad College of Engineering (MCE), Hassan", "Aided / Autonomous", "Hassan", "CE", "Civil Engineering", "GM", 274262, "2024", "Extended/Final", 1, "Published 2024 closing rank"),

    # R.V. College of Engineering (RVCE), Bengaluru — KCET 2024
    ("R.V. College of Engineering (RVCE), Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "GM", 749, "2024", "Round 2", 1, "Round 1 ~290 / Round 2 ~749"),
    ("R.V. College of Engineering (RVCE), Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "2AG", 823, "2024", "Final Ref", 1, "Published 2024 closing rank"),
    ("R.V. College of Engineering (RVCE), Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "2BG", 530, "2024", "Final Ref", 1, "Published 2024 closing rank"),
    ("R.V. College of Engineering (RVCE), Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "3AG", 525, "2024", "Final Ref", 1, "Published 2024 closing rank"),
    ("R.V. College of Engineering (RVCE), Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "3BG", 437, "2024", "Final Ref", 1, "Published 2024 closing rank"),
    ("R.V. College of Engineering (RVCE), Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "SCG", 2586, "2024", "Final Ref", 1, "Published 2024 closing rank"),
    ("R.V. College of Engineering (RVCE), Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "STG", 969, "2024", "Final Ref", 1, "Published 2024 closing rank"),
    ("R.V. College of Engineering (RVCE), Bengaluru", "Private Autonomous", "Bengaluru", "AIML", "Artificial Intelligence and Machine Learning", "GM", 874, "2024", "Final Ref", 1, "Published 2024 AI closing rank"),
    ("R.V. College of Engineering (RVCE), Bengaluru", "Private Autonomous", "Bengaluru", "ECE", "Electronics and Communication Engineering", "GM", 1179, "2024", "Final Ref", 1, "Published 2024 closing rank"),

    # PES University (Ring Road), Bengaluru — KCET 2024 GM
    ("PES University (Ring Road), Bengaluru", "Private University", "Bengaluru", "CSE", "Computer Science and Engineering", "GM", 1533, "2024", "Round 2", 1, "Round 1 ~1,247 / Round 2 ~1,533"),
    ("PES University (Ring Road), Bengaluru", "Private University", "Bengaluru", "AIML", "Artificial Intelligence and Machine Learning", "GM", 1900, "2024", "Range Ref", 0, "Approx. ~1,400–1,900"),
    ("PES University (Ring Road), Bengaluru", "Private University", "Bengaluru", "ECE", "Electronics and Communication Engineering", "GM", 2900, "2024", "Range Ref", 0, "Approx. ~2,300–2,900"),

    # MSRIT, Bengaluru — KCET 2024 GM
    ("M.S. Ramaiah Institute of Technology (MSRIT), Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "GM", 2426, "2024", "Round 2", 1, "Round 1 ~1,254 / Round 2 ~2,426"),
    ("M.S. Ramaiah Institute of Technology (MSRIT), Bengaluru", "Private Autonomous", "Bengaluru", "AIML", "Artificial Intelligence and Machine Learning", "GM", 2100, "2024", "Range Ref", 0, "Approx. ~1,600–2,100"),
    ("M.S. Ramaiah Institute of Technology (MSRIT), Bengaluru", "Private Autonomous", "Bengaluru", "ECE", "Electronics and Communication Engineering", "GM", 3600, "2024", "Range Ref", 0, "Approx. ~3,100–3,600"),

    # BMSCE, Bengaluru — KCET 2024 GM
    ("BMS College of Engineering (BMSCE), Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "GM", 2623, "2024", "Round 2", 1, "Round 1 ~2,166 / Round 2 ~2,623"),
    ("BMS College of Engineering (BMSCE), Bengaluru", "Private Autonomous", "Bengaluru", "AIML", "Artificial Intelligence and Machine Learning", "GM", 3000, "2024", "Range Ref", 0, "Approx. ~2,400–3,000"),
    ("BMS College of Engineering (BMSCE), Bengaluru", "Private Autonomous", "Bengaluru", "ECE", "Electronics and Communication Engineering", "GM", 5800, "2024", "Range Ref", 0, "Approx. ~5,100–5,800"),

    # UVCE, Bengaluru — KCET 2024 GM
    ("UVCE, Bengaluru", "Government / University", "Bengaluru", "CSE", "Computer Science and Engineering", "GM", 4900, "2024", "Range Ref", 0, "Approx. ~3,200–4,900"),
    ("UVCE, Bengaluru", "Government / University", "Bengaluru", "ECE", "Electronics and Communication Engineering", "GM", 6500, "2024", "Range Ref", 0, "Approx. ~4,800–6,500"),

    # DSCE, Bengaluru — KCET 2024 GM
    ("Dayananda Sagar College of Engineering (DSCE), Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "GM", 5500, "2024", "Range Ref", 0, "Approx. ~4,000–5,500"),
    ("Dayananda Sagar College of Engineering (DSCE), Bengaluru", "Private Autonomous", "Bengaluru", "ECE", "Electronics and Communication Engineering", "GM", 14000, "2024", "Range Ref", 0, "Approx. ~11,000–14,000"),
    ("Dayananda Sagar College of Engineering (DSCE), Bengaluru", "Private Autonomous", "Bengaluru", "EEE", "Electrical and Electronics Engineering", "GM", 25000, "2024", "Range Ref", 0, "Approx. ~20,000–25,000"),
    ("Dayananda Sagar College of Engineering (DSCE), Bengaluru", "Private Autonomous", "Bengaluru", "ME", "Mechanical Engineering", "GM", 30000, "2024", "Range Ref", 0, "Approx. ~22,000–30,000"),
    ("Dayananda Sagar College of Engineering (DSCE), Bengaluru", "Private Autonomous", "Bengaluru", "CE", "Civil Engineering", "GM", 65000, "2024", "Range Ref", 0, "Approx. ~45,000–65,000"),

    # BIT, Bengaluru — KCET 2024 GM
    ("Bangalore Institute of Technology (BIT), Bengaluru", "Private", "Bengaluru", "CSE", "Computer Science and Engineering", "GM", 8500, "2024", "Range Ref", 0, "Approx. ~5,500–8,500"),
    ("Bangalore Institute of Technology (BIT), Bengaluru", "Private", "Bengaluru", "ECE", "Electronics and Communication Engineering", "GM", 14000, "2024", "Range Ref", 0, "Approx. ~11,500–14,000"),
    ("Bangalore Institute of Technology (BIT), Bengaluru", "Private", "Bengaluru", "EEE", "Electrical and Electronics Engineering", "GM", 20000, "2024", "Range Ref", 0, "Approx. ~16,500–20,000"),
    ("Bangalore Institute of Technology (BIT), Bengaluru", "Private", "Bengaluru", "ME", "Mechanical Engineering", "GM", 40000, "2024", "Range Ref", 0, "Approx. ~33,000–40,000"),
    ("Bangalore Institute of Technology (BIT), Bengaluru", "Private", "Bengaluru", "CE", "Civil Engineering", "GM", 79000, "2024", "Range Ref", 0, "Approx. ~45,000–79,000"),

    # BMSIT, Bengaluru — KCET 2024 GM
    ("BMSIT & Management, Bengaluru", "Private Autonomous", "Bengaluru", "CSE", "Computer Science and Engineering", "GM", 9100, "2024", "Range Ref", 0, "Approx. ~7,900–9,100"),
    ("BMSIT & Management, Bengaluru", "Private Autonomous", "Bengaluru", "ECE", "Electronics and Communication Engineering", "GM", 13000, "2024", "Range Ref", 0, "Approx. ~11,300–13,000"),
    ("BMSIT & Management, Bengaluru", "Private Autonomous", "Bengaluru", "EEE", "Electrical and Electronics Engineering", "GM", 25000, "2024", "Range Ref", 0, "Approx. ~20,200–25,000"),
    ("BMSIT & Management, Bengaluru", "Private Autonomous", "Bengaluru", "ME", "Mechanical Engineering", "GM", 66000, "2024", "Range Ref", 0, "Approx. ~49,000–66,000"),
    ("BMSIT & Management, Bengaluru", "Private Autonomous", "Bengaluru", "CE", "Civil Engineering", "GM", 88000, "2024", "Range Ref", 0, "Approx. ~75,000–88,000"),

    # SJCE (JSS STU) & NIE, Mysuru — KCET 2024 GM
    ("SJCE (JSS Science & Technology Univ.), Mysuru", "Private University", "Mysuru", "CSE", "Computer Science and Engineering", "GM", 4700, "2024", "Range Ref", 0, "Approx. ~4,000–4,700"),
    ("SJCE (JSS Science & Technology Univ.), Mysuru", "Private University", "Mysuru", "ECE", "Electronics and Communication Engineering", "GM", 6300, "2024", "Range Ref", 0, "Approx. ~5,500–6,300"),
    ("National Institute of Engineering (NIE), Mysuru", "Aided / Autonomous", "Mysuru", "CSE", "Computer Science and Engineering", "GM", 8700, "2024", "Range Ref", 0, "Approx. ~7,100–8,700 (North/South campus)"),
    ("National Institute of Engineering (NIE), Mysuru", "Aided / Autonomous", "Mysuru", "ECE", "Electronics and Communication Engineering", "GM", 13500, "2024", "Range Ref", 0, "Approx. ~11,000–13,500"),

    # NMAMIT Nitte, Mangaluru region — KCET 2024 GM
    ("NMAMIT Nitte, Mangaluru", "Private Autonomous", "Mangaluru", "CSE", "Computer Science and Engineering", "GM", 6500, "2024", "Range Ref", 0, "Approx. ~5,600–6,500"),
    ("NMAMIT Nitte, Mangaluru", "Private Autonomous", "Mangaluru", "ECE", "Electronics and Communication Engineering", "GM", 19600, "2024", "Range Ref", 0, "Approx. ~16,500–19,600"),

    # SIT, Tumakuru — KCET 2024 GM
    ("Siddaganga Institute of Technology (SIT), Tumakuru", "Private Autonomous", "Tumakuru", "CSE", "Computer Science and Engineering", "GM", 8300, "2024", "Range Ref", 0, "Approx. ~7,500–8,300"),
    ("Siddaganga Institute of Technology (SIT), Tumakuru", "Private Autonomous", "Tumakuru", "ECE", "Electronics and Communication Engineering", "GM", 15500, "2024", "Range Ref", 0, "Approx. ~14,000–15,500"),

    # KLE Technological University, Hubballi — KCET 2024 GM
    ("KLE Technological University, Hubballi", "Private University", "Hubballi", "CSE", "Computer Science and Engineering", "GM", 8000, "2024", "Range Ref", 0, "Approx. ~4,000–8,000"),
    ("KLE Technological University, Hubballi", "Private University", "Hubballi", "ECE", "Electronics and Communication Engineering", "GM", 15000, "2024", "Range Ref", 0, "Approx. ~12,000–15,000"),
    ("KLE Technological University, Hubballi", "Private University", "Hubballi", "ME", "Mechanical Engineering", "GM", 69000, "2024", "Range Ref", 0, "Approx. ~38,000–69,000"),
    ("KLE Technological University, Hubballi", "Private University", "Hubballi", "CE", "Civil Engineering", "GM", 66000, "2024", "Range Ref", 0, "Approx. ~44,000–66,000"),

    # BEC, Bagalkot — KCET 2024 GM
    ("Basaveshwar Engineering College (BEC), Bagalkot", "Aided / Autonomous", "Bagalkot", "CSE", "Computer Science and Engineering", "GM", 22000, "2024", "Range Ref", 0, "Approx. ~17,600–22,000"),
    ("Basaveshwar Engineering College (BEC), Bagalkot", "Aided / Autonomous", "Bagalkot", "ECE", "Electronics and Communication Engineering", "GM", 33000, "2024", "Range Ref", 0, "Approx. ~28,700–33,000"),
    ("Basaveshwar Engineering College (BEC), Bagalkot", "Aided / Autonomous", "Bagalkot", "ME", "Mechanical Engineering", "GM", 150000, "2024", "Range Ref", 0, "Approx. ~135,000–150,000"),
    ("Basaveshwar Engineering College (BEC), Bagalkot", "Aided / Autonomous", "Bagalkot", "CE", "Civil Engineering", "GM", 110000, "2024", "Range Ref", 0, "Approx. ~90,000–110,000"),

    # PESCE & GEC, Mandya — KCET 2024 GM
    ("PES College of Engineering (PESCE), Mandya", "Aided / Autonomous", "Mandya", "CSE", "Computer Science and Engineering", "GM", 26000, "2024", "Range Ref", 0, "Approx. ~15,000–26,000 (aided/unaided)"),
    ("PES College of Engineering (PESCE), Mandya", "Aided / Autonomous", "Mandya", "ECE", "Electronics and Communication Engineering", "GM", 24000, "2024", "Range Ref", 0, "Approx. ~16,000–24,000 (aided/unaided)"),
    ("PES College of Engineering (PESCE), Mandya", "Aided / Autonomous", "Mandya", "ME", "Mechanical Engineering", "GM", 172000, "2024", "Range Ref", 0, "Approx. ~115,000–172,000"),
    ("PES College of Engineering (PESCE), Mandya", "Aided / Autonomous", "Mandya", "CE", "Civil Engineering", "GM", 161000, "2024", "Range Ref", 0, "Approx. ~89,000–161,000"),
    ("Government Engineering College (GEC), Mandya", "Government", "Mandya", "CSE", "Computer Science and Engineering", "GM", 82000, "2024", "Range Ref", 0, "Approx. ~75,000–82,000"),
    ("Government Engineering College (GEC), Mandya", "Government", "Mandya", "ECE", "Electronics and Communication Engineering", "GM", 115000, "2024", "Range Ref", 0, "Approx. ~99,000–115,000"),
    ("Government Engineering College (GEC), Mandya", "Government", "Mandya", "ME", "Mechanical Engineering", "GM", 174000, "2024", "Range Ref", 0, "Approx. ~168,000–174,000"),
    ("Government Engineering College (GEC), Mandya", "Government", "Mandya", "CE", "Civil Engineering", "GM", 168000, "2024", "Range Ref", 0, "Approx. ~159,000–168,000"),

    # JNNCE, Shivamogga — KCET 2024 GM
    ("JNNCE, Shivamogga", "Private", "Shivamogga", "CSE", "Computer Science and Engineering", "GM", 25267, "2024", "Final Ref", 1, "Published 2024 GM closing rank"),
    ("JNNCE, Shivamogga", "Private", "Shivamogga", "ECE", "Electronics and Communication Engineering", "GM", 43835, "2024", "Final Ref", 1, "Published 2024 GM closing rank"),
    ("JNNCE, Shivamogga", "Private", "Shivamogga", "EEE", "Electrical and Electronics Engineering", "GM", 72620, "2024", "Final Ref", 1, "Published 2024 GM closing rank"),
    ("JNNCE, Shivamogga", "Private", "Shivamogga", "ME", "Mechanical Engineering", "GM", 105465, "2024", "Range Ref", 0, "Approx. 2024 closing rank reference"),
    ("JNNCE, Shivamogga", "Private", "Shivamogga", "CE", "Civil Engineering", "GM", 152347, "2024", "Final Ref", 1, "Published 2024 GM closing rank"),

    # UBDTCE, Davangere — KCET 2024 GM
    ("UBDT College of Engineering (UBDTCE), Davangere", "Government / University", "Davangere", "CSE", "Computer Science and Engineering", "GM", 47280, "2024", "Later Round Ref", 1, "R1 ~21,329; later round ~47,280"),
    ("UBDT College of Engineering (UBDTCE), Davangere", "Government / University", "Davangere", "ECE", "Electronics and Communication Engineering", "GM", 29815, "2024", "Final Ref", 1, "Published 2024 GM closing rank"),
    ("UBDT College of Engineering (UBDTCE), Davangere", "Government / University", "Davangere", "EEE", "Electrical and Electronics Engineering", "GM", 46752, "2024", "Final Ref", 1, "Published 2024 GM closing rank"),
    ("UBDT College of Engineering (UBDTCE), Davangere", "Government / University", "Davangere", "ME", "Mechanical Engineering", "GM", 105465, "2024", "Final Ref", 1, "Published 2024 GM closing rank"),
    ("UBDT College of Engineering (UBDTCE), Davangere", "Government / University", "Davangere", "CE", "Civil Engineering", "GM", 70037, "2024", "Final Ref", 1, "Published 2024 GM closing rank"),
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

    seeded_kcet = conn.execute(
        "SELECT value FROM app_meta WHERE key = 'seeded_kcet_cutoffs_v1'"
    ).fetchone()

    if not seeded_kcet:
        existing_cutoffs = conn.execute(
            "SELECT COUNT(*) FROM kcet_cutoffs"
        ).fetchone()[0]
        if existing_cutoffs == 0:
            conn.executemany(
                """
                INSERT INTO kcet_cutoffs (
                    college_name, college_type, location, branch_code, branch_name,
                    category, cutoff_rank, cutoff_year, round_name, is_exact, source_note
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                DEFAULT_KCET_CUTOFFS,
            )
        conn.execute(
            "INSERT OR IGNORE INTO app_meta (key, value) VALUES ('seeded_kcet_cutoffs_v1', '1')"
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

    conn.execute("""
        CREATE TABLE IF NOT EXISTS kcet_cutoffs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            college_name TEXT NOT NULL,
            college_type TEXT NOT NULL,
            location TEXT NOT NULL,
            branch_code TEXT NOT NULL,
            branch_name TEXT NOT NULL,
            category TEXT NOT NULL,
            cutoff_rank INTEGER NOT NULL,
            cutoff_year TEXT NOT NULL,
            round_name TEXT NOT NULL,
            is_exact INTEGER NOT NULL DEFAULT 1,
            source_note TEXT NOT NULL DEFAULT ''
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


def _fetch_gec_hassan_cutoffs():
    """Fetch previous-year KCET 2024 cutoff rows for GEC Hassan from SQLite."""
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT branch_code, branch_name, category, cutoff_rank, cutoff_year, round_name, is_exact, source_note
        FROM kcet_cutoffs
        WHERE college_name = 'Government Engineering College (GEC), Hassan'
        ORDER BY branch_code ASC, category ASC
        """
    ).fetchall()
    conn.close()
    by_branch = {}
    for row in rows:
        by_branch.setdefault(row["branch_code"], {})[row["category"]] = dict(row)
    return by_branch


def suggest_kcet_branches(rank=None, interest="all", category="gm"):
    """Suggest GEC Hassan B.E. branches and give a clear YES/NO cutoff verdict."""
    raw_interest = (interest or "all").strip().lower()
    raw_category = (category or "gm").strip().upper()

    interest_to_branch = {
        "ai": "AIML",
        "aiml": "AIML",
        "software": "CSE",
        "cse": "CSE",
        "electronics": "ECE",
        "ece": "ECE",
        "electrical": "EEE",
        "eee": "EEE",
        "mechanical": "ME",
        "me": "ME",
        "civil": "CE",
        "ce": "CE",
    }
    selected_branch_code = interest_to_branch.get(raw_interest)
    is_legacy_reserved = raw_category == "RESERVED"
    mapped_category = None if is_legacy_reserved else KCET_CATEGORY_MAP.get(raw_category)
    cutoff_map = _fetch_gec_hassan_cutoffs()

    results = []
    for branch in KCET_BRANCH_SUGGESTIONS:
        if raw_interest != "all" and branch["interest"] != raw_interest and branch["code"].lower() != raw_interest:
            continue

        branch_cutoffs = cutoff_map.get(branch["code"], {})
        exact_row = branch_cutoffs.get(mapped_category) if mapped_category else None
        cutoff_rank_val = exact_row["cutoff_rank"] if exact_row else None
        cutoff_label = (
            f"{format_indian_number(cutoff_rank_val)} ({exact_row['category']} • {exact_row['cutoff_year']} {exact_row['round_name']})"
            if exact_row
            else "Cutoff data unavailable"
        )

        fit_label = "Reference Range"
        availability_status = None
        if rank is not None:
            if is_legacy_reserved:
                if rank <= branch["gm_max_rank"] * 1.45:
                    fit_label = "Strong / Likely Fit (Check Category Cutoff)"
                elif rank <= branch["gm_max_rank"] * 2.1:
                    fit_label = "Possible in Later Rounds"
                else:
                    fit_label = "Include as Higher Preference / Verify KEA Cutoff"
            elif exact_row is not None:
                if rank <= cutoff_rank_val:
                    availability_status = "yes"
                    if raw_interest == "ai" and raw_category == "GM" and branch["gm_min_rank"] < rank <= branch["gm_max_rank"]:
                        fit_label = "Competitive Fit (Within Historical Range)"
                    else:
                        fit_label = "YES! May be available (Within 2024 cutoff)"
                else:
                    availability_status = "no"
                    if raw_interest == "ai" and raw_category == "GM" and branch["gm_min_rank"] < rank <= branch["gm_max_rank"]:
                        fit_label = "Competitive Fit (Check Round 2–3 / Historical Range)"
                    else:
                        fit_label = "NO! Unlikely (Above 2024 cutoff)"
            else:
                availability_status = "unavailable"
                fit_label = "Cutoff data unavailable"

        results.append({
            "code": branch["code"],
            "name": branch["name"],
            "rank_range_label": branch["rank_range_label"],
            "cutoff_rank": cutoff_rank_val,
            "cutoff_label": cutoff_label,
            "availability_status": availability_status,
            "career_focus": branch["career_focus"],
            "fit_label": fit_label,
        })

    # Build direct YES / NO / Cutoff data unavailable verdict when a rank is entered
    verdict = None
    alternative_branches = []
    if rank is not None and selected_branch_code:
        branch_name = KCET_BRANCH_NAME_MAP.get(selected_branch_code, selected_branch_code)
        branch_cutoffs = cutoff_map.get(selected_branch_code, {})
        exact_row = branch_cutoffs.get(mapped_category) if mapped_category else None

        if exact_row is not None:
            cutoff_num = exact_row["cutoff_rank"]
            cutoff_text = format_indian_number(cutoff_num)
            is_available = rank <= cutoff_num
            if is_available:
                verdict = {
                    "status": "yes",
                    "headline": "YES! This branch may be available for your KCET rank.",
                    "branch_code": selected_branch_code,
                    "branch_name": branch_name,
                    "category": raw_category,
                    "rank_display": format_indian_number(rank),
                    "cutoff_display": cutoff_text,
                    "cutoff_year": exact_row["cutoff_year"],
                    "round_name": exact_row["round_name"],
                    "detail": (
                        f"Your KCET rank ({format_indian_number(rank)}) is within the previous-year "
                        f"({exact_row['cutoff_year']} {exact_row['round_name']}) cutoff rank of {cutoff_text} "
                        f"for {branch_name} ({selected_branch_code}) under category {raw_category} at GEC Hassan. "
                        f"This is an estimate only — admission is not guaranteed."
                    ),
                }
            else:
                verdict = {
                    "status": "no",
                    "headline": "NO! This branch is unlikely to be available for your KCET rank.",
                    "branch_code": selected_branch_code,
                    "branch_name": branch_name,
                    "category": raw_category,
                    "rank_display": format_indian_number(rank),
                    "cutoff_display": cutoff_text,
                    "cutoff_year": exact_row["cutoff_year"],
                    "round_name": exact_row["round_name"],
                    "detail": (
                        f"Your KCET rank ({format_indian_number(rank)}) is above the previous-year "
                        f"({exact_row['cutoff_year']} {exact_row['round_name']}) cutoff rank of {cutoff_text} "
                        f"for {branch_name} ({selected_branch_code}) under category {raw_category} at GEC Hassan. "
                        f"Consider the alternative branches below and verify official KEA cutoffs."
                    ),
                }
                # Suggest alternative branches at GEC Hassan where the rank falls within cutoff
                for alt_code, cat_rows in cutoff_map.items():
                    if alt_code == selected_branch_code:
                        continue
                    alt_row = cat_rows.get(mapped_category)
                    if alt_row and rank <= alt_row["cutoff_rank"]:
                        alternative_branches.append({
                            "code": alt_code,
                            "name": alt_row["branch_name"],
                            "cutoff_display": format_indian_number(alt_row["cutoff_rank"]),
                            "cutoff_meta": f"{alt_row['category']} • {alt_row['cutoff_year']} {alt_row['round_name']}",
                        })
                alternative_branches.sort(key=lambda item: int(item["cutoff_display"].replace(",", "")))
        else:
            gm_row = branch_cutoffs.get("GM")
            detail_msg = (
                f"Cutoff data unavailable for {branch_name} ({selected_branch_code}) "
                f"under category {raw_category} at GEC Hassan. "
                f"We do not generate fake cutoff ranks. Please verify the official KEA cutoff."
            )
            if gm_row is not None and raw_category != "GM":
                detail_msg += (
                    f" (For reference only, the published {gm_row['cutoff_year']} GM cutoff "
                    f"is {format_indian_number(gm_row['cutoff_rank'])}.)"
                )
            verdict = {
                "status": "unavailable",
                "headline": "Cutoff data unavailable",
                "branch_code": selected_branch_code,
                "branch_name": branch_name,
                "category": raw_category,
                "rank_display": format_indian_number(rank),
                "cutoff_display": "Cutoff data unavailable",
                "cutoff_year": None,
                "round_name": None,
                "detail": detail_msg,
            }
            # Also show alternative branches that DO have exact cutoff data for the student's rank
            if mapped_category:
                for alt_code, cat_rows in cutoff_map.items():
                    if alt_code == selected_branch_code:
                        continue
                    alt_row = cat_rows.get(mapped_category)
                    if alt_row and rank <= alt_row["cutoff_rank"]:
                        alternative_branches.append({
                            "code": alt_code,
                            "name": alt_row["branch_name"],
                            "cutoff_display": format_indian_number(alt_row["cutoff_rank"]),
                            "cutoff_meta": f"{alt_row['category']} • {alt_row['cutoff_year']} {alt_row['round_name']}",
                        })
                alternative_branches.sort(key=lambda item: int(item["cutoff_display"].replace(",", "")))
    elif rank is not None and not selected_branch_code:
        # "All Engineering Branches" selected — summarize which branches match exact cutoff data
        matching = [r for r in results if r["availability_status"] == "yes"]
        if is_legacy_reserved:
            verdict = {
                "status": "unavailable",
                "headline": "Cutoff data unavailable",
                "branch_code": "ALL",
                "branch_name": "All Engineering Branches",
                "category": raw_category,
                "rank_display": format_indian_number(rank),
                "cutoff_display": "Select a specific category (e.g., 2A, 3A, SC, ST)",
                "cutoff_year": None,
                "round_name": None,
                "detail": (
                    "Select a specific category (GM, 1G, 2A, 2B, 3A, 3B, SC, or ST) and engineering branch "
                    "to compare your rank against stored previous-year cutoff data."
                ),
            }
        elif matching:
            verdict = {
                "status": "yes",
                "headline": "YES! This branch may be available for your KCET rank.",
                "branch_code": "ALL",
                "branch_name": f"{len(matching)} branch(es) matched",
                "category": raw_category,
                "rank_display": format_indian_number(rank),
                "cutoff_display": "See branch cards below",
                "cutoff_year": "2024",
                "round_name": "GEC Hassan",
                "detail": (
                    f"Based on stored KCET 2024 cutoffs for category {raw_category}, "
                    f"{len(matching)} branch(es) at GEC Hassan may be available for rank {format_indian_number(rank)}. "
                    f"Select a specific branch for an exact branch-by-branch verdict."
                ),
            }
        else:
            verdict = {
                "status": "no",
                "headline": "NO! This branch is unlikely to be available for your KCET rank.",
                "branch_code": "ALL",
                "branch_name": "All Engineering Branches",
                "category": raw_category,
                "rank_display": format_indian_number(rank),
                "cutoff_display": "Above stored 2024 cutoffs",
                "cutoff_year": "2024",
                "round_name": "GEC Hassan",
                "detail": (
                    f"Your rank ({format_indian_number(rank)}) is above the stored previous-year (2024) cutoffs "
                    f"with exact {raw_category} data at GEC Hassan. Verify official KEA cutoffs or check other colleges."
                ),
            }

    return {
        "verdict": verdict,
        "alternative_branches": alternative_branches,
        "suggestions": results,
        "counselling_steps": KCET_COUNSELLING_STEPS,
        "disclaimer": (
            "Previous-year KCET 2024 cutoffs for GEC Hassan are shown for guidance only. "
            "Missing category cutoffs are reported as unavailable — no fake ranks are generated. "
            "Always verify official current-year cutoffs on KEA (cetonline.karnataka.gov.in)."
        ),
    }


def fetch_kcet_locations():
    """Return sorted distinct college locations stored in kcet_cutoffs."""
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT DISTINCT location FROM kcet_cutoffs ORDER BY location ASC"
    ).fetchall()
    conn.close()
    return [row["location"] for row in rows]


def format_indian_number(value):
    """Format an integer using Indian digit grouping (e.g., 128696 -> 1,28,696)."""
    s = str(abs(int(value)))
    if len(s) <= 3:
        result = s
    else:
        last_three = s[-3:]
        rest = s[:-3]
        groups = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        result = ",".join(groups) + "," + last_three
    return f"-{result}" if int(value) < 0 else result


def classify_kcet_chance(rank, cutoff_rank, is_exact, used_gm_fallback):
    """Estimate admission chance without fabricating cutoffs or guaranteeing admission."""
    if used_gm_fallback:
        if rank <= cutoff_rank * 0.9:
            return "High (Est.)", "high", 1
        if rank <= cutoff_rank * 1.15:
            return "Possible (Est.)", "possible", 2
        if rank <= cutoff_rank * 1.45:
            return "Borderline (Est.)", "borderline", 3
        return "Low / Check KEA (Est.)", "unlikely", 4

    if rank <= cutoff_rank * 0.85:
        label = "High Chance" if is_exact else "High Chance (Est.)"
        return label, "high", 1
    if rank <= cutoff_rank:
        label = "Possible" if is_exact else "Possible (Est.)"
        return label, "possible", 2
    if rank <= cutoff_rank * 1.25:
        label = "Borderline" if is_exact else "Borderline (Est.)"
        return label, "borderline", 3
    label = "Unlikely" if is_exact else "Unlikely (Est.)"
    return label, "unlikely", 4


def _resolve_college_branch_cutoffs(conn, mapped_category, branch_code=None, location="All"):
    """Fetch previous-year cutoff rows, transparently falling back to GM when exact category data is unavailable."""
    clauses = []
    params = []
    if branch_code:
        clauses.append("branch_code = ?")
        params.append(branch_code)
    if location and location != "All":
        clauses.append("location = ?")
        params.append(location)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    all_rows = conn.execute(
        f"""
        SELECT college_name, college_type, location, branch_code, branch_name,
               category, cutoff_rank, cutoff_year, round_name, is_exact, source_note
        FROM kcet_cutoffs
        {where_sql}
        ORDER BY college_name ASC, branch_code ASC
        """,
        params,
    ).fetchall()

    grouped = {}
    for row in all_rows:
        key = (row["college_name"], row["branch_code"])
        grouped.setdefault(key, {})[row["category"]] = dict(row)

    resolved = []
    for _key, cat_map in grouped.items():
        if mapped_category in cat_map:
            entry = cat_map[mapped_category]
            entry["used_gm_fallback"] = False
            resolved.append(entry)
        elif "GM" in cat_map:
            entry = cat_map["GM"]
            entry["used_gm_fallback"] = mapped_category != "GM"
            resolved.append(entry)

    return resolved


def predict_kcet_admission(rank, category, branch_code, location="All"):
    """Build a transparent KCET Rank Predictor response using stored KCET 2024 reference cutoffs."""
    normalized_cat = category.strip().upper()
    mapped_cat = KCET_CATEGORY_MAP[normalized_cat]
    normalized_branch = branch_code.strip().upper()
    branch_name = KCET_BRANCH_NAME_MAP[normalized_branch]
    normalized_location = location.strip() if location else "All"

    conn = get_db_connection()
    rows = _resolve_college_branch_cutoffs(
        conn, mapped_cat, branch_code=normalized_branch, location=normalized_location
    )

    used_fallback_location = False
    if not rows and normalized_location != "All":
        used_fallback_location = True
        rows = _resolve_college_branch_cutoffs(
            conn, mapped_cat, branch_code=normalized_branch, location="All"
        )

    matches = []
    has_any_estimate = False
    has_missing_exact_category = False
    best_rank_order = 5

    for row in rows:
        used_gm_fallback = bool(row["used_gm_fallback"])
        is_exact = bool(row["is_exact"])
        chance_label, chance_level, order_score = classify_kcet_chance(
            rank, row["cutoff_rank"], is_exact, used_gm_fallback
        )
        if not is_exact or used_gm_fallback:
            has_any_estimate = True
        if used_gm_fallback:
            has_missing_exact_category = True
        if order_score < best_rank_order:
            best_rank_order = order_score

        cutoff_display = format_indian_number(row["cutoff_rank"])
        if not is_exact:
            cutoff_display = f"~{cutoff_display}"

        if used_gm_fallback:
            basis_label = f"GM Ref Only (no exact {normalized_cat} data)"
        elif is_exact:
            basis_label = f"{row['category']} • {row['cutoff_year']} {row['round_name']}"
        else:
            basis_label = f"{row['category']} Approx. • {row['cutoff_year']}"

        matches.append({
            "college_name": row["college_name"],
            "college_type": row["college_type"],
            "location": row["location"],
            "branch_code": row["branch_code"],
            "branch_name": row["branch_name"],
            "cutoff_rank": row["cutoff_rank"],
            "cutoff_display": cutoff_display,
            "cutoff_year": row["cutoff_year"],
            "round_name": row["round_name"],
            "category_used": row["category"],
            "basis_label": basis_label,
            "source_note": row["source_note"],
            "is_exact": is_exact and not used_gm_fallback,
            "used_gm_fallback": used_gm_fallback,
            "chance_label": chance_label,
            "chance_level": chance_level,
            "_sort_key": (order_score, row["cutoff_rank"]),
        })

    matches.sort(key=lambda item: item["_sort_key"])
    for item in matches:
        item.pop("_sort_key", None)

    likely_count = sum(1 for m in matches if m["chance_level"] in ("high", "possible"))
    borderline_count = sum(1 for m in matches if m["chance_level"] == "borderline")

    if not matches:
        availability_status = "No Reference Data Available"
        availability_level = "estimate"
        explanation = (
            f"We do not currently have previous-year KCET cutoff data for {normalized_branch} "
            f"in our database for the selected options. Please check the official KEA cutoff PDF."
        )
    elif used_fallback_location:
        availability_status = "No Exact Match in Selected Location (Estimate Shown)"
        availability_level = "estimate"
        explanation = (
            f"We do not have stored {normalized_branch} cutoff data for {normalized_location} in our database. "
            f"Showing {len(matches)} reference college(s) from other Karnataka locations instead as an estimate."
        )
    elif likely_count > 0:
        availability_status = f"May Be Available ({likely_count} college option(s))"
        availability_level = "available"
        explanation = (
            f"With a KCET rank of {format_indian_number(rank)} in category {normalized_cat}, "
            f"{branch_name} ({normalized_branch}) appears within or close to previous-year (2024) closing ranks "
            f"at {likely_count} college(s) listed below."
        )
    elif borderline_count > 0:
        availability_status = "Borderline — Possible in Later Rounds"
        availability_level = "borderline"
        explanation = (
            f"Your rank of {format_indian_number(rank)} is slightly above the previous-year (2024) cutoff "
            f"for {normalized_branch} in the selected location. You may still try this branch in Round 2 or "
            f"Extended Round, and also keep the alternative branches below as backup options."
        )
    else:
        availability_status = f"Unlikely for {normalized_branch} (Consider Alternatives)"
        availability_level = "unlikely"
        explanation = (
            f"Your rank of {format_indian_number(rank)} is higher than the stored previous-year (2024) closing "
            f"ranks for {branch_name} ({normalized_branch}) at the matched colleges. "
            f"This branch looks unlikely at those colleges based on past trends, so we have suggested "
            f"alternative branches below."
        )

    if has_missing_exact_category:
        explanation += (
            f" Note: Exact {normalized_cat} category cutoffs are not available for some colleges in our dataset, "
            f"so those rows use the published GM cutoff as a reference estimate only. Reserved category cutoffs "
            f"often extend beyond GM ranks, so actual chances may differ."
        )
    elif has_any_estimate:
        explanation += (
            " Some entries are based on published approximate cutoff ranges, so treat the result as an estimate only."
        )

    # Suggest alternative branches when selected branch is unlikely, borderline, or missing in chosen location.
    alternatives = []
    should_suggest_alternatives = (
        likely_count == 0 or borderline_count > 0 or used_fallback_location or not matches
    )
    if should_suggest_alternatives:
        alt_rows = _resolve_college_branch_cutoffs(
            conn, mapped_cat, branch_code=None, location=normalized_location
        )
        alt_candidates = []
        for row in alt_rows:
            if row["branch_code"] == normalized_branch:
                continue
            used_gm_fallback = bool(row["used_gm_fallback"])
            is_exact = bool(row["is_exact"])
            chance_label, chance_level, order_score = classify_kcet_chance(
                rank, row["cutoff_rank"], is_exact, used_gm_fallback
            )
            if chance_level in ("high", "possible", "borderline"):
                cutoff_display = format_indian_number(row["cutoff_rank"])
                if not is_exact:
                    cutoff_display = f"~{cutoff_display}"
                alt_candidates.append({
                    "college_name": row["college_name"],
                    "location": row["location"],
                    "branch_code": row["branch_code"],
                    "branch_name": row["branch_name"],
                    "cutoff_display": cutoff_display,
                    "basis_label": (
                        f"GM Ref Only (no exact {normalized_cat} data)"
                        if used_gm_fallback
                        else f"{row['category']} • {row['cutoff_year']}"
                    ),
                    "chance_label": chance_label,
                    "chance_level": chance_level,
                    "_sort_key": (order_score, abs(row["cutoff_rank"] - rank)),
                })

        # Broaden search to all Karnataka locations if none found in selected location
        if not alt_candidates and normalized_location != "All":
            all_alt_rows = _resolve_college_branch_cutoffs(
                conn, mapped_cat, branch_code=None, location="All"
            )
            for row in all_alt_rows:
                if row["branch_code"] == normalized_branch:
                    continue
                used_gm_fallback = bool(row["used_gm_fallback"])
                is_exact = bool(row["is_exact"])
                chance_label, chance_level, order_score = classify_kcet_chance(
                    rank, row["cutoff_rank"], is_exact, used_gm_fallback
                )
                if chance_level in ("high", "possible", "borderline"):
                    cutoff_display = format_indian_number(row["cutoff_rank"])
                    if not is_exact:
                        cutoff_display = f"~{cutoff_display}"
                    alt_candidates.append({
                        "college_name": row["college_name"],
                        "location": row["location"],
                        "branch_code": row["branch_code"],
                        "branch_name": row["branch_name"],
                        "cutoff_display": cutoff_display,
                        "basis_label": (
                            f"GM Ref Only (no exact {normalized_cat} data)"
                            if used_gm_fallback
                            else f"{row['category']} • {row['cutoff_year']}"
                        ),
                        "chance_label": chance_label,
                        "chance_level": chance_level,
                        "_sort_key": (order_score, abs(row["cutoff_rank"] - rank)),
                    })

        alt_candidates.sort(key=lambda item: item["_sort_key"])
        for item in alt_candidates[:6]:
            item.pop("_sort_key", None)
            alternatives.append(item)

    conn.close()

    estimate_notice = None
    if has_missing_exact_category:
        estimate_notice = (
            f"Exact {normalized_cat} category cutoff data is unavailable for one or more colleges listed below. "
            f"Those rows are marked 'GM Ref Only' and the result is only an estimate — no fake category ranks are generated."
        )
    elif has_any_estimate or used_fallback_location or not matches:
        estimate_notice = (
            "Exact cutoff data is not available for every college/round shown. "
            "Results use published KCET 2024 reference ranges and are only an estimate."
        )

    return {
        "conversational_reply": (
            "Based on your KCET rank and category, these branches and colleges may be possible. "
            "Please verify the official KEA cutoff before choosing your options."
        ),
        "input": {
            "rank": rank,
            "rank_display": format_indian_number(rank),
            "category": normalized_cat,
            "branch_code": normalized_branch,
            "branch_name": branch_name,
            "location": normalized_location,
        },
        "availability_status": availability_status,
        "availability_level": availability_level,
        "explanation": explanation,
        "estimate_notice": estimate_notice,
        "results": matches[:12],
        "alternatives": alternatives,
        "disclaimer": (
            "These results are estimates based on previous-year (2024) KCET cutoff references. "
            "Admission is never guaranteed because cutoffs change every year based on applicants, "
            "seat matrix, and counselling rounds. Always verify official cutoffs on KEA "
            "(cetonline.karnataka.gov.in)."
        ),
    }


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

    # KCET RANK PREDICTOR (checked before general kcet suggestion)

    if contains_any(message, [
        "kcet rank predictor",
        "rank predictor",
        "predict rank",
        "predict my rank",
        "college predictor",
        "predict kcet",
    ]):
        return (
            "I have opened the KCET Rank Predictor for you! Please enter your KCET Rank, "
            "Category, preferred Engineering Branch, and preferred Location to see estimated "
            "colleges and admission chances based on previous-year (2024) KCET cutoff data."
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
        kcet_predictor_categories=KCET_PREDICTOR_CATEGORIES,
        kcet_predictor_branches=KCET_PREDICTOR_BRANCHES,
        kcet_predictor_locations=fetch_kcet_locations(),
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


@app.route("/api/kcet-predict", methods=["POST"])
def api_kcet_predict():
    data = request.get_json(silent=True) or {}
    raw_rank = str(data.get("rank", "")).strip()
    category = str(data.get("category", "")).strip().upper()
    branch = str(data.get("branch", "")).strip().upper()
    location = str(data.get("location", "All")).strip() or "All"

    if not raw_rank:
        return jsonify({"error": "Please enter your KCET rank."}), 400

    try:
        rank = int(raw_rank.replace(",", ""))
    except ValueError:
        return jsonify({"error": "KCET rank must be a valid whole number."}), 400

    if rank < 1 or rank > 500000:
        return jsonify({"error": "Please enter a KCET rank between 1 and 5,00,000."}), 400

    if category not in KCET_CATEGORY_MAP:
        return jsonify({"error": "Please select a valid reservation category."}), 400

    if branch not in KCET_BRANCH_NAME_MAP:
        return jsonify({"error": "Please select a valid engineering branch."}), 400

    valid_locations = set(fetch_kcet_locations())
    if location != "All" and location not in valid_locations:
        return jsonify({"error": "Please select a valid college location."}), 400

    return jsonify(predict_kcet_admission(rank, category, branch, location))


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
