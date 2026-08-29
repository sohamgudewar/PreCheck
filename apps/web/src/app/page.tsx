"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? (process.env.NODE_ENV === "development" ? "http://localhost:8000" : "");
const SESSION_KEY = "precheck-demo-session";
const SCHOLARSHIP = "citizen-benefit-application";
const FARMER = "mahadbt-farm-mechanization";

type Locale = "en" | "mr";
type Screen = "landing" | "service" | "eligibility" | "documents" | "processing" | "report" | "ready" | "timeline";
type Session = { session_id: string; application_id: string; service_id: string; service_name: string; applicant: { name: string; date_of_birth: string; state: string }; current_step: string; submitted: boolean };
type DocumentItem = { document_key: string; status: string; expected_type: string; document_type?: string };
type Result = { rule_id: string; title: string; outcome: "PASS" | "WARNING" | "FAIL"; checked: string; evidence: string; why_it_matters: string; remediation: string; blocks_submission: boolean };
type Report = { results: Result[]; readiness: { score: number; status: string; blocking_count: number; warning_count: number; passed_count: number } };
type TimelineEvent = { status: string; message: string; occurred_at: string };
type ApiError = { detail?: { message?: string } };
type Copy = { en: string; mr: string };
type DocumentCopy = { name: Copy; why: Copy; validity: Copy };

const t = (locale: Locale, copy: Copy) => copy[locale];
const tx = (locale: Locale, en: string, mr: string) => locale === "mr" ? mr : en;

const serviceCopy = {
  [SCHOLARSHIP]: {
    person: "Rahul",
    initials: "RP",
    scenario: { en: "Rahul is preparing a MahaDBT Post-Matric Scholarship application.", mr: "राहुल महाडीबीटी मॅट्रिकोत्तर शिष्यवृत्ती अर्जाची तयारी करत आहे." },
    role: { en: "Maharashtra · Fictional demo student", mr: "महाराष्ट्र · काल्पनिक डेमो विद्यार्थी" },
    service: { en: "Government of India Post-Matric Scholarship", mr: "भारत सरकार मॅट्रिकोत्तर शिष्यवृत्ती" },
    review: { en: "Review Rahul’s scholarship application", mr: "राहुलचा शिष्यवृत्ती अर्ज तपासा" },
    eligibilityQuestions: [
      { en: "Is Rahul a resident of Maharashtra?", mr: "राहुल महाराष्ट्राचा रहिवासी आहे का?" },
      { en: "Is his parent or guardian’s annual income ₹2,50,000 or less?", mr: "त्याच्या पालकांचे वार्षिक उत्पन्न ₹2,50,000 किंवा कमी आहे का?" },
      { en: "Does the seeded applicant belong to the SC or Navbouddha category?", mr: "डेमो अर्जदार अनुसूचित जाती किंवा नवबौद्ध प्रवर्गातील आहे का?" },
    ],
    corrections: { identity: "identity_corrected", income_certificate: "income_current_corrected", bank_proof: "bank_corrected", supporting_proof: "supporting_document_valid" },
    missingFixture: "supporting_document_valid",
    documents: {
      identity: doc("Identity proof", "ओळखपत्र", "Confirms Rahul’s name and date of birth.", "राहुलचे नाव आणि जन्मतारीख निश्चित करते.", "Details should match the application.", "तपशील अर्जाशी जुळले पाहिजेत."),
      income_certificate: doc("Income certificate", "उत्पन्न प्रमाणपत्र", "Confirms income eligibility.", "उत्पन्न पात्रता निश्चित करते.", "Must be valid on the application date.", "अर्जाच्या दिवशी वैध असावे."),
      bank_proof: doc("Bank account proof", "बँक खात्याचा पुरावा", "Reviews where the benefit could be paid.", "लाभ कोणत्या खात्यात जमा होईल हे तपासते.", "Account-holder name should match.", "खातेदाराचे नाव जुळले पाहिजे."),
      supporting_proof: doc("Maharashtra caste certificate", "महाराष्ट्र जात प्रमाणपत्र", "Supports the seeded SC-category scenario.", "डेमोमधील अनुसूचित जातीचे उदाहरण समर्थित करते.", "Must be issued by a competent authority.", "सक्षम प्राधिकाऱ्याने जारी केलेले असावे."),
    } satisfies Record<string, DocumentCopy>,
  },
  [FARMER]: {
    person: "Sunita",
    initials: "SJ",
    scenario: { en: "Sunita is preparing a MahaDBT farm mechanization subsidy application.", mr: "सुनीता महाडीबीटी कृषी यांत्रिकीकरण अनुदान अर्जाची तयारी करत आहे." },
    role: { en: "Nashik · Fictional demo farmer", mr: "नाशिक · काल्पनिक डेमो शेतकरी" },
    service: { en: "MahaDBT Farm Mechanization Subsidy", mr: "महाडीबीटी कृषी यांत्रिकीकरण अनुदान" },
    review: { en: "Review Sunita’s subsidy application", mr: "सुनीताचा अनुदान अर्ज तपासा" },
    eligibilityQuestions: [
      { en: "Is Sunita a farmer resident in Maharashtra?", mr: "सुनीता महाराष्ट्रातील शेतकरी आहे का?" },
      { en: "Is her agricultural land linked to the application?", mr: "तिची शेतजमीन अर्जाशी जोडलेली आहे का?" },
      { en: "Does she have an AgriStack Farmer ID?", mr: "तिच्याकडे ॲग्रीस्टॅक शेतकरी ओळख क्रमांक आहे का?" },
    ],
    corrections: { land_record: "farmer_land_record_current", bank_proof: "farmer_bank_corrected", testing_certificate: "farmer_testing_certificate" },
    missingFixture: "farmer_testing_certificate",
    documents: {
      identity: doc("Aadhaar card", "आधार कार्ड", "Confirms Sunita’s identity.", "सुनीताची ओळख निश्चित करते.", "Name should match the land and bank records.", "नाव जमीन व बँक नोंदींशी जुळले पाहिजे."),
      farmer_id: doc("AgriStack Farmer ID", "ॲग्रीस्टॅक शेतकरी ओळख", "Connects the farmer profile to agricultural land.", "शेतकरी प्रोफाइल शेतजमिनीशी जोडते.", "Farmer ID and land linkage are mandatory for this demo.", "या डेमोसाठी शेतकरी ओळख व जमीन जोडणी अनिवार्य आहे."),
      land_record: doc("7/12 land extract", "७/१२ जमीन उतारा", "Confirms the applicant’s land record.", "अर्जदाराची जमीन नोंद निश्चित करते.", "Must be issued within the previous six months.", "मागील सहा महिन्यांत जारी केलेला असावा."),
      eight_a: doc("8-A extract", "८-अ उतारा", "Supports the landholding account details.", "जमीन खाते तपशील समर्थित करते.", "Use the latest available extract.", "नवीनतम उपलब्ध उतारा वापरा."),
      bank_proof: doc("Aadhaar-linked bank proof", "आधार-जोडलेला बँक पुरावा", "Reviews the account for subsidy payment.", "अनुदान जमा होणारे खाते तपासते.", "Account-holder name should match.", "खातेदाराचे नाव जुळले पाहिजे."),
      equipment_quote: doc("Equipment quotation", "उपकरणाचे कोटेशन", "Identifies the proposed power tiller and vendor.", "प्रस्तावित पॉवर टिलर आणि विक्रेता ओळखते.", "Use a quotation for the selected equipment.", "निवडलेल्या उपकरणाचे कोटेशन वापरा."),
      testing_certificate: doc("Equipment testing certificate", "उपकरण चाचणी प्रमाणपत्र", "Supports the equipment’s approved testing status.", "उपकरणाची मान्यताप्राप्त चाचणी स्थिती दर्शवते.", "Required for the seeded equipment scenario.", "डेमो उपकरणासाठी आवश्यक आहे."),
    } satisfies Record<string, DocumentCopy>,
  },
};

