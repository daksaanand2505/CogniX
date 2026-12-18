import { useEffect, useState } from "react";
import { ArrowUpRight, Search, Sparkles, ShieldCheck, GitCompareArrows } from "lucide-react";

type HealthState = "checking" | "online" | "offline";

export default function App() {
  const [health, setHealth] = useState<HealthState>("checking");

  useEffect(() => {
    let active = true;
    fetch("/api/health")
      .then((response) => {
        if (!response.ok) throw new Error("Backend health check failed");
        return response.json();
      })
      .then(() => { if (active) setHealth("online"); })
      .catch(() => { if (active) setHealth("offline"); });
    return () => { active = false; };
  }, []);

  return (
    <main className="page-shell">
      <nav className="topbar">
        <a className="brand" href="/" aria-label="CogniX home">
          <span className="brand-mark">C</span>
          <span>Cogni<span className="brand-accent">X</span></span>
        </a>
        <div className="status">
          <span className={`status-dot ${health}`} />
          API {health === "checking" ? "checking" : health}
        </div>
      </nav>

      <section className="hero">
        <div className="eyebrow"><Sparkles size={15} /> AI-POWERED SHOPPING INTELLIGENCE</div>
        <h1>Shop smarter.<br /><span>Choose with confidence.</span></h1>
        <p className="subtitle">Compare products, uncover real value, and make your next purchase a smarter one.</p>
        <div className="search-panel">
          <Search size={19} />
          <input type="text" placeholder="Search a product or paste a product URL..." aria-label="Search for a product" disabled />
          <button type="button" disabled aria-label="Search coming soon">Explore <ArrowUpRight size={16} /></button>
        </div>
        <p className="hint">Product search is coming in our next development stage.</p>
      </section>

      <section className="feature-grid" aria-label="CogniX capabilities">
        <article className="feature-card">
          <div className="feature-icon"><GitCompareArrows size={20} /></div>
          <h2>Compare intelligently</h2>
          <p>Bring product listings together and identify genuine matches across stores.</p>
        </article>
        <article className="feature-card">
          <div className="feature-icon"><Sparkles size={20} /></div>
          <h2>Understand the value</h2>
          <p>Look beyond the lowest price to evaluate specifications and overall value.</p>
        </article>
        <article className="feature-card">
          <div className="feature-icon"><ShieldCheck size={20} /></div>
          <h2>Decide confidently</h2>
          <p>Get transparent evidence to help decide whether to buy, wait, or avoid.</p>
        </article>
      </section>

      <footer><span>COGNIX</span><span>Intelligence Behind Every Purchase.</span></footer>
    </main>
  );
}
