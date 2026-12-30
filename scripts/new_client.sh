#!/usr/bin/env bash
# Run from the bench folder: bash apps/neotec_grc/scripts/new_client.sh SITE "Client Name" "#RRGGBB"
set -euo pipefail
[ $# -eq 3 ] || { echo 'Usage: new_client.sh SITE "Client Name" "#RRGGBB"'; exit 1; }
SITE="$1"; NAME="$2"; COLOUR="$3"
[[ "$COLOUR" =~ ^#[0-9a-fA-F]{6}$ ]] || { echo "Colour must look like #0b2e55"; exit 1; }
[ ! -e "sites/$SITE" ] || { echo "Site $SITE already exists. Nothing changed."; exit 1; }
read -r -p "Type the client name again to confirm: " AGAIN
[ "$AGAIN" = "$NAME" ] || { echo "Names do not match. Nothing changed."; exit 1; }
bench new-site "$SITE"    # asks for passwords; never put them on the command line
bench --site "$SITE" install-app neotec_grc
bench --site "$SITE" set-config grc_client_name "$NAME"
bench --site "$SITE" set-config grc_client_colour "$COLOUR"
bench --site "$SITE" execute neotec_grc.client.baseline
bench --site "$SITE" enable-scheduler
bench --site "$SITE" backup --with-files
echo "Done. Next: outgoing email, two-factor login, named users with a Role Profile, off-site backups."