function doc(nameEn: string, nameMr: string, whyEn: string, whyMr: string, validityEn: string, validityMr: string): DocumentCopy {
  return { name: { en: nameEn, mr: nameMr }, why: { en: whyEn, mr: whyMr }, validity: { en: validityEn, mr: validityMr } };
}

const resultTitles: Record<string, Copy> = {
  NAME_MATCH: { en: "Your name does not match across documents", mr: "कागदपत्रांवरील नावे जुळत नाहीत" },
  CERTIFICATE_VALIDITY: { en: "Your income certificate is no longer valid", mr: "उत्पन्न प्रमाणपत्राची वैधता संपली आहे" },
  REQUIRED_DOCUMENT_PRESENT: { en: "A required document is missing", mr: "आवश्यक कागदपत्र उपलब्ध नाही" },
  BANK_ACCOUNT_NAME_MATCH: { en: "Your bank account name needs checking", mr: "बँक खात्यावरील नाव तपासणे आवश्यक आहे" },
  LAND_NAME_MATCH: { en: "The Aadhaar and 7/12 names do not match", mr: "आधार आणि ७/१२ वरील नावे जुळत नाहीत" },
  LAND_RECORD_FRESHNESS: { en: "The 7/12 extract is older than six months", mr: "७/१२ उतारा सहा महिन्यांपेक्षा जुना आहे" },
  FARMER_ID_PRESENT: { en: "Farmer ID and land linkage are present", mr: "शेतकरी ओळख आणि जमीन जोडणी उपलब्ध आहे" },
};

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  if (!API_BASE) throw new Error("The demo service is not connected. Please try again later.");
  const headers = { ...(init?.body ? { "Content-Type": "application/json" } : {}), ...init?.headers };
  const response = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (!response.ok) {
    const error = (await response.json().catch(() => ({}))) as ApiError;
    throw new Error(error.detail?.message ?? "We couldn’t complete this step. Try again or restart the demo.");
  }
  return response.json() as Promise<T>;
}

