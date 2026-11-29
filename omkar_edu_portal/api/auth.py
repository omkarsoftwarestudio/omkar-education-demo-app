import frappe
from frappe.utils import cstr

from omkar_edu_portal.api.permissions import EDUCATION_USER_ROLE

REDIRECTS = {
    "admin": "/desk/education/education-dashboard",
    "instructor": "/desk/education/education-dashboard",
    "student": "/student-portal",
}

SYSTEM_ADMIN_ROLES = {"Administrator", "System Manager"}
EDUCATION_ADMIN_ROLES = {"Education Manager"}


def _linked_record_exists(doctype, user, filters):
    if not frappe.db.exists("DocType", doctype):
        return False
    try:
        if frappe.db.exists(doctype, filters):
            return True
        if doctype == "Student" and frappe.db.exists(
            "Student", {"student_email_id": user, "enabled": 1}
        ):
            return True
        return False
    except Exception:
        return False


def get_portal_role(user=None):
    user = user or frappe.session.user
    if not user or user == "Guest":
        return None

    roles = set(frappe.get_roles(user))

    if roles & SYSTEM_ADMIN_ROLES:
        return "admin"
    if "Instructor" in roles:
        return "instructor"
    if roles & EDUCATION_ADMIN_ROLES:
        return "admin"
    if "Student" in roles or _linked_record_exists("Student", user, {"user": user, "enabled": 1}):
        return "student"
    return None


def safe_path(value):
    text = cstr(value or "").strip()
    if not text or text.startswith("//") or text.startswith("\\"):
        return None
    if any(ord(character) < 32 for character in text):
        return None
    if "://" in text or "\\" in text or ".." in text or "@" in text:
        return None
    if not text.startswith("/"):
        return None
    path = text.split("?", 1)[0].split("#", 1)[0]
    if not path.startswith("/") or path.startswith("//"):
        return None
    return path.rstrip("/") or "/"


def _student_home_page(user):
    for method in frappe.get_hooks("get_website_user_home_page") or []:
        if not method:
            continue
        try:
            target = frappe.get_attr(method)(user)
        except Exception:
            continue
        if target:
            return safe_path("/" + cstr(target).lstrip("/")) or "/student-portal"
    return "/student-portal"


def landing_path(role, user=None):
    if role in ("admin", "instructor"):
        return REDIRECTS[role]
    if role == "student":
        return _student_home_page(user or frappe.session.user)
    return "/edu-portal"


def _allowed_path(user, path):
    clean = safe_path(path)
    if not clean:
        return None

    role = get_portal_role(user)
    user_roles = set(frappe.get_roles(user))
    if clean.startswith("/desk/"):
        if role not in ("admin", "instructor"):
            return None
        page_name = clean.rstrip("/").split("/")[-1]
        if frappe.db.exists("Page", page_name):
            page = frappe.get_doc("Page", page_name)
            page_roles = {row.role for row in (page.get("roles") or []) if getattr(row, "role", None)}
            if page_roles and not page_roles & user_roles:
                return None
        if "education-dashboard" in clean and frappe.db.exists("Workspace", "Education"):
            workspace = frappe.get_doc("Workspace", "Education")
            workspace_roles = {
                row.role for row in (workspace.get("roles") or []) if getattr(row, "role", None)
            }
            if workspace_roles and not workspace_roles & user_roles:
                return None
        return clean
    if clean.startswith("/student-portal"):
        return clean if role == "student" else None
    if clean in ("/", "/edu-portal"):
        return clean
    return None


def resolve_redirect(role, intended=None, user=None):
    user = user or frappe.session.user
    allowed = _allowed_path(user, intended)
    return allowed or landing_path(role, user)


@frappe.whitelist(allow_guest=True)
def login_and_redirect(usr=None, pwd=None, intended=None):
    from frappe.auth import LoginManager
    from frappe.twofactor import should_run_2fa

    frappe.form_dict["usr"] = cstr(usr).strip()
    frappe.form_dict["pwd"] = pwd or ""

    login_manager = LoginManager()
    login_manager.authenticate(user=frappe.form_dict["usr"], pwd=frappe.form_dict["pwd"])

    if should_run_2fa(login_manager.user):
        frappe.throw("Two-factor authentication is not supported by the education portal sign-in.")

    if login_manager.force_user_to_reset_password():
        frappe.throw(cstr(frappe.local.response.get("message") or "Password reset is required."))

    frappe.form_dict.pop("pwd", None)
    login_manager.post_login()

    message = frappe.local.response.get("message")
    if message not in ("Logged In", "No App"):
        frappe.throw(cstr(message or "Sign-in was not completed."))

    role = get_portal_role()
    return {
        "user": frappe.session.user,
        "role": role,
        "redirect": resolve_redirect(role, intended),
    }


@frappe.whitelist(allow_guest=True)
def session_redirect(intended=None):
    role = get_portal_role()
    if not role:
        return {"user": frappe.session.user, "role": None, "redirect": None}
    return {
        "user": frappe.session.user,
        "role": role,
        "redirect": resolve_redirect(role, intended),
    }


@frappe.whitelist(allow_guest=True)
def get_session_role():
    role = get_portal_role()
    return {
        "user": frappe.session.user,
        "role": role,
        "redirect": landing_path(role) if role else None,
    }


@frappe.whitelist()
def get_redirect(intended=None):
    role = get_portal_role()
    if not role:
        frappe.throw("No education workspace is available for this account.")
    return {"role": role, "redirect": resolve_redirect(role, intended)}


@frappe.whitelist()
def verify_role(selected_role=None, intended=None):
    selected = cstr(selected_role).strip().lower()
    selected = "student" if selected == "student-portal" else selected
    if selected not in REDIRECTS:
        frappe.throw("Select a valid role.")

    role = get_portal_role()
    if not role:
        frappe.throw("No education workspace is available for this account.")
    if role != selected:
        frappe.throw("The selected role does not match this account. You have been signed out.")

    return {
        "user": frappe.session.user,
        "role": role,
        "redirect": resolve_redirect(role, intended),
    }


@frappe.whitelist(allow_guest=True)
def get_csrf_token():
    return frappe.sessions.get_csrf_token()


@frappe.whitelist(allow_guest=True)
def create_user(full_name=None, email=None, password=None):
    if not full_name or not email or not password:
        frappe.throw("Full name, email, and password are required.")

    full_name = str(full_name).strip()
    email = str(email).strip()
    password = str(password)

    if not full_name:
        frappe.throw("Full name is required.")

    if len(password) < 8:
        frappe.throw("Password must be at least 8 characters long.")

    if "@" not in email or "." not in email.split("@")[-1]:
        frappe.throw("Please enter a valid email address.")

    if frappe.db.exists("User", {"email": email}):
        frappe.throw("An account with this email already exists.")

    try:
        user = frappe.new_doc("User")
        user.email = email
        user.first_name = full_name
        user.enabled = 1
        user.send_welcome_email = 0
        user.append_roles(EDUCATION_USER_ROLE)
        user.new_password = password
        user.insert(ignore_permissions=True)
    except frappe.ValidationError:
        frappe.throw("Please choose a stronger, unique password. Common or weak passwords are not allowed.")

    return {
        "success": True,
        "message": "Account created successfully. Please sign in.",
    }
