$(document).on("app_ready", () => {
	const boot = frappe.boot;
	const bar = document.createElement("div");
	bar.textContent = (boot.grc_test ? "TEST SITE · " : "") + "CLIENT: " + (boot.grc_client || "NOT SET - do not enter data");
	bar.style.cssText = "position:fixed;bottom:0;left:0;right:0;z-index:2000;pointer-events:none;text-align:center;font-weight:700;color:#fff;padding:3px";
	bar.style.background = boot.grc_client ? boot.grc_colour : "#c0392b";
	document.body.appendChild(bar);
	document.body.style.paddingBottom = "28px";
});