function Button({ children, onClick, secondary = false, disabled = false }: { children: React.ReactNode; onClick: () => void; secondary?: boolean; disabled?: boolean }) {
  return <button type="button" className={`button ${secondary ? "button-secondary" : ""}`} onClick={onClick} disabled={disabled}>{children}</button>;
}

function LanguageSwitch({ locale, onChange }: { locale: Locale; onChange: (locale: Locale) => void }) {
  return <div className="language-switch" role="group" aria-label="Language / भाषा"><button type="button" className={locale === "en" ? "active" : ""} aria-pressed={locale === "en"} onClick={() => onChange("en")}>English</button><button type="button" className={locale === "mr" ? "active" : ""} aria-pressed={locale === "mr"} onClick={() => onChange("mr")}>मराठी</button></div>;
}

function Progress({ screen, locale }: { screen: Screen; locale: Locale }) {
  const steps = locale === "mr" ? ["पात्रता", "कागदपत्रे", "प्रीचेक", "सबमिट"] : ["Eligibility", "Documents", "PreCheck", "Submit"];
  const index = screen === "eligibility" ? 0 : screen === "documents" || screen === "processing" ? 1 : screen === "report" ? 2 : 3;
  return <div className="progress" aria-label={`${tx(locale, "Step", "टप्पा")} ${index + 1} ${tx(locale, "of", "पैकी")} 4: ${steps[index]}`}><span>{tx(locale, "Step", "टप्पा")} {index + 1} {tx(locale, "of", "पैकी")} 4</span><strong>{steps[index]}</strong><div className="progress-track"><i style={{ width: `${(index + 1) * 25}%` }} /></div></div>;
}

