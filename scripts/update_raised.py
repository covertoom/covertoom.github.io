"""Reads the GoFundMe page and saves the amount raised to raised.json.
Run by .github/workflows/update-raised.yml every few hours."""
import json, re, sys, datetime, urllib.request, html as htmllib

URL = "https://www.gofundme.com/f/rideforstudents"
OUT = "raised.json"

req = urllib.request.Request(URL, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
})
resp = urllib.request.urlopen(req, timeout=30)
page = resp.read().decode("utf-8", "ignore")
text = htmllib.unescape(page)

def num(s):
    return float(s.replace(",", ""))

def first(patterns, src):
    for p in patterns:
        m = re.search(p, src, re.S)
        if m:
            return num(m.group(1))
    return None

AMT = r'"?([\d,]+(?:\.\d+)?)"?'
raised = first([
    r'"currentAmount"\s*:\s*\{[^{}]*?"amount"\s*:\s*' + AMT,
    r'"current_amount"\s*:\s*\{[^{}]*?"amount"\s*:\s*' + AMT,
    r'"amountRaised"\s*:\s*\{[^{}]*?"amount"\s*:\s*' + AMT,
    r'"currentAmount"\s*:\s*' + AMT,
    r'"current_amount"\s*:\s*' + AMT,
    r'"amountRaised"\s*:\s*' + AMT,
    r'"amount_raised"\s*:\s*' + AMT,
    r'\$\s*([\d,]+(?:\.\d+)?)\s*(?:USD\s*)?raised',
    r'([\d,]+(?:\.\d+)?)\s*(?:USD\s*)?raised of',
], text)
count = first([
    r'"donationCount"\s*:\s*"?(\d+)',
    r'"donation_count"\s*:\s*"?(\d+)',
    r'"donationsCount"\s*:\s*"?(\d+)',
    r'([\d,]+)\s+donations?\b',
], text)

if raised is None:
    # Print clues so the next fix is easy.
    title = re.search(r"<title[^>]*>(.*?)</title>", page, re.S)
    print("HTTP status:", resp.status, "| page length:", len(page))
    print("Page title:", title.group(1).strip() if title else "(none)")
    for word in ["raised", "currentAmount", "current_amount", "amount", "donation"]:
        i = text.find(word)
        print(f"--- first '{word}':", repr(text[max(0, i-150):i+150]) if i >= 0 else "not found")
    sys.exit("Could not find the amount raised on the GoFundMe page.")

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
