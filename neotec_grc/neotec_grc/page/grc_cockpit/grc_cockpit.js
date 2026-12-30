frappe.pages["grc-cockpit"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("GRC Cockpit"), single_column: true });
	const esc = (v) => frappe.utils.escape_html(String(v ?? ""));
	const $b = $('<div class="nc"></div>').appendTo(page.main);
	const css = `.nc{background:#0f2236;color:#dbe6f1;border-radius:14px;padding:16px;display:grid;gap:12px}
.nc a{color:#7fe0c0;cursor:pointer}.nc-nav{display:flex;gap:14px;flex-wrap:wrap}
.nc-k{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.nc-row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.nc-c{background:#16314a;border-radius:10px;padding:14px;min-width:0;overflow-x:auto}.nc-c b.v{display:block;font-size:28px;color:#fff}
.nc-h{display:grid;grid-template-columns:20px repeat(5,1fr);gap:5px;text-align:center}.nc-h div{padding:7px;border-radius:5px}
.nc-bars{display:flex;align-items:flex-end;gap:6px;height:150px}.nc-bars>div{flex:1;display:flex;gap:2px;align-items:flex-end;height:100%}
.nc-bars i{flex:1;background:#7fe0c0}.nc-bars i+i{background:#f26b4f}.nc table{width:100%}.nc td{padding:4px}
@media(max-width:900px){.nc-k{grid-template-columns:1fr 1fr}.nc-row{grid-template-columns:1fr}}`;
	$("<style>").text(css).appendTo($b.parent());
	let mode = "residual", data;
	const card = (title, body) => `<div class="nc-c"><h5 style="color:#fff">${title}</h5>${body || __("Nothing to show")}</div>`;
	const draw = () => {
		let heat = "";
		for (let l = 5; l > 0; l--) {
			heat += `<div>${l}</div>`;
			for (let i = 1; i <= 5; i++) {
				const n = data.risks.filter((r) => r[mode + "_likelihood"] == l && r[mode + "_impact"] == i).length;
				const colour = l * i >= 20 ? "#b83b2e" : l * i >= 12 ? "#c8731d" : l * i >= 6 ? "#a8911f" : "#24705a";
				heat += `<div data-l="${l}" data-i="${i}" style="background:${colour};cursor:pointer">${n || "&nbsp;"}</div>`;
			}
		}
		heat += "<div></div>" + [1, 2, 3, 4, 5].map((i) => `<div>${i}</div>`).join("");
		const max = Math.max(1, ...data.weeks.map((w) => w[0]));
		const bars = data.weeks.map((w) => `<div title="${w[0]} tested, ${w[1]} exceptions"><i style="height:${100 * w[0] / max}%"></i><i style="height:${100 * w[1] / max}%"></i></div>`).join("");
		const link = (dt, name, text) => `<a href="${frappe.utils.get_form_link(dt, name)}">${esc(text)}</a>`;
		const table = (list) => list.length ? `<table>${list.join("")}</table>` : "";
		$b.html(`<div class="nc-nav">${["Risk", "Control", "Obligation", "Audit", "Finding", "Incident", "Policy"].map((d) => `<a data-dt="GRC ${d}">${__(d)}</a>`).join("")}<a data-page="grc-process-map">${__("Process Map")}</a></div>
		<div class="nc-k">${data.kpis.map(([t, v, d]) => `<div class="nc-c">${__(t)}<b class="v">${v}</b><a data-dt="${d}">${__("Open list")}</a></div>`).join("")}</div>
		<div class="nc-row">${card(`${__("Risk heat map")} · <a class="nc-mode">${__(mode)}</a>`, `<div class="nc-h">${heat}</div><small>${__("Likelihood ↑ · Impact → · click the title to switch")}</small>`)}
		${card(__("Control tests vs exceptions, last 12 weeks"), `<div class="nc-bars">${bars}</div>`)}</div>
		<div class="nc-row">${card(__("Top residual risks"), table(data.risks.slice(0, 6).map((r) => `<tr><td>${link("GRC Risk", r.name, r.risk_title)}</td><td>${r.inherent_score} → ${r.residual_score}</td><td>${r.residual_band}</td></tr>`)))}
		${card(__("Framework readiness"), data.readiness.map(([f, p]) => `<div>${esc(f)} · ${p}%<div style="height:7px;background:#0b1b2c"><div style="height:7px;width:${p}%;background:#7fe0c0"></div></div></div>`).join(""))}</div>
		${card(__("Open incidents and notification clocks"), table(data.incidents.map((x) => `<tr><td>${link("GRC Incident", x.name, x.summary)}</td><td>${x.severity}</td><td>${x.notified_on ? __("Notified") : x.notification_due ? __("Notify by {0}", [frappe.datetime.str_to_user(x.notification_due)]) : "-"}</td></tr>`)))}`);
	};
	const refresh = () => frappe.call("neotec_grc.api.cockpit").then((r) => { data = r.message; draw(); });
	$b.on("click", "[data-dt]", function () { frappe.set_route("List", $(this).data("dt")); });
	$b.on("click", "[data-page]", function () { frappe.set_route($(this).data("page")); });
	$b.on("click", ".nc-mode", () => { mode = mode === "residual" ? "inherent" : "residual"; draw(); });
	$b.on("click", "[data-l]", function () {
		frappe.set_route("List", "GRC Risk", { [mode + "_likelihood"]: String($(this).data("l")), [mode + "_impact"]: String($(this).data("i")), status: ["!=", "Closed"] });
	});
	page.set_primary_action(__("New Risk"), () => frappe.new_doc("GRC Risk"));
	page.add_inner_button(__("Refresh"), () => refresh());
	if (frappe.user.has_role("System Manager")) {
		page.add_menu_item(__("Apply security baseline"), () => frappe.confirm(__("Change password, session and signup settings for this site?"), () =>
			frappe.call({ method: "neotec_grc.client.baseline" }).then((r) => frappe.msgprint(r.message))));
		for (const [label, method] of [["Load demo data", "load"], ["Remove demo data", "remove"]]) {
			page.add_menu_item(__(label), () => frappe.confirm(__(label) + "?", () =>
				frappe.call({ method: "neotec_grc.demo." + method, freeze: true }).then((r) => { frappe.msgprint(r.message); refresh(); })));
		}
	}
	wrapper.refresh = refresh;
};
frappe.pages["grc-cockpit"].on_page_show = (wrapper) => wrapper.refresh();
