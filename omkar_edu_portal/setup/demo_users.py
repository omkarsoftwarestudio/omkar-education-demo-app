import secrets
import string

import frappe
from frappe.utils import add_days, today

DEMO_USERS = {
    "admin": "demo.admin@omkar.demo",
    "instructor": "demo.instructor@omkar.demo",
    "student": "demo.student@omkar.demo",
}

DEMO_ROLES = {
    "admin": (
        "System Manager",
        "Education Manager",
        "Academics User",
        "Accounts Manager",
        "Accounts User",
        "HR Manager",
        "HR User",
        "Leave Approver",
    ),
    "instructor": (
        "Education Manager",
        "Instructor",
        "HR User",
        "Education User",
        "Employee",
    ),
    "student": ("Student",),
}

DEMO_COURSES = ("Science", "Mathematics", "English")
DEMO_ACADEMIC_YEAR = "2026-27 Demo"
DEMO_TERM_NAME = "Demo Semester"
DEMO_ACADEMIC_TERM = f"{DEMO_ACADEMIC_YEAR} ({DEMO_TERM_NAME})"


def _demo_group_name(course):
    return f"Demo Class 1-A {course} (2026-27)"


def generate_password():
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    while True:
        value = "".join(secrets.choice(alphabet) for _ in range(20))
        if (
            any(char.islower() for char in value)
            and any(char.isupper() for char in value)
            and any(char.isdigit() for char in value)
            and any(char in "!@#$%^&*" for char in value)
        ):
            return value


def _has_field(doctype, fieldname):
    try:
        return frappe.get_meta(doctype).has_field(fieldname)
    except Exception:
        return False


def _preferred(doctype, values):
    for value in values:
        if value and frappe.db.exists(doctype, value):
            return value
    return frappe.db.get_value(doctype, {}, "name")


def _available_courses():
    courses = [
        course
        for course in DEMO_COURSES
        if frappe.db.exists("Course", course)
    ]
    if courses:
        return courses
    return frappe.get_all("Course", pluck="name", limit_page_length=3, order_by="name asc")


def ensure_user(
    email,
    first_name,
    last_name,
    roles,
    password=None,
    role_profile=None,
    sync_access=False,
):
    existing = frappe.db.exists("User", email)
    doc = frappe.get_doc("User", email) if existing else frappe.new_doc("User")

    if not existing:
        doc.email = email
        doc.first_name = first_name
        doc.last_name = last_name
        doc.user_type = "System User"
        doc.send_welcome_email = 0
        doc.enabled = 1
        doc.new_password = password

    doc.enabled = 1

    if sync_access:
        valid_roles = []
        for role in roles:
            if frappe.db.exists("Role", role) and role not in valid_roles:
                valid_roles.append(role)
        doc.set("roles", [{"role": role} for role in valid_roles])

        if _has_field("User", "role_profiles"):
            if role_profile and frappe.db.exists("Role Profile", role_profile):
                doc.set("role_profiles", [{"role_profile": role_profile}])
            else:
                doc.set("role_profiles", [])

        if _has_field("User", "module_profile"):
            doc.module_profile = None
        if _has_field("User", "block_modules"):
            doc.set("block_modules", [])
        if _has_field("User", "default_workspace"):
            doc.default_workspace = None
        if _has_field("User", "home_page"):
            doc.home_page = None
    else:
        assigned = {row.role for row in doc.roles}
        for role in roles:
            if frappe.db.exists("Role", role) and role not in assigned:
                doc.append("roles", {"role": role})

    if existing:
        doc.save(ignore_permissions=True)
    else:
        doc.insert(ignore_permissions=True)

    frappe.clear_cache(user=email)
    return not existing


def get_company():
    company = frappe.defaults.get_global_default("company")
    if company and frappe.db.exists("Company", company):
        return company
    return frappe.db.get_value("Company", {}, "name")


def get_gender():
    genders = frappe.get_all("Gender", pluck="name", order_by="name asc")
    return "Male" if "Male" in genders else (genders[0] if genders else None)