export default function Home() {
  const [screen, setScreen] = useState<Screen>("landing");
  const [session, setSession] = useState<Session | null>(null);
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [report, setReport] = useState<Report | null>(null);
  const [timeline, setTimeline] = useState<TimelineEvent[]>([]);
  const [answers, setAnswers] = useState([true, true, true]);
  const [locale, setLocale] = useState<Locale>("en");
  const [blockingProof, setBlockingProof] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [retryAction, setRetryAction] = useState<(() => Promise<void>) | null>(null);

  useEffect(() => {
    const saved = window.localStorage.getItem(SESSION_KEY);
    void (async () => {
      await Promise.resolve();
      const savedLocale = window.localStorage.getItem("precheck-locale");
      if (savedLocale === "mr") { setLocale("mr"); document.documentElement.lang = "mr"; }
      if (!saved) return;
      try {
        const loaded = await api<Session>(`/api/v1/demo/sessions/${saved}`);
        setSession(loaded);
        if (loaded.current_step === "timeline") { const data = await api<{ events: TimelineEvent[] }>(`/api/v1/applications/${loaded.application_id}/timeline`); setTimeline(data.events); setScreen("timeline"); }
        else if (loaded.current_step === "ready") setScreen("ready");
        else if (loaded.current_step === "report") { setReport(await api<Report>(`/api/v1/applications/${loaded.application_id}/validation-runs/latest`)); setScreen("report"); }
        else if (loaded.current_step === "checklist" || loaded.current_step === "documents") { await loadDocuments(loaded.application_id); setScreen("documents"); }
        else setScreen("eligibility");
      } catch { window.localStorage.removeItem(SESSION_KEY); setError("We couldn’t resume this demo. Start a fresh demo below."); }
    })();
  }, []);

  const config = serviceCopy[session?.service_id === FARMER ? FARMER : SCHOLARSHIP];
  const allYes = answers.every(Boolean);
  function changeLocale(next: Locale) { setLocale(next); window.localStorage.setItem("precheck-locale", next); document.documentElement.lang = next; }
  function run(action: () => Promise<void>) { setBusy(true); setError(""); setRetryAction(null); action().catch((reason: unknown) => { setError(reason instanceof Error ? reason.message : "We couldn’t complete this step."); setRetryAction(() => action); }).finally(() => setBusy(false)); }
  function startDemo(serviceId: string) { run(async () => { const loaded = await api<Session>(`/api/v1/demo/sessions?service_id=${encodeURIComponent(serviceId)}`, { method: "POST" }); window.localStorage.setItem(SESSION_KEY, loaded.session_id); setSession(loaded); setAnswers([true, true, true]); setScreen("service"); }); }
  function loadDocuments(applicationId: string) { return api<{ documents: DocumentItem[] }>(`/api/v1/applications/${applicationId}/documents`).then(data => setDocuments(data.documents)); }
  function submitEligibility() { if (!session) return; run(async () => { await api(`/api/v1/applications/${session.application_id}/eligibility`, { method: "PUT", body: JSON.stringify({ state: answers[0] ? "Maharashtra" : "Other", annual_income: session.service_id === FARMER ? 0 : answers[1] ? 180000 : 300000, category_eligible: answers[2], confirms_basic_eligibility: allYes }) }); await loadDocuments(session.application_id); setScreen("documents"); }); }
  function selectFixture(documentKey: string, fixtureKey: string) { if (!session) return; run(async () => { await api(`/api/v1/applications/${session.application_id}/documents/select-fixture`, { method: "POST", body: JSON.stringify({ document_key: documentKey, fixture_key: fixtureKey }) }); await loadDocuments(session.application_id); setNotice(tx(locale, "Synthetic demo document added.", "कृत्रिम डेमो कागदपत्र जोडले.")); }); }
  function processDocuments() { if (!session) return; run(async () => { setNotice(""); setScreen("processing"); await api(`/api/v1/applications/${session.application_id}/documents/process`, { method: "POST" }); const checked = await api<Report>(`/api/v1/applications/${session.application_id}/validation-runs`, { method: "POST" }); setReport(checked); setScreen(checked.readiness.status === "READY_TO_SUBMIT" ? "ready" : "report"); }); }
  function correct(documentKey: string) { if (!session) return; const fixtureKey = config.corrections[documentKey as keyof typeof config.corrections]; if (!fixtureKey) return; run(async () => { await api(`/api/v1/applications/${session.application_id}/corrections`, { method: "POST", body: JSON.stringify({ operation: "replace_fixture", document_key: documentKey, fixture_key: fixtureKey }) }); await loadDocuments(session.application_id); const message = documentKey === "income_certificate" ? tx(locale, "Updated certificate added.", "अद्ययावत प्रमाणपत्र जोडले.") : documentKey === "supporting_proof" || documentKey === "testing_certificate" ? tx(locale, "Missing document added.", "हरवलेले कागदपत्र जोडले.") : tx(locale, "Corrected demo document added.", "दुरुस्त केलेले डेमो कागदपत्र जोडले."); setNotice(message); }); }
  function proveSubmissionBlocked() { if (!session) return; setBusy(true); setBlockingProof(""); api(`/api/v1/applications/${session.application_id}/submit`, { method: "POST" }).then(() => setBlockingProof("Unexpectedly accepted.")).catch((reason: unknown) => setBlockingProof(tx(locale, `Server rejected submission: ${reason instanceof Error ? reason.message : "Blocking issues remain."}`, "सर्व्हरने सबमिशन नाकारले: अडथळे दुरुस्त करणे आवश्यक आहे."))).finally(() => setBusy(false)); }
  function submit() { if (!session) return; run(async () => { await api(`/api/v1/applications/${session.application_id}/submit`, { method: "POST" }); const data = await api<{ events: TimelineEvent[] }>(`/api/v1/applications/${session.application_id}/timeline`); setTimeline(data.events); setScreen("timeline"); }); }
  function restart() { window.localStorage.removeItem(SESSION_KEY); setSession(null); setReport(null); setTimeline([]); setDocuments([]); setNotice(""); setBlockingProof(""); setScreen("landing"); }

  if (screen === "landing") return <Landing locale={locale} busy={busy} error={error} retryAction={retryAction} onLocaleChange={changeLocale} onStart={startDemo} run={run} clear={() => setError("")} />;

  return <main className="app-shell" lang={locale}>
    <header className="topbar"><button className="wordmark" onClick={restart}>PreCheck</button><div className="topbar-actions"><LanguageSwitch locale={locale} onChange={changeLocale} /><span className="demo-pill">{tx(locale, "DEMO / SIMULATED", "डेमो / सिम्युलेटेड")}</span></div></header>
    <div className="content">
      {screen !== "service" && <Progress screen={screen} locale={locale} />}
      {error && <ErrorMessage message={error} retryAction={retryAction} clear={() => setError("")} run={run} locale={locale} />}
      {notice && <div className="notice" role="status">{notice}</div>}

      {screen === "service" && <section className="screen"><span className="eyebrow">{tx(locale, "REPRESENTATIVE SCENARIO · SYNTHETIC", "प्रातिनिधिक उदाहरण · कृत्रिम डेटा")}</span><h2>{t(locale, config.scenario)}</h2><p className="muted">{tx(locale, "This fictional journey is based on published requirements. It does not reproduce a real applicant or connect to MahaDBT.", "हा काल्पनिक प्रवास प्रकाशित अटींवर आधारित आहे. तो खऱ्या अर्जदाराची माहिती वापरत नाही आणि महाडीबीटीशी जोडलेला नाही.")}</p><article className="citizen-card"><span className="avatar">{config.initials}</span><div><strong>{session?.applicant.name}</strong><span>{t(locale, config.role)}</span><span>{t(locale, config.service)}</span></div></article><Button onClick={() => setScreen("eligibility")}>{t(locale, config.review)}</Button></section>}

      {screen === "eligibility" && <section className="screen"><span className="eyebrow">{tx(locale, "1 · PREPARE", "1 · तयारी")}</span><h2>{tx(locale, "Check the published basic eligibility", "प्रकाशित मूलभूत पात्रता तपासा")}</h2><p className="muted">{tx(locale, `These answers describe ${config.person}’s fictional scenario. They are not an official eligibility decision.`, `ही उत्तरे ${config.person}च्या काल्पनिक उदाहरणासाठी आहेत. हा अधिकृत पात्रता निर्णय नाही.`)}</p><div className="profile-note"><strong>{session?.applicant.name}</strong><span>{session?.applicant.state} · {session?.service_name}</span></div>{config.eligibilityQuestions.map((question, index) => <fieldset key={question.en}><legend>{t(locale, question)}</legend><label><input name={`answer-${index}`} type="radio" checked={answers[index]} onChange={() => setAnswers(current => current.map((value, item) => item === index ? true : value))} /> {tx(locale, "Yes", "होय")}</label><label><input name={`answer-${index}`} type="radio" checked={!answers[index]} onChange={() => setAnswers(current => current.map((value, item) => item === index ? false : value))} /> {tx(locale, "No", "नाही")}</label></fieldset>)}{!allYes && <p className="inline-help">{tx(locale, "Choose “Yes” for all three questions to continue with this seeded scenario.", "हे डेमो उदाहरण पुढे नेण्यासाठी तिन्ही प्रश्नांना ‘होय’ निवडा.")}</p>}<Button onClick={submitEligibility} disabled={busy || !allYes}>{tx(locale, "See required documents", "आवश्यक कागदपत्रे पहा")}</Button></section>}

      {screen === "documents" && <section className="screen"><span className="eyebrow">{tx(locale, "2 · DOCUMENTS", "2 · कागदपत्रे")}</span><h2>{tx(locale, `What ${config.person} needs`, `${config.person}ला आवश्यक कागदपत्रे`)}</h2><p className="muted">{tx(locale, "These are synthetic demo documents. Never upload real personal information to this prototype.", "ही कृत्रिम डेमो कागदपत्रे आहेत. या प्रोटोटाइपमध्ये खरी वैयक्तिक माहिती अपलोड करू नका.")}</p><div className="document-list">{documents.map(document => { const info = config.documents[document.document_key as keyof typeof config.documents]; const missing = document.status === "missing"; return <article className="document-card" key={document.document_key}><div className="document-heading"><h3>{t(locale, info.name)}</h3><span className={`status-badge ${missing ? "required" : "uploaded"}`}>{missing ? tx(locale, "Required", "आवश्यक") : tx(locale, "Uploaded · Demo", "जोडले · डेमो")}</span></div><p>{t(locale, info.why)}</p><small>{t(locale, info.validity)}</small>{missing ? <Button secondary disabled={busy} onClick={() => selectFixture(document.document_key, config.missingFixture)}>{tx(locale, "Add demo document", "डेमो कागदपत्र जोडा")}</Button> : <span className="document-ready">{tx(locale, "Provided for demo", "डेमोसाठी उपलब्ध")}</span>}</article>; })}</div><div className="recovery-demo"><strong>{tx(locale, "Recovery built in", "पुनर्प्राप्तीची सोय")}</strong><p>{tx(locale, "Refresh at any step. The opaque session ID restores the server-reported journey without storing document contents in the browser.", "कोणत्याही टप्प्यावर रिफ्रेश करा. ब्राउझरमध्ये कागदपत्रांचा मजकूर न ठेवता सत्र क्रमांकावरून प्रवास पुन्हा सुरू होतो.")}</p></div><Button onClick={processDocuments} disabled={busy}>{tx(locale, "Run PreCheck", "प्रीचेक चालवा")}</Button></section>}

      {screen === "processing" && <section className="screen centered"><div className="loader" aria-hidden="true" /><span className="eyebrow">{tx(locale, "PRECHECK IN PROGRESS", "प्रीचेक सुरू आहे")}</span><h2>{tx(locale, `Checking ${config.person}’s application`, `${config.person}चा अर्ज तपासत आहे`)}</h2><p className="muted">{tx(locale, "Comparing synthetic details, document types, names and dates.", "कृत्रिम तपशील, कागदपत्रांचे प्रकार, नावे आणि तारखा यांची तुलना होत आहे.")}</p></section>}

      {screen === "report" && report && <ReportScreen report={report} busy={busy} notice={notice} onCorrect={correct} onRecheck={processDocuments} onProveBlocked={proveSubmissionBlocked} blockingProof={blockingProof} locale={locale} person={config.person} serviceId={session?.service_id ?? SCHOLARSHIP} />}

      {screen === "ready" && <section className="screen"><div className="success-icon">✓</div><span className="eyebrow green">{tx(locale, "PRECHECK COMPLETE", "प्रीचेक पूर्ण")}</span><h2>{tx(locale, "Ready to submit", "सबमिट करण्यासाठी तयार")}</h2><p className="success-lede">{tx(locale, "All mandatory PreCheck checks have passed.", "प्रीचेकच्या सर्व अनिवार्य तपासण्या यशस्वी झाल्या.")}</p><ul className="passed-list"><li>{tx(locale, "Identity details consistent", "ओळख तपशील सुसंगत")}</li><li>{tx(locale, "Required documents present", "आवश्यक कागदपत्रे उपलब्ध")}</li><li>{tx(locale, "Document dates checked", "कागदपत्रांच्या तारखा तपासल्या")}</li><li>{tx(locale, "Bank information reviewed", "बँक माहिती तपासली")}</li></ul><p className="score-secondary">{tx(locale, "Readiness score", "तयारी गुण")} <strong>100%</strong></p><div className="trust-card"><strong>{tx(locale, "Why this result is repeatable", "हा निकाल पुनरावृत्तीयोग्य का आहे")}</strong><p>{tx(locale, "Allowlisted rules—not an open-ended AI decision—evaluate the same evidence the same way.", "निश्चित नियम—मुक्त एआय निर्णय नाही—त्याच पुराव्याचे समान मूल्यमापन करतात.")}</p><Link href="/about">{tx(locale, "See rule and source boundaries", "नियम आणि स्रोत मर्यादा पहा")}</Link></div><div className="simulation-note"><strong>{tx(locale, "Demo / Simulated", "डेमो / सिम्युलेटेड")}</strong><span>{tx(locale, "Nothing will be sent to a government department.", "कोणत्याही सरकारी विभागाला काहीही पाठवले जाणार नाही.")}</span></div><Button onClick={submit} disabled={busy}>{tx(locale, "Continue to simulated submission", "सिम्युलेटेड सबमिशन पुढे सुरू ठेवा")}</Button></section>}

      {screen === "timeline" && <section className="screen"><span className="eyebrow green">{tx(locale, "SIMULATED SUBMISSION", "सिम्युलेटेड सबमिशन")}</span><h2>{tx(locale, "Application timeline", "अर्जाची कालरेषा")}</h2><p className="muted">{tx(locale, "This confirms only the prototype simulation. No government system was contacted.", "हे फक्त प्रोटोटाइप सिम्युलेशनची पुष्टी करते. कोणत्याही सरकारी प्रणालीशी संपर्क झाला नाही.")}</p><div className="timeline">{timeline.map(event => <div className="timeline-item" key={`${event.status}-${event.occurred_at}`}><i /><div><span>{event.status.replaceAll("_", " ")}</span><strong>{event.message}</strong></div></div>)}</div><Button secondary onClick={restart}>{tx(locale, "Check another service", "दुसरी सेवा तपासा")}</Button></section>}
    </div>
    <footer>{tx(locale, "Independent hackathon prototype · Fictional data · ", "स्वतंत्र हॅकाथॉन प्रोटोटाइप · काल्पनिक डेटा · ")}<Link href="/about">{tx(locale, "About & transparency", "माहिती आणि पारदर्शकता")}</Link></footer>
  </main>;
}

