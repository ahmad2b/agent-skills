#!/usr/bin/env bash
# Print what Step 2 needs to judge a domain: MX, SPF, DMARC and the RDAP registrant.
# Usage: bash domain_health.sh <domain>
set -u
d="$1"
echo "== MX";    dig +short MX "$d"
echo "== SPF";   dig +short TXT "$d" | grep -i 'v=spf1' || echo "(none)"
echo "== DMARC"; dig +short TXT "_dmarc.$d" || true
case "$d" in
  *.fr) rdap="https://rdap.nic.fr/domain/$d" ;;
  *)    rdap="https://rdap.org/domain/$d" ;;
esac
echo "== RDAP ($rdap)"
if [[ "$d" == *.au ]]; then
  # .au has no public RDAP; use raw whois on port 43
  printf '%s\r\n' "$d" | nc -w 10 whois.auda.org.au 43 | grep -iE 'registrant|status|last modified|eligibility'
else
  curl -sL "$rdap" | python3 -I -c '
import json, sys
try:
    d = json.load(sys.stdin)
except ValueError:
    sys.exit("no RDAP answer")
for e in d.get("events", []):
    print(e.get("eventAction"), e.get("eventDate"))
ents = d.get("entities", [])
for ent in ents:
    card = ent.get("vcardArray", [None, []])[1]
    names = [v[3] for v in card if v[0] in ("fn", "org")]
    print(",".join(ent.get("roles", [])), "|", " / ".join(map(str, names)) or "(hidden)")
if not any("registrant" in e.get("roles", []) for e in ents):
    print("registrant | (hidden): judge the owner by the live site or the MX host name")
'
fi
