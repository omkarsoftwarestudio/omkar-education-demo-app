import json

import frappe


def _safe(fields, doctype, filters=None, limit=50):
    try:
        return frappe.get_all(doctype, fields=fields, filters=filters or {}, limit=limit)
    except Exception as error:
        return [{"error": str(error)}]


def _fields(doctype):
    try:
        return [field.fieldname for field in frappe.get_meta(doctype).fields]
    except Exception as error:
        return ["error: " + str(error)]


def _wanted_fields(doctype, wanted):
    fields = _fields(doctype)
    if fields and str(fields[0]).startswith("error:"):
        return ["name"]
    forced = [field for field in ("name", "parent", "parenttype") if field in wanted]
    selected = [field for field in wanted if field in fields and field not in forced]
    return forced + selected


def _user_details(email):
    if not email:
        return {}
    try:
        user_doc = frappe.get_doc("User", email)
    except Exception:
        return {}
    user = {
        key: user_doc.get(key)
        for key in [
            "name",
            "email",
            "full_name",
            "user_type",
            "role_profile_name",
            "role_profiles",
            "module_profile",
            "block_modules",
            "home_page",
            "default_workspace",
            "enabled",
        ]
        if user_doc.get(key) not in (None, "", [], {})
    }
    roles = frappe.get_all("Has Role", filters={"parent": email, "parenttype": "User"}, fields=["role"], limit=100)
    employee = _safe(["name", "employee_name", "user_id", "status"], "Employee", {"user_id": email}, 5)
    instructor = _safe(["name", "instructor_name", "employee", "custom_instructor_email"], "Instructor", {"custom_instructor_email": email}, 5)
    student = _safe(["name", "student_name", "user", "student_email_id"], "Student", {"user": email}, 5)
    return {
        "user": user,
        "roles": [row.role for row in roles],
        "employee": employee,
        "instructor": instructor,
        "student": student,
    }


def print_report():
    instructor_rows = _safe(["*"], "Instructor", {}, 30)
    student_rows = _safe(["name", "student_name", "user", "student_email_id"], "Student", {}, 30)
    emails = []
    for row in instructor_rows:
        for key in ("user", "custom_instructor_email", "email"):
            if row.get(key) and row.get(key) not in emails:
                emails.append(row.get(key))
    for row in student_rows:
        if row.get("user") and row.get("user") not in emails:
            emails.append(row.get("user"))

    doctypes = [
        "Student",
        "Instructor",
        "Student Attendance",
        "Student Group",
        "Course",
        "Course Schedule",
        "Program",
        "Assessment Plan",
        "Assessment Result",
        "Fees",
        "Sales Invoice",
    ]
    perm_report = {}
    for doctype in doctypes:
        perms = frappe.get_all(
            "DocPerm",
            filters={"parent": doctype},
            fields=["role", "read", "write", "create", "submit", "cancel", "amend"],
            order_by="role asc",
            limit=100,
        )
        perm_report[doctype] = [
            {
                "role": row.role,
                "rights": "".join(
                    key[0].upper()
                    for key in ("read", "write", "create", "submit", "cancel", "amend")
                    if row.get(key)
                ),
            }
            for row in perms
        ]

    workspaces = _safe(["name", "title", "module", "public"], "Workspace", {}, 100)
    instructor_logs = {
        row["name"]: _safe(["*"], "Instructor Log", {"parent": row["name"]}, 50)
        for row in instructor_rows
        if row.get("name")
    }
    student_enrollments = {
        row["name"]: _safe(["*"], "Program Enrollment", {"student": row["name"]}, 20)
        for row in student_rows
        if row.get("name")
    }
    student_groups = {
        row["name"]: _safe(["*"], "Student Group Student", {"student": row["name"]}, 20)
        for row in student_rows
        if row.get("name")
    }

    masters = {
        doctype: _safe(
            _wanted_fields(doctype, wanted),
            doctype,
            {},
            limit,
        )
        for doctype, wanted, limit in [
            ("Program", ["name", "program_name"], 100),
            ("Course", ["name", "course_name"], 100),
            ("Academic Year", ["name"], 100),
            ("Academic Term", ["name"], 100),
            ("Batch", ["name"], 100),
            (
                "Student Group",
                [
                    "name",
                    "student_group_name",
                    "program",
                    "course",
                    "batch",
                    "academic_year",
                    "academic_term",
                    "disabled",
                ],
                200,
            ),
            (
                "Student Group Instructor",
                ["parent", "parenttype", "instructor", "instructor_name"],
                300,
            ),
            (
                "Student Group Student",
                [
                    "parent",
                    "parenttype",
                    "student",
                    "student_name",
                    "group_roll_number",
                    "active",
                ],
                300,
            ),
            (
                "Course Schedule",
                [
                    "name",
                    "student_group",
                    "instructor",
                    "program",
                    "course",
                    "schedule_date",
                    "from_time",
                    "to_time",
                    "title",
                ],
                300,
            ),
            (
                "Student Attendance",
                [
                    "name",
                    "student",
                    "course_schedule",
                    "student_group",
                    "date",
                    "status",
                ],
                300,
            ),
        ]
    }

    report = {
        "masters": masters,
        "student_enrollments": student_enrollments,
        "student_group_students": student_groups,
        "instructor_log_meta_fields": _fields("Instructor Log"),
        "instructor_logs": instructor_logs,
        "instructor_meta_fields": _fields("Instructor"),
        "student_meta_fields": _fields("Student"),
        "student_group_meta_fields": _fields("Student Group"),
        "course_schedule_meta_fields": _fields("Course Schedule"),
        "student_attendance_meta_fields": _fields("Student Attendance"),
        "instructors": instructor_rows,
        "students": student_rows,
        "users": {email: _user_details(email) for email in emails[:12]},
        "docperms": perm_report,
        "workspaces": workspaces,
        "demo_users": {
            email: _user_details(email)
            for email in [
                "demo.admin@omkar.demo",
                "demo.instructor@omkar.demo",
                "demo.student@omkar.demo",
            ]
        },
    }
    print("AUDIT_START")
    print(json.dumps(report, default=str, indent=2))
    print("AUDIT_END")


def _access_summary(email):
    doc = frappe.get_doc("User", email)
    return {
        "user_type": doc.user_type,
        "roles": [row.role for row in doc.roles],
        "role_profiles": [row.role_profile for row in doc.role_profiles],
        "module_profile": doc.get("module_profile"),
        "block_modules": [row.module for row in doc.get("block_modules") or []],
        "home_page": doc.get("home_page"),
        "default_workspace": doc.get("default_workspace"),
    }


def print_demo_state():
    dashboard = frappe.get_attr("backend_custom_app.api.education.get_dashboard")
    keys = (
        "mode",
        "students_count",
        "courses",
        "groups",
        "sessions_count",
        "today_sessions",
        "upcoming_sessions",
        "pending_leave_requests",
        "attendance",
        "filters",
    )

    frappe.set_user("demo.instructor@omkar.demo")
    instructor_payload = dashboard()

    frappe.set_user("demo.student@omkar.demo")
    student_payload = dashboard()

    report = {
        "instructor_access": _access_summary("demo.instructor@omkar.demo"),
        "student_access": _access_summary("demo.student@omkar.demo"),
        "instructor_dashboard": {
            key: instructor_payload.get(key)
            for key in keys
            if key in instructor_payload
        },
        "student_dashboard": {
            key: student_payload.get(key)
            for key in keys
            if key in student_payload
        },
    }
    print("DEMO_STATE_START")
    print(json.dumps(report, default=str, indent=2))
    print("DEMO_STATE_END")