function Landing({ locale, busy, error, retryAction, onLocaleChange, onStart, run, clear }: { locale: Locale; busy: boolean; error: string; retryAction: (() => Promise<void>) | null; onLocaleChange: (locale: Locale) => void; onStart: (serviceId: string) => void; run: (action: () => Promise<void>) => void; clear: () => void }) {
  return <main className="landing-shell" lang={locale}><nav><strong>PreCheck</strong><div><LanguageSwitch locale={locale} onChange={onLocaleChange} /><Link href="/about">{tx(locale, "About & transparency", "माहिती आणि पारदर्शकता")}</Link></div></nav><section className="hero"><div className="hero-copy"><div className="hero-labels"><span>BUILD WHAT MOVES INDIA</span><span>{tx(locale, "TWO WORKING CIVIC JOURNEYS", "दोन कार्यरत नागरी सेवा प्रवास")}</span></div><span className="eyebrow">{tx(locale, "MAHADBT APPLICATION PRECHeck", "महाडीबीटी अर्ज पूर्वतपासणी")}</span><h1>{tx(locale, "Find the rejection before the application leaves your hands.", "अर्ज पाठवण्यापूर्वीच संभाव्य नकाराचे कारण शोधा.")}</h1><p><strong>{tx(locale, "One verification engine, two public-benefit journeys.", "एक तपासणी इंजिन, दोन सार्वजनिक-लाभ प्रवास.")}</strong> {tx(locale, "Choose a fictional scholarship or farm-subsidy scenario and fix every blocker before simulated submission.", "काल्पनिक शिष्यवृत्ती किंवा कृषी अनुदान उदाहरण निवडा आणि सिम्युलेटेड सबमिशनपूर्वी प्रत्येक अडथळा दुरुस्त करा.")}</p>{error && <ErrorMessage message={error} retryAction={retryAction} clear={clear} run={run} locale={locale} />}<div className="service-chooser" aria-label={tx(locale, "Choose a demo service", "डेमो सेवा निवडा")}><article><span className="service-number">01</span><h2>{tx(locale, "Student scholarship", "विद्यार्थी शिष्यवृत्ती")}</h2><p>{tx(locale, "Rahul’s MahaDBT Post-Matric Scholarship", "राहुलची महाडीबीटी मॅट्रिकोत्तर शिष्यवृत्ती")}</p><Button onClick={() => onStart(SCHOLARSHIP)} disabled={busy}>{tx(locale, "Check Rahul’s application", "राहुलचा अर्ज तपासा")}</Button></article><article className="farmer-service"><span className="service-number">02</span><h2>{tx(locale, "Farm equipment subsidy", "कृषी उपकरण अनुदान")}</h2><p>{tx(locale, "Sunita’s MahaDBT Farm Mechanization Subsidy", "सुनीताचे महाडीबीटी कृषी यांत्रिकीकरण अनुदान")}</p><Button onClick={() => onStart(FARMER)} disabled={busy}>{tx(locale, "Check Sunita’s subsidy application", "सुनीताचा अनुदान अर्ज तपासा")}</Button></article></div><div id="proof" className="outcome-preview"><div><span>{tx(locale, "BEFORE PRECHECK", "प्रीचेकपूर्वी")}</span><strong>58%</strong><small>{tx(locale, "Not ready · 3 blockers", "तयार नाही · 3 अडथळे")}</small></div><i aria-hidden="true">→</i><div><span>{tx(locale, "AFTER GUIDED FIXES", "मार्गदर्शित दुरुस्तीनंतर")}</span><strong>100%</strong><small>{tx(locale, "Ready to submit", "सबमिट करण्यासाठी तयार")}</small></div></div><p className="disclaimer">{tx(locale, "Independent prototype. All people, documents, checks, integrations and submissions are fictional or simulated.", "स्वतंत्र प्रोटोटाइप. सर्व व्यक्ती, कागदपत्रे, तपासण्या, जोडण्या आणि सबमिशन काल्पनिक किंवा सिम्युलेटेड आहेत.")}</p></div></section></main>;
}

