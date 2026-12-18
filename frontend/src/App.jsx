import { useState, useRef } from "react";
import Admin from "./Admin";
import Dashboard from "./Dashboard";

const MAX_MB = 5;

const T = {
  en: {
    tagline: "Paste a suspicious message or upload a screenshot. Get an instant verdict with sources.",
    placeholder: "Paste the message here...",
    sample: "Try a sample:",
    check: "Check message",
    checking: "Checking...",
    upload: "📷 Upload screenshot",
    clear: "Clear",
    chars: "characters",
    hint: "Screenshot: PNG, JPG or WEBP, max 5 MB. The text is read automatically and filled into the box. Please don't upload OTPs or account numbers.",
    reading: "Reading text from your screenshot...",
    done: "✅ Text extracted and checked",
    failed: "❌ Could not read this image",
    safeTitle: "This looks safe",
    likelihood: "Scam likelihood",
    whyRisky: "Why it's risky",
    whySafe: "Why it looks fine",
    links: "🔗 Links found in this message",
    todo: "What to do now",
    sources: "Sources",
    report: "Report at cybercrime.gov.in (or call 1930)",
    reportBtn: "🚩 Report this scam",
    reportNote: "Sends this message for review so it can be added to the scam database. Don't include OTPs or account numbers.",
    reported: "✅ Thanks! Your report was sent for review.",
    reportFailed: "Could not send the report.",
    footer: "ScamShield uses AI and a scam knowledge base. It can make mistakes, so verify with your bank before acting.",
    levels: { High: "High risk", Medium: "Medium risk", Low: "Low risk" },
    errBackend: "Could not check the message. Is the backend running?",
    errImage: "Could not read the screenshot.",
    errType: "Please choose an image file (PNG, JPG or WEBP).",
    errSize: (size) => "This image is " + size + ". The maximum allowed size is " + MAX_MB + " MB.",
    samples: [
      { label: "Bank KYC", text: "Dear customer, your SBI account will be blocked today. Update KYC: http://sbi-kyc-update.xyz" },
      { label: "UPI refund", text: "Sir, I sent Rs 5000 by mistake. Please approve the collect request to return it." },
      { label: "Job offer", text: "Work from home job, earn Rs 3000 daily. Pay Rs 999 registration fee to confirm." },
      { label: "Safe message", text: "Hi, your Swiggy order will arrive in 10 minutes." },
    ],
  },
  ta: {
    tagline: "சந்தேகத்திற்குரிய செய்தியை ஒட்டவும் அல்லது ஸ்கிரீன்ஷாட்டைப் பதிவேற்றவும். ஆதாரங்களுடன் உடனடி முடிவைப் பெறுங்கள்.",
    placeholder: "செய்தியை இங்கே ஒட்டவும்...",
    sample: "மாதிரியை முயற்சிக்கவும்:",
    check: "செய்தியைச் சரிபார்க்கவும்",
    checking: "சரிபார்க்கிறது...",
    upload: "📷 ஸ்கிரீன்ஷாட் பதிவேற்றவும்",
    clear: "அழி",
    chars: "எழுத்துகள்",
    hint: "ஸ்கிரீன்ஷாட்: PNG, JPG அல்லது WEBP, அதிகபட்சம் 5 MB. எழுத்துகள் தானாகப் படிக்கப்பட்டு பெட்டியில் நிரப்பப்படும். OTP அல்லது கணக்கு எண்களைப் பதிவேற்ற வேண்டாம்.",
    reading: "ஸ்கிரீன்ஷாட்டிலிருந்து எழுத்துகளைப் படிக்கிறது...",
    done: "✅ எழுத்துகள் எடுக்கப்பட்டு சரிபார்க்கப்பட்டன",
    failed: "❌ இந்த படத்தைப் படிக்க முடியவில்லை",
    safeTitle: "இது பாதுகாப்பானதாகத் தெரிகிறது",
    likelihood: "மோசடி வாய்ப்பு",
    whyRisky: "ஏன் ஆபத்து?",
    whySafe: "ஏன் பாதுகாப்பாகத் தெரிகிறது?",
    links: "🔗 இந்த செய்தியில் உள்ள இணைப்புகள்",
    todo: "இப்போது என்ன செய்ய வேண்டும்?",
    sources: "ஆதாரங்கள்",
    report: "cybercrime.gov.in-இல் புகாரளிக்கவும் (அல்லது 1930 அழைக்கவும்)",
    reportBtn: "🚩 இந்த மோசடியைப் புகாரளிக்கவும்",
    reportNote: "இந்த செய்தி மதிப்பாய்வுக்கு அனுப்பப்பட்டு மோசடி தரவுத்தளத்தில் சேர்க்கப்படும். OTP அல்லது கணக்கு எண்களைச் சேர்க்க வேண்டாம்.",
    reported: "✅ நன்றி! உங்கள் புகார் மதிப்பாய்வுக்கு அனுப்பப்பட்டது.",
    reportFailed: "புகாரை அனுப்ப முடியவில்லை.",
    footer: "ScamShield AI மற்றும் மோசடி தரவுத்தளத்தைப் பயன்படுத்துகிறது. தவறுகள் நேரலாம், எனவே செயல்படும் முன் உங்கள் வங்கியிடம் உறுதிசெய்யவும்.",
    levels: { High: "அதிக ஆபத்து", Medium: "நடுத்தர ஆபத்து", Low: "குறைந்த ஆபத்து" },
    errBackend: "செய்தியைச் சரிபார்க்க முடியவில்லை. பேக்எண்ட் இயங்குகிறதா?",
    errImage: "ஸ்கிரீன்ஷாட்டைப் படிக்க முடியவில்லை.",
    errType: "படக் கோப்பைத் தேர்ந்தெடுக்கவும் (PNG, JPG அல்லது WEBP).",
    errSize: (size) => "இந்த படம் " + size + ". அனுமதிக்கப்படும் அதிகபட்ச அளவு " + MAX_MB + " MB.",
    samples: [
      { label: "வங்கி KYC", text: "Dear customer, your SBI account will be blocked today. Update KYC: http://sbi-kyc-update.xyz" },
      { label: "UPI திருப்பிக் கொடுத்தல்", text: "Sir, I sent Rs 5000 by mistake. Please approve the collect request to return it." },
      { label: "வேலை வாய்ப்பு", text: "Work from home job, earn Rs 3000 daily. Pay Rs 999 registration fee to confirm." },
      { label: "பாதுகாப்பான செய்தி", text: "Hi, your Swiggy order will arrive in 10 minutes." },
    ],
  },
};