def ensure_employee(email):
    if frappe.db.exists("Employee", {"user_id": email}):
        return

    company = get_company()
    gender = get_gender()
    if not company or not gender:
        return

    meta = frappe.get_meta("Employee")
    doc = frappe.new_doc("Employee")
    doc.first_name = "Demo"
    doc.last_name = "Instructor"
    doc.user_id = email
    doc.status = "Active"
    doc.company = company
    doc.gender = gender
    doc.date_of_birth = "1990-01-01"
    doc.date_of_joining = today()
    if meta.has_field("employee_name"):
        doc.employee_name = "Demo Instructor"
    doc.insert(ignore_permissions=True)


def ensure_instructor(email, group_name=None, courses=None, program=None, academic_year=None):
    name = frappe.db.get_value("Instructor", {"custom_instructor_email": email}, "name")
    if not name:
        name = frappe.db.get_value("Instructor", {"instructor_name": "Demo Instructor"}, "name")

    doc = frappe.get_doc("Instructor", name) if name else frappe.new_doc("Instructor")
    doc.instructor_name = "Demo Instructor"
    if _has_field("Instructor", "custom_instructor_email"):
        doc.custom_instructor_email = email
    if _has_field("Instructor", "status"):
        doc.status = "Active"

    employee = frappe.db.get_value("Employee", {"user_id": email}, "name")
    if employee and _has_field("Instructor", "employee"):
        doc.employee = employee

    if _has_field("Instructor", "instructor_log") and group_name and courses:
        doc.set(
            "instructor_log",
            [
                {
                    "academic_year": academic_year,
                    "program": program,
                    "course": course,
                    "student_group": _demo_group_name(course),
                    "other_details": "Demo instructor assignment",
                }
                for course in courses
            ],
        )

    if name:
        doc.save(ignore_permissions=True)
    else:
        doc.insert(ignore_permissions=True)

    return doc.name


def ensure_student(email):
    name = frappe.db.get_value("Student", {"user": email}, "name")
    if name:
        return name

    meta = frappe.get_meta("Student")
    doc = frappe.new_doc("Student")
    doc.first_name = "Demo"
    doc.last_name = "Student"
    doc.student_name = "Demo Student"
    if meta.has_field("student_email_id"):
        doc.student_email_id = email
    if meta.has_field("user"):
        doc.user = email
    if meta.has_field("enabled"):
        doc.enabled = 1
    doc.insert(ignore_permissions=True)
    return doc.name


def _group_student_ids(demo_student_id):
    preferred = [
        "virat@gmail.com",
        "rajkumar@gmail.com",
        "dhoni@gmail.com",
    ]
    ids = []
    for email in preferred:
        name = frappe.db.get_value("Student", {"user": email}, "name")
        if name and name not in ids:
            ids.append(name)
    if demo_student_id and demo_student_id not in ids:
        ids.insert(0, demo_student_id)
    if not ids:
        ids = frappe.get_all(
            "Student",
            filters={"enabled": 1},
            pluck="name",
            limit_page_length=3,
            order_by="name asc",
        )
    return ids


def ensure_enrollment(student_id, program, academic_year, academic_term, courses):
    meta = frappe.get_meta("Program Enrollment")
    filters = {
        "student": student_id,
        "program": program,
        "academic_year": academic_year,
        "academic_term": academic_term,
    }
    name = frappe.db.get_value("Program Enrollment", filters, "name")
    doc = frappe.get_doc("Program Enrollment", name) if name else frappe.new_doc("Program Enrollment")

    if not name:
        doc.student = student_id
        doc.enrollment_date = today()
        if meta.has_field("student_name"):
            doc.student_name = frappe.db.get_value("Student", student_id, "student_name")
        if meta.has_field("program") and program:
            doc.program = program
        if meta.has_field("academic_year") and academic_year:
            doc.academic_year = academic_year
        if meta.has_field("academic_term") and academic_term:
            doc.academic_term = academic_term
        if meta.has_field("status"):
            doc.status = "Enrolled"
        if meta.has_field("student_category") and frappe.db.exists("Student Category", "General"):
            doc.student_category = "General"

    changed = False
    if meta.has_field("courses"):
        enrolled = {row.course for row in doc.courses}
        for course in courses or []:
            if course in enrolled:
                continue
            doc.append(
                "courses",
                {
                    "course": course,
                    "course_name": frappe.db.get_value("Course", course, "course_name"),
                },
            )
            changed = True

    if name:
        if changed:
            doc.save(ignore_permissions=True)
        return

    doc.insert(ignore_permissions=True)
    doc.docstatus = 1
    doc.save(ignore_permissions=True)


