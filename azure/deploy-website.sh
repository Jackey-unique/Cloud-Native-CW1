#!/usr/bin/env bash
set -euo pipefail

sub=92e8ab69-fdd9-446a-9dbc-0841cccc5f17
group=rg-travel-journal-cw1
app=traveljournal-translate-func
storage=traveljournal
origin=https://traveljournal.z1.web.core.windows.net
host=traveljournal-translate-func-h6c6ejg3awb8eqe3.swedencentral-01.azurewebsites.net
root="/subscriptions/$sub/resourceGroups/$group/providers"
cd "$(dirname "$0")"

deploy_function() {
settings="$(mktemp)"
trap 'rm -f -- "$settings"' EXIT

python3 - "$root" "$settings" <<'PY'
import json
import subprocess
import sys

root, target = sys.argv[1:]
workflows = {
    "JOURNAL_CREATE_URL": ("traveljournal-iups", False),
    "JOURNAL_LIST_URL": ("travel-journal", False),
    "JOURNAL_GET_URL": ("traveljournal-rips", True),
    "JOURNAL_UPDATE_URL": ("traveljournal-uips", True),
    "JOURNAL_DELETE_URL": ("traveljournal-dips", True),
}
settings = {"JOURNAL_BLOB_ENDPOINT": "https://traveljournal.blob.core.windows.net"}
for key, (name, relative) in workflows.items():
    resource = (
        f"{root}/Microsoft.Logic/workflows/{name}/triggers/"
        "When_an_HTTP_request_is_received/listCallbackUrl?api-version=2016-06-01"
    )
    url = subprocess.check_output([
        "az", "rest", "--method", "post", "--uri", resource,
        "--query", "value", "--output", "tsv", "--only-show-errors"
    ], text=True).strip()
    head, _, query = url.partition("?")
    if not head.startswith("https://") or "sig=" not in query:
        raise SystemExit(f"Could not retrieve a signed callback for {name}.")
    if relative and head.endswith("/paths/invoke"):
        head += "/%7Bid%7D"
    if relative and not head.lower().endswith(("/{id}", "/%7bid%7d")):
        raise SystemExit(f"Unexpected relative path for {name}.")
    settings[key] = f"{head}?{query}"

with open(target, "w", encoding="utf-8") as output:
    json.dump([{"name": key, "value": value, "slotSetting": False}
               for key, value in settings.items()], output)
PY

principal="$(az functionapp identity assign --subscription "$sub" \
    --resource-group "$group" --name "$app" --query principalId --output tsv)"
scope="$root/Microsoft.Storage/storageAccounts/$storage/blobServices/default/containers/assets"
assigned="$(az role assignment list --subscription "$sub" --scope "$scope" \
    --query "[?principalId=='$principal' && roleDefinitionName=='Storage Blob Data Reader'].id | [0]" \
    --output tsv)"
if [[ -z "$assigned" ]]; then
    az role assignment create --subscription "$sub" --scope "$scope" \
        --assignee-object-id "$principal" --assignee-principal-type ServicePrincipal \
        --role 'Storage Blob Data Reader' --output none
fi

az functionapp config appsettings set --subscription "$sub" \
    --resource-group "$group" --name "$app" --settings "@$settings" --output none
az functionapp cors add --subscription "$sub" --resource-group "$group" \
    --name "$app" --allowed-origins "$origin" --output none
az functionapp deployment source config-zip --subscription "$sub" \
    --resource-group "$group" --name "$app" --build-remote true \
    --src function.zip --output none
}

case "$#:${1:-}" in
    0:) deploy_function ;;
    1:--publish-only) ;;
    *) echo "Usage: bash deploy-website.sh [--publish-only]" >&2; exit 2 ;;
esac

curl --fail --silent --show-error --retry 6 --retry-all-errors --retry-delay 5 \
    -H "Origin: $origin" "https://$host/api/journal/assets" -o /dev/null

for path in style.css app.js index.html; do
    case "$path" in
        style.css) mime='text/css' ;;
        app.js) mime='application/javascript' ;;
        index.html) mime='text/html' ;;
    esac
    az storage blob upload --subscription "$sub" --account-name "$storage" \
        --auth-mode key --container-name '$web' --overwrite true --name "$path" \
        --file "site/$path" --content-type "$mime" --content-cache-control no-cache \
        --only-show-errors --output none
done

echo "Published $origin"
