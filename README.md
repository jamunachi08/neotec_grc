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
