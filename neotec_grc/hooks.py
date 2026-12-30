app_name = "neotec_grc"
app_title = "Neotec GRC"
app_publisher = "Neotec"
app_description = "Governance, Risk and Compliance for Frappe and ERPNext"
app_email = "info@neotec.ai"
app_license = "Proprietary"
app_logo_url = "/assets/neotec_grc/images/logo.svg"
add_to_apps_screen = [{"name": app_name, "logo": app_logo_url, "title": app_title, "route": "/app/neotec-grc"}]
before_install = "neotec_grc.install.before_install"
after_install = "neotec_grc.install.after_install"
scheduler_events = {"daily": ["neotec_grc.tasks.daily"]}
doc_events = {
    "GRC AI System": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Action": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Audit": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Control": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Control Test": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Data Request": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Decision": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Evidence": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Finding": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Incident": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Obligation": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Policy": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Processing Activity": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Risk": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Vendor Assessment": {
        "validate": "neotec_grc.guards.validate",
        "on_trash": "neotec_grc.guards.no_delete"
    },
    "GRC Settings": {
        "validate": "neotec_grc.guards.settings"
    }
}
doc_events["File"] = {"on_trash": "neotec_grc.guards.no_file_delete"}
extend_bootinfo = "neotec_grc.client.boot"
app_include_js = "/assets/neotec_grc/js/banner.js"
after_migrate = "neotec_grc.client.role_profiles"
