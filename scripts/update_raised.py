"""Reads the GoFundMe page and saves the amount raised to raised.json.
Run by .github/workflows/update-raised.yml every few hours."""
import json, re, sys, datetime, urllib.request

URL = "https://www.gofundme.com/f/rideforstudents"
OUT = "raised.json"

req = urllib.request.Request(URL, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
})
html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")

def first(patterns):
    for p in patterns:
        m = re.search(p, html)
        if m:
            return float(m.group(1).replace(",", ""))
    return None

raised = first([
    r'"currentAmount"\s*:\s*\{\s*"amount"\s*:\s*([\d.]+)',
    r'"current_amount"\s*:\s*([\d.]+)',
    r'"currentAmount"\s*:\s*([\d.]+)',
    r'"amountRaised"\s*:\s*([\d.]+)',
    r'\$([\d,]+(?:\.\d+)?)\s*(?:USD\s*)?raised',
])
count = first([
    r'"donationCount"\s*:\s*(\d+)',
    r'"donation_count"\s*:\s*(\d+)',
    r'"donationsCount"\s*:\s*(\d+)',
    r'([\d,]+)\s+donations',
])

if raised is None:
    sys.exit("Could not find the amount raised on the GoFundMe page. "
             "GoFundMe may have changed its page or blocked the request.")

data = {
    "raised": round(raised, 2),
    "donations": int(count or 0),
    "updated": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
}
try:
    old = json.load(open(OUT))
except Exception:
    old = {}
if old.get("raised") == data["raised"] and old.get("donations") == data["donations"]:
    print("No change:", data)
    sys.exit(0)
json.dump(data, open(OUT, "w"))
print("Updated:", data)
