no_cache = 1
sitemap = 0


def get_context(context):
    context.no_header = 1
    context.no_footer = 1
    context.no_breadcrumbs = 1
    context.show_sidebar = 0
    context.base_template = None
    context.body_class = "edu-standalone-page"
