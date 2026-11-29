from frappe.utils import get_assets_json

no_cache = 1
sitemap = 0


def get_context(context):
    context.no_header = 1
    context.no_footer = 1
    context.no_breadcrumbs = 1
    context.show_sidebar = 0
    context.base_template = None
    context.body_class = "edu-standalone-page"

    assets = get_assets_json()
    context.prefetch_assets = [
        {"href": assets[key], "as": kind}
        for key, kind in (
            ("desk.bundle.js", "script"),
            ("controls.bundle.js", "script"),
            ("desk.bundle.css", "style"),
        )
        if assets.get(key)
    ]