function ErrorMessage({ message, retryAction, clear, run, locale }: { message: string; retryAction: (() => Promise<void>) | null; clear: () => void; run: (action: () => Promise<void>) => void; locale: Locale }) {
  return <div className="error" role="alert"><strong>{tx(locale, "We couldn’t complete that step.", "हा टप्पा पूर्ण करता आला नाही.")}</strong><span>{message}</span><div>{retryAction && <button className="error-action" onClick={() => run(retryAction)}>{tx(locale, "Try again", "पुन्हा प्रयत्न करा")}</button>}<button className="error-action" onClick={clear}>{tx(locale, "Dismiss", "बंद करा")}</button></div></div>;
}

function ReportScreen({ report, busy, notice, onCorrect, onRecheck, onProveBlocked, blockingProof, locale, person, serviceId }: { report: Report; busy: boolean; notice: string; onCorrect: (key: string) => void; onRecheck: () => void; onProveBlocked: () => void; blockingProof: string; locale: Locale; person: string; serviceId: string }) {
  const blockers = report.results.filter(result => result.outcome === "FAIL");
  const warnings = report.results.filter(result => result.outcome === "WARNING");
  const passed = report.results.filter(result => result.outcome === "PASS");
  return <section className="screen"><span className="eyebrow">{tx(locale, "3 · PRECHECK RESULTS", "3 · प्रीचेक निकाल")}</span><div className="readiness-state"><span>{tx(locale, "NOT READY TO SUBMIT", "सबमिट करण्यासाठी तयार नाही")}</span><h2>{tx(locale, `${blockers.length} things need your attention`, `${blockers.length} बाबींकडे लक्ष देणे आवश्यक आहे`)}</h2><p>{tx(locale, `Fix these likely blockers before ${person} submits.`, `${person}ने सबमिट करण्यापूर्वी हे संभाव्य अडथळे दुरुस्त करा.`)}</p></div><p className="score-secondary">{tx(locale, "Readiness score", "तयारी गुण")} <strong>{report.readiness.score}%</strong> · {warnings.length} {tx(locale, "item worth checking", "तपासण्यासारखी बाब")}</p><div className="server-proof"><span className="eyebrow">{tx(locale, "LIVE BACKEND PROOF", "प्रत्यक्ष बॅकएंड पुरावा")}</span><strong>{tx(locale, "The score cannot bypass a blocker.", "गुण अडथळ्याला वगळू शकत नाहीत.")}</strong><p>{tx(locale, "The API must reject this not-ready submission with HTTP 409.", "API ने हा अपूर्ण अर्ज HTTP 409 सह नाकारणे आवश्यक आहे.")}</p><Button secondary onClick={onProveBlocked} disabled={busy}>{tx(locale, "Try blocked submission", "अपूर्ण अर्ज सबमिट करून पहा")}</Button>{blockingProof && <div className="proof-result" role="status">✓ {blockingProof}</div>}</div><ResultGroup title={tx(locale, "Likely blockers", "संभाव्य अडथळे")} tone="bad" results={blockers} onCorrect={onCorrect} disabled={busy} locale={locale} serviceId={serviceId} /><ResultGroup title={tx(locale, "Worth checking", "तपासण्यासारखे")} tone="warn" results={warnings} onCorrect={onCorrect} disabled={busy} locale={locale} serviceId={serviceId} /><ResultGroup title={tx(locale, "Checks passed", "यशस्वी तपासण्या")} tone="good" results={passed} disabled={busy} locale={locale} serviceId={serviceId} />{notice && <p className="recheck-help">{tx(locale, "Changes saved. Run PreCheck again for the updated result.", "बदल जतन झाले. नवीन निकालासाठी प्रीचेक पुन्हा चालवा.")}</p>}<div className="trust-card"><strong>{tx(locale, "Deterministic trust boundary", "निश्चित नियमांची विश्वास मर्यादा")}</strong><p>{tx(locale, `${report.results.length} allowlisted rules evaluate this journey. No generative model decides eligibility.`, `${report.results.length} पूर्वनिश्चित नियम हा प्रवास तपासतात. कोणतेही जनरेटिव्ह मॉडेल पात्रता ठरवत नाही.`)}</p><Link href="/about">{tx(locale, "Read sources and limitations", "स्रोत आणि मर्यादा वाचा")}</Link></div><Button onClick={onRecheck} disabled={busy}>{tx(locale, "Run PreCheck again", "प्रीचेक पुन्हा चालवा")}</Button></section>;
}

