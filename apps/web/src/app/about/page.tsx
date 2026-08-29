import Link from "next/link";

export default function AboutPage() {
  return (
    <main className="about-page">
      <nav className="landing-nav">
        <Link className="wordmark" href="/">PreCheck</Link>
        <Link href="/">Back to demo</Link>
      </nav>
      <header>
        <span className="eyebrow">ABOUT & TRANSPARENCY</span>
        <h1>Clear about what is real—and what is not.</h1>
        <p className="lede">PreCheck explores how likely scholarship and agricultural-subsidy application problems could be caught before submission.</p>
      </header>
      <section>
        <h2>What PreCheck is</h2>
        <p>An independent pre-submission prototype for scholarship and farm-mechanization subsidy journeys on Maharashtra’s MahaDBT portal.</p>
      </section>
      <section>
        <h2>A representative scenario</h2>
        <p>Rahul Patil and Sunita Jadhav are fictional. Their scenarios are based on published requirements, not personal testimonials or records of real rejected applications.</p>
      </section>
      <section>
        <h2>What works</h2>
        <ul className="plain-list">
          <li>Eligibility and document checklist</li>
          <li>Deterministic mismatch and validity checks</li>
          <li>Correction workflow and readiness assessment</li>
          <li>Server-side submission blocking</li>
          <li>Simulated submission and application timeline</li>
        </ul>
      </section>
      <section>
        <h2>What is simulated</h2>
        <ul className="plain-list">
          <li>MahaDBT and government integrations</li>
          <li>Identity, income, category and bank verification</li>
          <li>Application submission and processing</li>
          <li>Rahul’s and Sunita’s records, documents and extracted details</li>
        </ul>
      </section>
      <section>
        <h2>Not an eligibility decision</h2>
        <p>PreCheck covers deliberately limited subsets of published requirements. It cannot approve a scholarship or subsidy, establish legal land ownership or category status, or replace current guidance from the responsible authority.</p>
      </section>
      <section>
        <h2>Privacy</h2>
        <p>The demo uses fictional, synthetic information. Do not enter or upload real personal documents.</p>
      </section>
      <aside className="disclaimer-card">
        <strong>Independent prototype</strong>
        <p>PreCheck is not affiliated with, endorsed by, or operated by MahaDBT, the Government of Maharashtra, or the Government of India.</p>
      </aside>
      <section>
        <span className="eyebrow">SOURCE BOUNDARY</span>
        <h2>Published rules, versioned carefully</h2>
        <p>Scheme requirements can change. A production implementation would require authority-reviewed, versioned rules with an effective date and source attached to every decision.</p>
      </section>
      <Link className="button" href="/">Return to PreCheck</Link>
    </main>
  );
}
