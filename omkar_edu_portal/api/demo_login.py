import frappe
from frappe.utils import cstr

from omkar_edu_portal.api.auth import REDIRECTS, get_portal_role, resolve_redirect

DEMO_USERS = {
    "admin": "demo.admin@omkar.demo",
    "instructor": "demo.instructor@omkar.demo",
    "student": "demo.student@omkar.demo",
}

REQUIRED_ROLES = {
    "admin": {"System Manager", "Education Manager", "Academics User"},
    "instructor": {"Education Manager", "Instructor", "HR User", "Education User", "Employee"},
    "student": {"Student"},
}

RATE_LIMIT = 12
RATE_WINDOW_SECONDS = 60


def get_client_ip():
    request = getattr(frappe.local, "request", None)
    if request is None:
        return "cli"
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "unknown"


def check_guard():
    if not frappe.conf.get("omkar_demo_login"):
        frappe.throw(
            "Demo quick login is disabled on this site.",
            frappe.PermissionError,
        )


def check_rate_limit(role):
    key = f"omkar_demo_login:{get_client_ip()}:{role}"
    count = frappe.cache.get_value(key) or 0
    if count >= RATE_LIMIT:
        frappe.throw(
            "Too many demo sign-in attempts. Please wait a minute.",
            frappe.PermissionError,
        )
    frappe.cache.set_value(key, count + 1, expires_in_sec=RATE_WINDOW_SECONDS)


def validate_demo_user(role, user):
    if user not in DEMO_USERS.values() or user == "Administrator":
        frappe.throw("This account is not a demo account.", frappe.PermissionError)
    if not frappe.db.exists("User", user):
        frappe.throw("The demo account is not available.", frappe.PermissionError)
    if not frappe.db.get_value("User", user, "enabled"):
        frappe.throw("The demo account is disabled.", frappe.PermissionError)
    roles = set(frappe.get_roles(user))
    if not REQUIRED_ROLES[role].issubset(roles):
        frappe.throw("The demo account is missing required roles.", frappe.PermissionError)


@frappe.whitelist(allow_guest=True)
def quick_login(role=None, intended=None):
    check_guard()
    selected = cstr(role).strip().lower()
    if selected not in DEMO_USERS:
        frappe.throw("Select a valid demo role.", frappe.PermissionError)

    user = DEMO_USERS[selected]
    check_rate_limit(selected)
    validate_demo_user(selected, user)

    frappe.local.login_manager.login_as(user)
    actual_role = get_portal_role(user) or selected

    return {
        "user": user,
        "role": actual_role,
        "redirect": resolve_redirect(actual_role, intended, user),
    }
