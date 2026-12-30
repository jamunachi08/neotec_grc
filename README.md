# Neotec GRC
Support: info@neotec.ai. Built for Frappe / ERPNext v15 and v16 (not yet tested on a live site).
Frappe Cloud: push the contents of this folder to the root of a GitHub repo, then add that repo to your bench.

## Install
    cd ~/frappe-bench
    unzip neotec_grc.zip -d apps/
    cd apps/neotec_grc && git init && git add . && git commit -m "Initial" && cd ../..
    ./env/bin/pip install -e apps/neotec_grc
    printf "\nneotec_grc\n" >> sites/apps.txt
    bench --site YOURSITE install-app neotec_grc
    bench build --app neotec_grc && bench --site YOURSITE migrate && bench restart

Then assign GRC Manager, GRC Officer or GRC Auditor roles. Turn on reminder emails in GRC Settings.
Test on a staging site first. Review legal deadlines and thresholds with your advisers.

## Demo data
Only works when the site config has `grc_test_site` set to 1. Never set it on a client site.
GRC Cockpit menu > Load demo data (System Manager), or `bench --site YOURSITE execute neotec_grc.demo.load`. Use a test site.

## Tests (on a throwaway site)
    bench --site TESTSITE set-config allow_tests true
    bench --site TESTSITE run-tests --app neotec_grc

## New client
Self-hosted: run `scripts/new_client.sh` (usage is at the top of the file).
Frappe Cloud: create a new site, install the app, add `grc_client_name` and `grc_client_colour` in Site Config,
then choose GRC Cockpit menu > Apply security baseline.
Then, on both: set up outgoing email, turn on two-factor login in System Settings (test with a second user
before logging out), give each named user one GRC Role Profile, and schedule off-site backups.
