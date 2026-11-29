app_name = "omkar_edu_portal"
app_title = "Omkar Edu Portal"
app_publisher = "Omkar Software Solution"
app_description = "Custom education portal with Omkar branding and role-aware sign-in."
app_email = "omkarenterprises1330@gmail.com"
app_license = "mit"

get_website_user_home_page = "omkar_edu_portal.redirects.get_role_home_page"

on_login = [
	"omkar_edu_portal.api.login_redirect.redirect_student_after_login",
]

after_request = [
	"omkar_edu_portal.api.login_redirect.rewrite_student_login_response",
]

fixtures = [
	{
		"dt": "Custom Field",
		"filters": [
			[
				"dt",
				"in",
				["Instructor", "Student", "Course Enrollment"]
			]
		],
	},
	{
		"dt": "Property Setter",
		"filters": [
			[
				"doc_type",
				"in",
				["Instructor", "Student", "Course Enrollment"]
			]
		],
	},
]

from omkar_edu_portal.api.permissions import RESTRICTED_FOR_STUDENTS  # noqa: E402

permission_query_conditions = {
	doctype: "omkar_edu_portal.api.permissions.student_query_conditions"
	for doctype in RESTRICTED_FOR_STUDENTS
}

has_permission = {
	doctype: "omkar_edu_portal.api.permissions.student_has_permission"
	for doctype in RESTRICTED_FOR_STUDENTS
}

permission_query_conditions["Course"] = (
	"omkar_edu_portal.api.permissions.course_query_conditions"
)

has_permission["Course"] = "omkar_edu_portal.api.permissions.course_has_permission"

doc_events = {
	"Payment Entry": {
		"on_submit": "omkar_edu_portal.api.payment.payment_entry_submitted",
		"on_cancel": "omkar_edu_portal.api.student_notifications.payment_entry_cancelled",
	},
	"Sales Invoice": {
		"on_submit": "omkar_edu_portal.api.student_notifications.sales_invoice_submitted",
		"on_cancel": "omkar_edu_portal.api.student_notifications.sales_invoice_cancelled",
	},
	"Student Attendance": {
		"on_submit": "omkar_edu_portal.api.student_notifications.attendance_submitted",
		"on_update_after_submit": "omkar_edu_portal.api.student_notifications.attendance_updated",
	},
	"Student Leave Application": {
		"on_submit": "omkar_edu_portal.api.student_notifications.leave_approved",
		"on_cancel": "omkar_edu_portal.api.student_notifications.leave_rejected",
	},
	"Assessment Result": {
		"on_submit": "omkar_edu_portal.api.student_notifications.assessment_result_submitted"
	},
	"Assessment Plan": {
		"on_submit": "omkar_edu_portal.api.student_notifications.assessment_plan_submitted"
	},
	"Student Group": {
		"after_insert": "omkar_edu_portal.api.messages.student_group_after_insert",
		"on_update": "omkar_edu_portal.api.messages.student_group_on_update",
		"after_rename": "omkar_edu_portal.api.messages.student_group_after_rename",
		"on_trash": "omkar_edu_portal.api.messages.student_group_on_trash",
	},
}

scheduler_events = {
	"daily": ["omkar_edu_portal.api.student_notifications.notify_upcoming_classes"]
}

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "omkar_edu_portal",
# 		"logo": "/assets/omkar_edu_portal/logo.png",
# 		"title": "Omkar Edu Portal",
# 		"route": "/omkar_edu_portal",
# 		"has_permission": "omkar_edu_portal.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `omkar_edu_portal/dock/omkar_edu_portal/omkar_edu_portal.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/omkar_edu_portal/css/omkar_edu_portal.css"
app_include_js = "/assets/omkar_edu_portal/js/messages_notifications.js?v=11"

# include js, css files in header of web template
web_include_css = "/assets/omkar_edu_portal/css/landing.css"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "omkar_edu_portal/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "omkar_edu_portal/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
home_page = "edu-portal"

# website user home page is resolved by
# omkar_edu_portal.redirects.get_role_home_page via get_website_user_home_page.

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "omkar_edu_portal.utils.jinja_methods",
# 	"filters": "omkar_edu_portal.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "omkar_edu_portal.install.before_install"
after_install = [
	"omkar_edu_portal.setup.demo_users.setup_demo_users",
	"omkar_edu_portal.setup.workspace_access.setup_education_dashboard_access",
]
after_migrate = "omkar_edu_portal.setup.workspace_access.setup_education_dashboard_access"

# Uninstallation
# ------------

# before_uninstall = "omkar_edu_portal.uninstall.before_uninstall"
# after_uninstall = "omkar_edu_portal.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "omkar_edu_portal.utils.before_app_install"
# after_app_install = "omkar_edu_portal.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "omkar_edu_portal.utils.before_app_uninstall"
# after_app_uninstall = "omkar_edu_portal.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "omkar_edu_portal.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "omkar_edu_portal.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "omkar_edu_portal.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["omkar_edu_portal.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"omkar_edu_portal.tasks.all"
# 	],
# 	"daily": [
# 		"omkar_edu_portal.tasks.daily"
# 	],
# 	"hourly": [
# 		"omkar_edu_portal.tasks.hourly"
# 	],
# 	"weekly": [
# 		"omkar_edu_portal.tasks.weekly"
# 	],
# 	"monthly": [
# 		"omkar_edu_portal.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "omkar_edu_portal.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "omkar_edu_portal.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "omkar_edu_portal.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "omkar_edu_portal.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["omkar_edu_portal.utils.before_request"]
# after_request = ["omkar_edu_portal.utils.after_request"]

# Job Events
# ----------
# before_job = ["omkar_edu_portal.utils.before_job"]
# after_job = ["omkar_edu_portal.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"omkar_edu_portal.auth.validate"
# ]

# on_social_login = "omkar_edu_portal.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