def ensure_group(
    instructor_name,
    student_ids,
    program,
    courses,
    academic_year,
    academic_term,
):
    meta = frappe.get_meta("Student Group")
    names = []

    for course in courses or []:
        group_name = _demo_group_name(course)
        doc = (
            frappe.get_doc("Student Group", group_name)
            if frappe.db.exists("Student Group", group_name)
            else frappe.new_doc("Student Group")
        )
        doc.student_group_name = group_name
        if meta.has_field("group_based_on"):
            doc.group_based_on = "Course"
        if meta.has_field("program") and program:
            doc.program = program
        if meta.has_field("course") and course:
            doc.course = course
        if meta.has_field("academic_year") and academic_year:
            doc.academic_year = academic_year
        if meta.has_field("academic_term") and academic_term:
            doc.academic_term = academic_term
        if meta.has_field("max_strength"):
            doc.max_strength = 25
        if meta.has_field("disabled"):
            doc.disabled = 0
        if meta.has_field("instructors"):
            doc.set(
                "instructors",
                [
                    {
                        "instructor": instructor_name,
                        "instructor_name": "Demo Instructor",
                    }
                ],
            )
        if meta.has_field("students"):
            doc.set(
                "students",
                [
                    {
                        "student": student_id,
                        "student_name": frappe.db.get_value("Student", student_id, "student_name"),
                        "group_roll_number": index + 1,
                        "active": 1,
                    }
                    for index, student_id in enumerate(student_ids)
                ],
            )

        if doc.name:
            doc.save(ignore_permissions=True)
        else:
            doc.insert(ignore_permissions=True)
        names.append(doc.name)

    return names


def ensure_room():
    room = frappe.db.get_value("Room", {}, "name")
    if room:
        return room
    if not frappe.db.exists("DocType", "Room"):
        return None
    doc = frappe.new_doc("Room")
    doc.room_name = "Demo Room"
    doc.insert(ignore_permissions=True)
    return doc.name


def ensure_schedules(instructor_name, program, courses):
    room = ensure_room()
    sessions = [
        (today(), courses[0], "09:00:00", "10:00:00"),
        (today(), courses[1 % len(courses)], "11:00:00", "12:00:00"),
        (
            add_days(today(), 1),
            courses[2 % len(courses)],
            "10:00:00",
            "11:00:00",
        ),
    ]

    expected_groups = [_demo_group_name(course) for course in courses if course]
    if expected_groups:
        frappe.db.delete(
            "Course Schedule",
            {
                "instructor": instructor_name,
                "student_group": ["not in", expected_groups],
            },
        )

    for date, course, from_time, to_time in sessions:
        if not course:
            continue
        group_name = _demo_group_name(course)
        filters = {
            "instructor": instructor_name,
            "student_group": group_name,
            "course": course,
            "schedule_date": date,
            "from_time": from_time,
        }
        if frappe.db.exists("Course Schedule", filters):
            continue

        meta = frappe.get_meta("Course Schedule")
        doc = frappe.new_doc("Course Schedule")
        doc.student_group = group_name
        doc.instructor = instructor_name
        if meta.has_field("instructor_name"):
            doc.instructor_name = "Demo Instructor"
        if meta.has_field("program") and program:
            doc.program = program
        if meta.has_field("course"):
            doc.course = course
        if meta.has_field("room") and room:
            doc.room = room
        if meta.has_field("schedule_date"):
            doc.schedule_date = date
        if meta.has_field("from_time"):
            doc.from_time = from_time
        if meta.has_field("to_time"):
            doc.to_time = to_time
        if meta.has_field("title"):
            doc.title = f"{course} by Demo Instructor"
        doc.insert(ignore_permissions=True)


