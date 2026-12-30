frappe.pages["grc-process-map"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("GRC Process Map"), single_column: true });
	const esc = (v) => frappe.utils.escape_html(String(v ?? ""));
	// step: [lane, row, title, doctype, rule]; a title ending "?" is a decision. edge: [from, to, label]
	const MAPS = {
		"Risk and Control": { lanes: ["Management", "GRC Team", "Risk and Control Owners"], steps: [
			[1, 1, "Load obligations", "GRC Obligation"], [2, 2, "Identify and score risks", "GRC Risk", "Scores and band are calculated by the system."],
			[1, 3, "High or critical?", null], [0, 3, "Accept or escalate", "GRC Decision", "Only a GRC Manager can accept a High or Critical risk."],
			[2, 4, "Design controls", "GRC Control"], [1, 5, "Test controls", "GRC Control Test", "The reviewer signs personally and cannot be the tester."],
			[1, 6, "Effective?", null], [2, 6, "Act on weaknesses", "GRC Action"], [0, 7, "Approve policies", "GRC Policy", "The named approver with GRC Manager role approves."]],
			edges: [[0, 1], [1, 2], [2, 3, "Yes"], [2, 4, "No"], [3, 4], [4, 5], [5, 6], [6, 7, "No"], [6, 8, "Yes"], [7, 5]] },
		"Audit and CAPA": { lanes: ["Committee", "Internal Audit", "Management"], steps: [
			[1, 1, "Plan the audit", "GRC Audit"], [2, 2, "Provide evidence", "GRC Evidence"], [1, 3, "Raise findings", "GRC Finding"],
			[2, 4, "Agree actions", "GRC Action"], [2, 5, "Implement and attach evidence", "GRC Evidence"],
			[1, 6, "Verified?", "GRC Action", "Completion needs evidence and a verifier other than the owner."],
			[1, 7, "Close finding", "GRC Finding", "Closure evidence is required."], [0, 8, "Record decisions", "GRC Decision"]],
			edges: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 4, "No"], [5, 6, "Yes"], [6, 7]] },
		"Incident and Privacy": { lanes: ["Management", "GRC and DPO", "Response Team"], steps: [
			[2, 1, "Report incident", "GRC Incident"], [1, 2, "Personal data breach?", "GRC Incident", "A privacy breach gets a 72-hour notification deadline."],
			[0, 3, "Notify regulator", "GRC Incident"], [2, 4, "Contain and resolve", "GRC Incident"], [2, 5, "Corrective actions", "GRC Action"],
			[1, 6, "Update risk register", "GRC Risk"], [1, 7, "Handle data requests", "GRC Data Request", "Due one month after receipt."]],
			edges: [[0, 1], [1, 2, "Yes"], [1, 3, "No"], [2, 3], [3, 4], [4, 5], [5, 6]] },
	};
	const $b = $('<div class="pm"></div>').appendTo(page.main);
	$("<style>").text(`.pm-wrap{overflow-x:auto}.pm-grid{position:relative;display:grid;grid-template-columns:repeat(3,minmax(200px,1fr));grid-auto-rows:110px;min-width:640px}
.pm-head{padding:8px;text-align:center;font-weight:600;background:#0b2e55;color:#fff}.pm-lane{grid-row:2/-1;background:var(--subtle-fg)}.pm-lane.alt{background:var(--control-bg)}
.pm-n{z-index:2;align-self:center;justify-self:center;width:75%;padding:8px;text-align:center;background:var(--card-bg);border:2px solid #1f8a70;border-radius:8px}
.pm-n.q{border-color:#b8620e;border-radius:30px}.pm-grid svg{position:absolute;inset:0;width:100%;height:100%;z-index:1;pointer-events:none;color:var(--text-color)}
.pm-bad{color:#d64527}`).appendTo(page.main);
	let current = Object.keys(MAPS)[0];
	const edges = () => {
		const map = MAPS[current], at = (i) => $b.find(`[data-n="${i}"]`)[0];
		let out = '<defs><marker id="pm-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>';
		for (const [f, t, label] of map.edges) {
			const a = at(f), b = at(t);
			if (!a || !b) return;
			const ax = a.offsetLeft + a.offsetWidth / 2, ay = a.offsetTop + a.offsetHeight / 2;
			const bx = b.offsetLeft + b.offsetWidth / 2, by = b.offsetTop + b.offsetHeight / 2;
			let d;
			if (Math.abs(ay - by) < 20) d = `M${ax + Math.sign(bx - ax) * a.offsetWidth / 2} ${ay}H${bx - Math.sign(bx - ax) * b.offsetWidth / 2}`;
			else if (by < ay) { const x = Math.max(a.offsetLeft + a.offsetWidth, b.offsetLeft + b.offsetWidth) + 12; d = `M${a.offsetLeft + a.offsetWidth} ${ay}H${x}V${by}H${b.offsetLeft + b.offsetWidth}`; }
			else if (ax === bx) d = `M${ax} ${a.offsetTop + a.offsetHeight}V${b.offsetTop}`;
			else d = `M${ax + Math.sign(bx - ax) * a.offsetWidth / 2} ${ay}H${bx}V${b.offsetTop}`;
			out += `<path d="${d}" fill="none" stroke="currentColor" stroke-width="1.5" marker-end="url(#pm-a)"/>`;
			if (label) out += `<text x="${ax + (bx > ax ? a.offsetWidth / 2 + 4 : bx < ax ? -a.offsetWidth / 2 - 22 : 6)}" y="${ax === bx ? a.offsetTop + a.offsetHeight + 14 : ay - 5}" fill="currentColor">${label}</text>`;
		}
		$b.find("svg").html(out);
	};
	const render = (counts) => {
		const map = MAPS[current];
		const tabs = Object.keys(MAPS).map((k) => `<button class="btn btn-sm ${k === current ? "btn-primary" : "btn-default"}" data-map="${k}">${__(k)}</button>`).join(" ");
		const steps = map.steps.map(([lane, row, title, dt, rule], i) => {
			const c = counts[dt];
			return `<div class="pm-n ${title.endsWith("?") ? "q" : ""}" data-n="${i}" style="grid-column:${lane + 1};grid-row:${row + 1}" title="${esc(rule || "")}">
			<b>${__(title)}</b>${rule ? " ⓘ" : ""}${c ? `<div><a data-list="${dt}">${c.open} ${__("open")}</a>${c.overdue ? ` · <span class="pm-bad">${c.overdue} ${__("overdue")}</span>` : ""} · <a data-new="${dt}">＋</a></div>` : ""}</div>`;
		}).join("");
		$b.html(`<p>${tabs}</p><p class="text-muted">${__("Hover ⓘ to see the rule the system enforces.")}</p><div class="pm-wrap"><div class="pm-grid">
		${map.lanes.map((l, i) => `<div class="pm-head" style="grid-column:${i + 1};grid-row:1;align-self:end">${__(l)}</div><div class="pm-lane ${i % 2 ? "alt" : ""}" style="grid-column:${i + 1};grid-row:2/span ${Math.max(...map.steps.map((s) => s[1]))}"></div>`).join("")}
		${steps}<svg></svg></div></div>`);
		setTimeout(edges, 50);
	};
	const refresh = () => {
		const types = [...new Set(MAPS[current].steps.map((s) => s[3]).filter(Boolean))];
		return frappe.call("neotec_grc.api.counts", { doctypes: types }).then((r) => render(r.message || {}));
	};
	$b.on("click", "[data-map]", function () { current = $(this).data("map"); refresh(); });
	$b.on("click", "[data-list]", function () { frappe.set_route("List", $(this).data("list")); });
	$b.on("click", "[data-new]", function () { frappe.new_doc($(this).data("new")); });
	$(window).on("resize", frappe.utils.debounce(edges, 150));
	page.add_inner_button(__("Open Cockpit"), () => frappe.set_route("grc-cockpit"));
	page.add_inner_button(__("Refresh"), () => refresh());
	wrapper.refresh = refresh;
};
frappe.pages["grc-process-map"].on_page_show = (wrapper) => wrapper.refresh();