function ResultGroup({ title, tone, results, onCorrect, disabled, locale, serviceId }: { title: string; tone: string; results: Result[]; onCorrect?: (key: string) => void; disabled?: boolean; locale: Locale; serviceId: string }) {
  function correction(result: Result) {
    if (result.rule_id === "NAME_MATCH") return ["identity", tx(locale, "Fix name with demo document", "डेमो कागदपत्राने नाव दुरुस्त करा")];
    if (result.rule_id === "CERTIFICATE_VALIDITY") return ["income_certificate", tx(locale, "Replace expired certificate", "कालबाह्य प्रमाणपत्र बदला")];
    if (result.rule_id === "BANK_ACCOUNT_NAME_MATCH") return ["bank_proof", tx(locale, "Use matching bank proof", "जुळणारा बँक पुरावा वापरा")];
    if (result.rule_id === "LAND_NAME_MATCH" || result.rule_id === "LAND_RECORD_FRESHNESS") return ["land_record", tx(locale, "Use a current matching 7/12", "नवीन आणि जुळणारा ७/१२ वापरा")];
    if (result.rule_id === "REQUIRED_DOCUMENT_PRESENT") return [serviceId === FARMER ? "testing_certificate" : "supporting_proof", tx(locale, "Add missing demo document", "हरवलेले डेमो कागदपत्र जोडा")];
    return null;
  }
  return <div className="result-group"><div className={`group-title ${tone}`}><strong>{title}</strong><span>{results.length}</span></div>{results.map(result => { const fix = correction(result); const displayTitle = resultTitles[result.rule_id] ? t(locale, resultTitles[result.rule_id]) : result.title; return <details className="result" key={result.rule_id}><summary><span className="result-mark">{tone === "good" ? "✓" : "!"}</span><strong>{displayTitle}</strong><span className="chevron">+</span></summary><div className="result-detail"><h4>{tx(locale, "Why did PreCheck flag this?", "प्रीचेकने ही बाब का दाखवली?")}</h4><p><b>{tx(locale, "What we compared", "काय तुलना केली")}</b>{result.checked}</p><p><b>{tx(locale, "What we found", "काय आढळले")}</b>{result.evidence}</p><p><b>{tx(locale, "Why this could matter", "हे महत्त्वाचे का आहे")}</b>{result.why_it_matters}</p><p><b>{tx(locale, "What to do", "काय करावे")}</b>{result.remediation}</p>{onCorrect && fix && <Button secondary disabled={disabled} onClick={() => onCorrect(fix[0])}>{fix[1]}</Button>}</div></details>; })}</div>;
}