def ensure_attendance(student_ids, group_name):
    statuses = ("Present", "Absent", "Leave")
    for offset in range(6, -1, -1):
        date = add_days(today(), -offset)
        for index, student_id in enumerate(student_ids):
            existing = frappe.db.get_value(
                "Student Attendance",
                {"student": student_id, "date": date},
                "name",
            )
            if existing:
                if group_name:
                    frappe.db.set_value("Student Attendance", existing, "student_group", group_name)
                continue

            status = "Present"
            if offset in (1, 4) and index == 0:
                status = "Absent"
            elif offset in (2, 5) and index == 1:
                status = "Leave"
            elif offset == 3 and index == 2:
                status = "Absent"
            if status not in statuses:
                status = "Present"

            meta = frappe.get_meta("Student Attendance")
            doc = frappe.new_doc("Student Attendance")
            doc.student = student_id
            if meta.has_field("student_name"):
                doc.student_name = frappe.db.get_value("Student", student_id, "student_name")
            if meta.has_field("student_group") and group_name:
                doc.student_group = group_name
            if meta.has_field("date"):
                doc.date = date
            if meta.has_field("status"):
                doc.status = status
            doc.insert(ignore_permissions=True)
            doc.docstatus = 1
            doc.save(ignore_permissions=True)


def ensure_academic_period():
    start = add_days(today(), -120)
    end = add_days(today(), 180)

    if not frappe.db.exists("Academic Year", DEMO_ACADEMIC_YEAR):
        doc = frappe.new_doc("Academic Year")
        doc.academic_year_name = DEMO_ACADEMIC_YEAR
        doc.year_start_date = start
        doc.year_end_date = end
        doc.insert(ignore_permissions=True)

    if not frappe.db.exists("Academic Term", DEMO_ACADEMIC_TERM):
        doc = frappe.new_doc("Academic Term")
        doc.academic_year = DEMO_ACADEMIC_YEAR
        doc.term_name = DEMO_TERM_NAME
        doc.term_start_date = start
        doc.term_end_date = end
        if _has_field("Academic Term", "title"):
            doc.title = DEMO_ACADEMIC_TERM
        doc.insert(ignore_permissions=True)

    return DEMO_ACADEMIC_YEAR, DEMO_ACADEMIC_TERM


def setup_demo_users():
    generated = {}

    for role, email in DEMO_USERS.items():
        password = generate_password()
        created = ensure_user(
            email,
            "Demo",
            role.title(),
            DEMO_ROLES[role],
            password=password,
            role_profile="Instructor" if role == "instructor" else None,
            sync_access=role != "admin",
        )
        if created:
            generated[email] = password

    instructor_email = DEMO_USERS["instructor"]
    student_email = DEMO_USERS["student"]

    ensure_employee(instructor_email)

    program = _preferred("Program", ["Class 1-A", "Class 1-B", "Class 2-A"])
    academic_year, academic_term = ensure_academic_period()
    courses = _available_courses()

    demo_student_id = ensure_student(student_email)
    student_ids = _group_student_ids(demo_student_id)
    for student_id in student_ids:
        ensure_enrollment(student_id, program, academic_year, academic_term, courses)

    instructor_name = ensure_instructor(instructor_email)
    group_names = ensure_group(
        instructor_name,
        student_ids,
        program,
        courses,
        academic_year,
        academic_term,
    )
    if group_names:
        frappe.db.delete(
            "Student Group Instructor",
            {
                "instructor": instructor_name,
                "parenttype": "Student Group",
                "parent": ["not in", group_names],
            },
        )
    ensure_instructor(
        instructor_email,
        group_names[0] if group_names else None,
        courses,
        program,
        academic_year,
    )
    ensure_schedules(instructor_name, program, courses)
    ensure_attendance(student_ids, group_names[0] if group_names else None)

    frappe.db.commit()

    for email, password in generated.items():
        print(f"DEMO_PASSWORD {email} {password}")

    return generated
