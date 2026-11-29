import json

import frappe

PAGE_NAME = "education-dashboard"
DEMO_INSTRUCTOR = "demo.instructor@omkar.demo"
REQUIRED_ROLES = ("Instructor",)


def _role_names(doc):
    return [row.role for row in (doc.get("roles") or []) if getattr(row, "role", None)]


def _workspace_name():
    if frappe.db.exists("Workspace", "Education"):
        return "Education"
    return frappe.db.get_value("Workspace", {"title": "Education"}, "name")


def _existing_roles(doc):
    return {row.role for row in (doc.get("roles") or []) if getattr(row, "role", None)}


def _ensure_roles(doc, fieldname="roles"):
    if not doc or not frappe.get_meta(doc.doctype).has_field(fieldname):
        return False
    existing = _existing_roles(doc)
    changed = False
    for role in REQUIRED_ROLES:
        if not frappe.db.exists("Role", role) or role in existing:
            continue
        doc.append(fieldname, {"role": role})
        changed = True
    return changed


def print_access_state():
    state = {
        "page_exists": bool(frappe.db.exists("Page", PAGE_NAME)),
        "role_hooks": frappe.get_hooks("role_home_page"),
    }

    if state["page_exists"]:
        page = frappe.get_doc("Page", PAGE_NAME)
        state["page_roles"] = _role_names(page)

    workspace_name = _workspace_name()
    state["workspace"] = workspace_name
    if workspace_name:
        workspace = frappe.get_doc("Workspace", workspace_name)
        state["workspace_meta"] = {
            "label": getattr(workspace, "label", None),
            "module": getattr(workspace, "module", None),
            "standard": getattr(workspace, "standard", None),
            "type": getattr(workspace, "type", None),
            "type_options": frappe.get_meta("Workspace").get_field("type").options,
        }
        state["workspace_roles"] = _role_names(workspace)
        state["workspace_links"] = []
        state["all_workspace_links"] = []
        for link in workspace.get("links") or []:
            route = getattr(link, "route", "") or ""
            item = {
                "label": getattr(link, "label", ""),
                "route": route,
                "roles": _role_names(link),
            }
            state["all_workspace_links"].append(item)
            if PAGE_NAME in route:
                state["workspace_links"].append(item)

    if frappe.db.exists("User", DEMO_INSTRUCTOR):
        user = frappe.get_doc("User", DEMO_INSTRUCTOR)
        state["instructor_user"] = {
            "roles": [row.role for row in user.get("roles") or []],
            "home_page": getattr(user, "home_page", None),
            "default_workspace": getattr(user, "default_workspace", None),
            "role_profiles": [
                row.role_profile for row in (user.get("role_profiles") or [])
            ],
        }

    state["role_home_pages"] = {
        role: frappe.db.get_value("Role", role, "home_page")
        for role in ("Administrator", "System Manager", "Education Manager", "Instructor")
        if frappe.db.exists("Role", role)
    }

    print(json.dumps(state, indent=2, sort_keys=True))
    return state


def setup_education_dashboard_access():
    changed = []

    if frappe.db.exists("Page", PAGE_NAME):
        page = frappe.get_doc("Page", PAGE_NAME)
        if _ensure_roles(page):
            page.save(ignore_permissions=True)
            changed.append(f"Page:{PAGE_NAME}")

    workspace_name = _workspace_name()
    if workspace_name:
        workspace = frappe.get_doc("Workspace", workspace_name)
        workspace_changed = _ensure_roles(workspace)
        for link in workspace.get("links") or []:
            route = getattr(link, "route", "") or ""
            if PAGE_NAME in route and _ensure_roles(link):
                workspace_changed = True
        if workspace_changed:
            if not getattr(workspace, "type", None):
                workspace.type = "Workspace"
            workspace.flags.ignore_validate = True
            workspace.save(ignore_permissions=True)
            changed.append(f"Workspace:{workspace_name}")

    frappe.clear_cache()
    return changed