const TYPE_TA = {
  "Fake KYC / Bank": "போலி KYC / வங்கி மோசடி",
  "UPI Refund": "UPI பணத் திருப்பி மோசடி",
  "Fake Job Offer": "போலி வேலை வாய்ப்பு",
  "Fake Parcel / Courier": "போலி பார்சல் / கூரியர்",
  "Lottery / Prize": "லாட்டரி / பரிசு மோசடி",
  "Electricity Bill": "மின் கட்டண மோசடி",
  "Loan App Harassment": "கடன் செயலி மிரட்டல்",
  "Investment / Crypto": "முதலீடு / கிரிப்டோ மோசடி",
  "Suspicious link": "சந்தேகத்திற்குரிய இணைப்பு",
};

const LEVEL_CLS = {
  High: { cls: "high", icon: "🚨" },
  Medium: { cls: "medium", icon: "⚠️" },
  Low: { cls: "low", icon: "✅" },
};

function formatSize(bytes) {
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(0) + " KB";
  return (bytes / 1024 / 1024).toFixed(1) + " MB";
}

function Home({ onAdmin }) {
  const [lang, setLang] = useState("en");
  const [message, setMessage] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [refresh, setRefresh] = useState(0);
  const [upload, setUpload] = useState(null);
  const fileRef = useRef(null);
  const [reportedMsg, setReportedMsg] = useState("");
  const [reporting, setReporting] = useState(false);

  const t = T[lang];

  function clearUpload() {
    if (upload && upload.url) URL.revokeObjectURL(upload.url);
    setUpload(null);
  }

  async function handleCheck(useLang = lang) {
    if (!message.trim() || loading) return;
    clearUpload();
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch("http://127.0.0.1:8000/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, lang: useLang }),
      });
      if (!res.ok) throw new Error("Server error " + res.status);
      setResult(await res.json());
      setRefresh((r) => r + 1);
    } catch (e) {
      setError(T[useLang].errBackend + " (" + e.message + ")");
    }
    setLoading(false);
  }

  async function handleImage(e) {
    const file = e.target.files[0];
    e.target.value = "";
    if (!file || loading) return;

    setError("");
    setResult(null);

    if (!file.type.startsWith("image/")) {
      setError(t.errType);
      return;
    }
    if (file.size > MAX_MB * 1024 * 1024) {
      setError(t.errSize(formatSize(file.size)));
      return;
    }

    clearUpload();
    setUpload({
      name: file.name,
      size: file.size,
      url: URL.createObjectURL(file),
      status: "reading",
    });
    setLoading(true);

    try {
      const form = new FormData();
      form.append("file", file);
      form.append("lang", lang);
      const res = await fetch("http://127.0.0.1:8000/check-image", {
        method: "POST",
        body: form,
      });
      if (!res.ok) {
        let detail = "Server error " + res.status;
        try {
          detail = (await res.json()).detail || detail;
        } catch {}
        throw new Error(detail);
      }
      const data = await res.json();
      setMessage(data.extracted_text || "");
      setResult(data);
      setRefresh((r) => r + 1);
      setUpload((u) => (u ? { ...u, status: "done" } : u));
    } catch (e) {
      setUpload((u) => (u ? { ...u, status: "error" } : u));
      setError(t.errImage + " (" + e.message + ")");
    }
    setLoading(false);
  }

  async function handleReport() {
    if (reporting || !message.trim()) return;
    setReporting(true);
    try {
      const res = await fetch("http://127.0.0.1:8000/report", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, scam_type: result ? result.scam_type : "" }),
      });
      if (!res.ok) throw new Error("Server error " + res.status);
      setReportedMsg(message);
    } catch (e) {
      setError(t.reportFailed + " (" + e.message + ")");
    }
    setReporting(false);
  }

  function handleClear() {
    setMessage("");
    setResult(null);
    setError("");
    clearUpload();
  }

  function switchLang(l) {
    if (l === lang) return;
    setLang(l);
    // If a result is on screen, re-run it so the AI text is in the new language
    if (result && message.trim() && !loading) handleCheck(l);
  }

  const lv = result ? LEVEL_CLS[result.risk] || LEVEL_CLS.Medium : null;
  const isSafe = result && result.risk === "Low";
  const typeName = result
    ? lang === "ta"
      ? TYPE_TA[result.scam_type] || result.scam_type
      : result.scam_type
    : "";

  return (
    <>
      <header className="hero">
        <div className="hero-inner">
          <h1>🛡️ ScamShield</h1>
          <p>{t.tagline}</p>
          <div className="lang-toggle">
            <button className={lang === "en" ? "active" : ""} onClick={() => switchLang("en")}>
              English
            </button>
            <button className={lang === "ta" ? "active" : ""} onClick={() => switchLang("ta")}>
              தமிழ்
            </button>
          </div>
          <button className="admin-btn" onClick={onAdmin}>🔐 Admin</button>
        </div>
      </header>

      <main className="container">
        <div className="card">
          <textarea
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => {
              if (e.ctrlKey && e.key === "Enter") handleCheck();
            }}
            placeholder={t.placeholder}
          />

          <div className="label">{t.sample}</div>
          <div className="chips">
            {t.samples.map((s) => (
              <button key={s.label} className="chip" onClick={() => setMessage(s.text)}>
                {s.label}
              </button>
            ))}
          </div>

          <div className="actions">
            <button className="btn" onClick={() => handleCheck()} disabled={loading || !message.trim()}>
              {loading && !upload && <span className="spinner" />}
              {loading && !upload ? t.checking : t.check}
            </button>

            <input
              ref={fileRef}
              type="file"
              accept="image/png,image/jpeg,image/webp"
              onChange={handleImage}
              style={{ display: "none" }}
            />
            <button
              className="btn btn-ghost"
              onClick={() => fileRef.current.click()}
              disabled={loading}
            >
              {t.upload}
            </button>

            <button className="btn btn-ghost" onClick={handleClear} disabled={loading}>
              {t.clear}
            </button>
            <span className="counter">
              {message.length} {t.chars}
            </span>
          </div>

          <div className="hint">{t.hint}</div>

          {upload && (
            <div className="upload-box">
              <img src={upload.url} alt="Selected screenshot" />
              <div>
                <div className="upload-name">{upload.name}</div>
                <div className="upload-meta">{formatSize(upload.size)}</div>
                {upload.status === "reading" && (
                  <div className="upload-status reading">
                    <span className="spinner-dark" /> {t.reading}
                  </div>
                )}
                {upload.status === "done" && <div className="upload-status done">{t.done}</div>}
                {upload.status === "error" && <div className="upload-status error">{t.failed}</div>}
              </div>
            </div>
          )}

          {error && <div className="error">{error}</div>}
        </div>

        {result && (
          <section className={"result " + lv.cls}>
            <span className="badge">
              {lv.icon} {t.levels[result.risk] || result.risk}
            </span>
            <h2 className="result-title">{isSafe ? t.safeTitle : typeName}</h2>

            <div className="score">
              <div className="score-top">
                <span>{t.likelihood}</span>
                <b>{result.risk_score}/100</b>
              </div>
              <div className="bar">
                <div className="bar-fill" style={{ width: result.risk_score + "%" }} />
              </div>
            </div>

            <h3 className="section-title">{isSafe ? t.whySafe : t.whyRisky}</h3>
            <ul className="items">
              {result.reasons.map((r, i) => (
                <li key={i}>
                  <span>{isSafe ? "👍" : "⚠️"}</span>
                  <span>{r}</span>
                </li>
              ))}
            </ul>

            {result.links && result.links.length > 0 && (
              <>
                <h3 className="section-title">{t.links}</h3>
                <ul className="items">
                  {result.links.map((l, i) => (
                    <li key={i} className="link-row">
                      <span className={"pill " + l.level}>
                        {lang === "ta" ? l.verdict_ta : l.verdict}
                      </span>
                      <span>
                        <span className="link-url">{l.url}</span>
                        {(lang === "ta" ? l.flags_ta : l.flags).map((f, j) => (
                          <span key={j} className="link-flags">• {f}</span>
                        ))}
                      </span>
                    </li>
                  ))}
                </ul>
              </>
            )}

            <h3 className="section-title">{t.todo}</h3>
            <ul className="items">
              {result.next_steps.map((r, i) => (
                <li key={i}>
                  <span>✅</span>
                  <span>{r}</span>
                </li>
              ))}
            </ul>

            <div className="report-box">
              {reportedMsg === message ? (
                <div className="reported">{t.reported}</div>
              ) : (
                <>
                  <button className="btn btn-ghost" onClick={handleReport} disabled={reporting}>
                    {t.reportBtn}
                  </button>
                  <span className="hint">{t.reportNote}</span>
                </>
              )}
            </div>

            <div className="sources">
              {t.sources}: {[...new Set(result.sources)].join(", ")}
            </div>

            {!isSafe && (
              <a className="report" href="https://cybercrime.gov.in" target="_blank" rel="noreferrer">
                {t.report}
              </a>
            )}
          </section>
        )}

        <Dashboard refresh={refresh} />

        <div className="footer">{t.footer}</div>
      </main>
    </>
  );
}

export default function App() {
  const [isAdmin, setIsAdmin] = useState(false);
  return isAdmin ? (
    <Admin onBack={() => setIsAdmin(false)} />
  ) : (
    <Home onAdmin={() => setIsAdmin(true)} />
  );
}