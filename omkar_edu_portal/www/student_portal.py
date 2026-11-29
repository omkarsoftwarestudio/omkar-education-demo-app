from pathlib import Path

import frappe

no_cache = 1
sitemap = 0


def _asset(pattern):
    assets_dir = (
        Path(frappe.get_app_path("omkar_edu_portal")) / "public" / "frontend" / "assets"
    )
    matches = list(assets_dir.glob(pattern))
    if not matches:
        return ""
    latest = max(matches, key=lambda path: path.stat().st_mtime)
    return "/assets/omkar_edu_portal/frontend/assets/" + latest.name


def get_context(context):
    context.csrf_token = frappe.sessions.get_csrf_token()
    context.index_js = _asset("index.*.js")
    context.vendor_js = _asset("vendor.*.js")
    context.vendor_css = _asset("vendor.*.css")
    context.index_css = _asset("index.*.css")
