import re
import sys
from urllib.parse import urlparse

TLDS = (
    "com|in|net|org|co|xyz|top|online|click|live|site|icu|tk|buzz|work|info|biz|me|"
    "link|app|ly|gov|io|shop|vip|club|cc|ml|ga|cf|gq|support|help|cyou|sbs|store|"
    "fun|today|website|cam|rest"
)
URL_RE = re.compile(
    r"((?:https?://|www\.)[^\s<>\"')]+|\b(?:[a-z0-9-]+\.)+(?:" + TLDS + r")\b(?:/[^\s<>\"')]*)?)",
    re.IGNORECASE,
)

SUSPICIOUS_TLDS = {
    "xyz", "top", "online", "click", "live", "site", "icu", "tk", "buzz", "work",
    "ml", "ga", "cf", "gq", "cyou", "sbs", "cam", "rest", "vip", "link", "fun",
}
SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "cutt.ly", "goo.gl", "rb.gy", "is.gd",
    "shorturl.at", "ow.ly", "tiny.cc", "t.ly", "rebrand.ly",
}
# brand keyword -> its real domains (add more any time)
BRANDS = {
    "sbi": ["sbi.co.in", "onlinesbi.sbi", "onlinesbi.com"],
    "hdfc": ["hdfcbank.com"],
    "icici": ["icicibank.com"],
    "axis": ["axisbank.com"],
    "paytm": ["paytm.com"],
    "phonepe": ["phonepe.com"],
    "npci": ["npci.org.in"],
    "indiapost": ["indiapost.gov.in"],
    "fedex": ["fedex.com"],
    "amazon": ["amazon.in", "amazon.com"],
    "flipkart": ["flipkart.com"],
    "irctc": ["irctc.co.in"],
    "uidai": ["uidai.gov.in"],
    "aadhaar": ["uidai.gov.in"],
    "tneb": ["tangedco.gov.in", "tnebltd.gov.in"],
}

VERDICT_TA = {
    "Dangerous": "ஆபத்தானது",
    "Suspicious": "சந்தேகத்திற்குரியது",
    "Official site": "அதிகாரப்பூர்வ தளம்",
    "No red flags": "சந்தேகம் இல்லை",
}


def _is_domain(host, domains):
    return any(host == d or host.endswith("." + d) for d in domains)


def _analyze_one(raw):
    url = raw.rstrip(".,;:!?)")
    explicit_http = url.lower().startswith("http://")
    full = url if re.match(r"^https?://", url, re.I) else "http://" + url
    parsed = urlparse(full)
    host = (parsed.hostname or "").lower()
    if not host:
        return None

    tld = host.rsplit(".", 1)[-1]
    tokens = re.split(r"[.-]", host)
    points, flags = 0, []  # each flag is (english, tamil)

    trusted = host.endswith(".gov.in") or host.endswith(".nic.in")
    official_brand = False

    for kw, domains in BRANDS.items():
        if any(t.startswith(kw) for t in tokens):
            if _is_domain(host, domains):
                official_brand = True
            else:
                points += 40
                flags.append((
                    f"Pretends to be {kw.upper()} but is not its official website",
                    f"{kw.upper()} போல நடிக்கிறது, ஆனால் அதன் அதிகாரப்பூர்வ இணையதளம் அல்ல",
                ))
                break

    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
        points += 35
        flags.append((
            "Uses a raw IP address instead of a website name",
            "இணையதளப் பெயருக்குப் பதிலாக IP முகவரியைப் பயன்படுத்துகிறது",
        ))
    if tld in SUSPICIOUS_TLDS:
        points += 25
        flags.append((
            f"Unusual ending .{tld} (often used in scams)",
            f"அசாதாரண முடிவு .{tld} (மோசடிகளில் அடிக்கடி பயன்படுத்தப்படுவது)",
        ))
    if any(host == s or host.endswith("." + s) for s in SHORTENERS):
        points += 20
        flags.append((
            "Shortened link hides the real destination",
            "சுருக்கப்பட்ட இணைப்பு உண்மையான முகவரியை மறைக்கிறது",
        ))
    if "@" in parsed.netloc:
        points += 25
        flags.append((
            "Contains @ which can hide the real address",
            "@ குறியீடு உண்மையான முகவரியை மறைக்கலாம்",
        ))
    if "xn--" in host:
        points += 30
        flags.append((
            "Look-alike (punycode) characters in the domain",
            "டொமைனில் போலி (ஒத்த தோற்றமுள்ள) எழுத்துகள் உள்ளன",
        ))
    if explicit_http:
        points += 10
        flags.append((
            "Not secure (http, not https)",
            "பாதுகாப்பற்றது (https அல்ல, http)",
        ))
    if host.count("-") >= 2:
        points += 10
        flags.append((
            "Many hyphens in the domain name",
            "டொமைன் பெயரில் பல ஹைபன்கள் உள்ளன",
        ))
    if len(host.split(".")) >= 5:
        points += 10
        flags.append((
            "Too many sub-domains",
            "அதிகப்படியான துணை டொமைன்கள்",
        ))

    if trusted or (official_brand and points == 0):
        level, verdict = "ok", "Official site"
    elif points >= 40:
        level, verdict = "danger", "Dangerous"
    elif points >= 20:
        level, verdict = "warn", "Suspicious"
    else:
        level, verdict = "ok", "No red flags"

    return {
        "url": url,
        "host": host,
        "points": points,
        "level": level,
        "verdict": verdict,
        "verdict_ta": VERDICT_TA[verdict],
        "flags": [f[0] for f in flags],
        "flags_ta": [f[1] for f in flags],
    }


def analyze_urls(text, limit=5):
    seen, results = set(), []
    for m in URL_RE.finditer(text or ""):
        item = _analyze_one(m.group(0))
        if item and item["url"].lower() not in seen:
            seen.add(item["url"].lower())
            results.append(item)
        if len(results) >= limit:
            break
    return results


def url_bonus(links):
    if any(l["level"] == "danger" for l in links):
        return 30
    if any(l["level"] == "warn" for l in links):
        return 15
    return 0


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) or "Update KYC at http://sbi-kyc-update.xyz or https://bit.ly/3abc"
    for l in analyze_urls(text):
        print(l["verdict"], "|", l["url"])
        for f in l["flags"]:
            print("   -", f)