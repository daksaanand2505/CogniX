import { FormEvent, useEffect, useMemo, useState } from "react";
import { ArrowUpRight, Search, Sparkles, ShieldCheck, GitCompareArrows, LoaderCircle, ExternalLink, RefreshCw } from "lucide-react";

type Health = "checking" | "online" | "offline";
type Product = { product_id: string; title: string; brand?: string | null; model_number?: string | null; category: string; description?: string | null; variant?: string | null; attributes: Record<string, unknown> };
type Listing = { listing_id: string; product_id: string; marketplace: string; title: string; product_url: string; seller?: string | null; price?: number | string | null; currency: string; availability: string; match_status: "exact" | "possible" | "unmatched"; match_confidence: number; match_reasons: string[] };
type Offer = { marketplace: string; price: string | number; currency: string; product_url: string; seller?: string | null };
type Intel = { price_intelligence: { status: string; lowest_price?: string; highest_price?: string; average_price?: string; potential_savings?: string; offer_count?: number; currency?: string; message?: string }; evaluation: { status: string; scores: { evidence_quality: number; specification_completeness: number }; evidence_reasons: string[]; limitations: string[] }; decision: { decision: string; reasons: string[] }; recommendation: { recommendation: string; reasons: string[]; recommended_offer?: Offer | null }; alternatives: { alternatives: { product_id: string; title: string; brand?: string; attributes: Record<string, unknown>; lowest_price?: string; currency?: string; reasons: string[]; best_offer?: Offer }[]; message: string } };
type SearchResult = { success: boolean; query: string; data_mode: "sample" | "live"; notice: string; product_count: number; listing_count: number; match_summary: Record<string, number>; products: Product[]; listings: Listing[]; intelligence: Record<string, Intel> };

const money = (value?: string | number | null, currency = "INR") => {
  if (value == null || value === "") return "—";
  const amount = Number(value);
  if (!Number.isFinite(amount)) return `${currency} ${value}`;
  try { return new Intl.NumberFormat("en-IN", { style: "currency", currency, maximumFractionDigits: 0 }).format(amount); }
  catch { return `${currency} ${amount.toLocaleString("en-IN")}`; }
};
const marketName = (value: string) => ({ amazon: "Amazon", flipkart: "Flipkart", tata_cliq: "Tata CLiQ" }[value] || value);

export default function App() {
  const [health, setHealth] = useState<Health>("checking");
  const [query, setQuery] = useState("");
  const [maxBudget, setMaxBudget] = useState("");
  const [result, setResult] = useState<SearchResult | null>(null);
  const [selected, setSelected] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const checkHealth = () => fetch("/api/health").then(r => { if (!r.ok) throw new Error(); setHealth("online"); }).catch(() => setHealth("offline"));
  useEffect(() => { void checkHealth(); }, []);

  const product = result?.products.find(p => p.product_id === selected) || result?.products[0];
  const intel = product && result ? result.intelligence[product.product_id] : undefined;
  const listings = useMemo(() => product && result ? result.listings.filter(l => l.product_id === product.product_id) : [], [product, result]);

  async function search(event: FormEvent) {
    event.preventDefault();
    const clean = query.trim();
    if (!clean) { setError("Enter a product name, brand, or model to search."); return; }
    setLoading(true); setError(""); setResult(null); setSelected("");
    try {
      const response = await fetch("/api/products/search", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ query: clean, ...(maxBudget ? { max_budget: Number(maxBudget) } : {}) }) });
      const body = await response.json();
      if (!response.ok) throw new Error(typeof body.detail === "string" ? body.detail : "Search failed. Please try again.");
      setResult(body as SearchResult);
      if (body.products?.[0]) setSelected(body.products[0].product_id);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Could not reach the CogniX API.";
      setError(message.includes("Failed to fetch") ? "Cannot reach the backend. Check that the API is running, then try again." : message);
      await checkHealth();
    } finally { setLoading(false); }
  }

  const decision = intel?.decision.decision || "INSUFFICIENT_EVIDENCE";
  return <main className="page-shell">
    <nav className="topbar"><a className="brand" href="/" aria-label="CogniX home"><span className="brand-mark">C</span><span>Cogni<span className="brand-accent">X</span></span></a>
      <div className="nav-right"><span className="mode-chip"><span className={`status-dot ${result?.data_mode || "sample"}`} />{result?.data_mode === "live" ? "Live provider" : "Sample mode"}</span><span className="status"><span className={`status-dot ${health}`} />API {health}</span></div>
    </nav>
    <section className="hero">
      <div className="eyebrow"><Sparkles size={15} /> AI-POWERED SHOPPING INTELLIGENCE</div>
      <h1>Shop smarter.<br/><span>Choose with confidence.</span></h1>
      <p className="subtitle">Compare products, uncover real value, and make your next purchase a smarter one.</p>
      <form className="search-panel" onSubmit={search}><Search size={19}/><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search a product, brand, or model…" aria-label="Search for a product" maxLength={200}/><label className="budget-field"><span>₹</span><input type="number" min="1" step="1" value={maxBudget} onChange={e => setMaxBudget(e.target.value)} placeholder="Budget" aria-label="Optional maximum budget in rupees"/></label><button type="submit" disabled={loading}>{loading ? <><LoaderCircle className="spin" size={16}/> Searching</> : <>Explore <ArrowUpRight size={16}/></>}</button></form>
      <p className="hint">{result ? result.notice : "Compare offers from Amazon India, Flipkart, and Tata CLiQ."}</p>
    </section>

    {error && <section className="notice error" role="alert"><span>{error}</span><button onClick={() => void checkHealth()} className="text-button"><RefreshCw size={15}/> Check connection</button></section>}
    {result && result.products.length === 0 && <section className="empty-state"><Search size={25}/><h2>No matching products</h2><p>Try a broader product name, brand, or model number.</p></section>}
    {result && result.products.length > 0 && product && intel && <section className="results">
      <div className="results-heading"><div><span className="section-kicker">SEARCH RESULTS</span><h2>{result.product_count} product{result.product_count === 1 ? "" : "s"} found</h2></div><span className={`data-badge ${result.data_mode}`}>{result.data_mode === "sample" ? "DEMO DATA" : "LIVE DATA"}</span></div>
      <div className="results-layout">
        <aside className="product-list" aria-label="Products"><div className="list-label">CANONICAL PRODUCTS</div>{result.products.map(p => <button key={p.product_id} className={`product-option ${p.product_id === product.product_id ? "active" : ""}`} onClick={() => setSelected(p.product_id)}><span className="product-option-title">{p.title}</span><span className="product-option-sub">{p.variant || p.category}</span></button>)}</aside>
        <article className="product-detail">
          <div className="product-top"><div><span className="section-kicker">{product.brand || product.category}{product.model_number ? ` · ${product.model_number}` : ""}</span><h2>{product.title}</h2><p className="variant">{product.variant || product.category}</p></div><span className={`decision-badge ${decision.toLowerCase()}`}>{decision.replace(/_/g, " ")}</span></div>
          <div className="stat-grid"><div className="stat-card"><span>LOWEST VERIFIED</span><strong>{money(intel.price_intelligence.lowest_price, intel.price_intelligence.currency)}</strong></div><div className="stat-card"><span>HIGHEST</span><strong>{money(intel.price_intelligence.highest_price, intel.price_intelligence.currency)}</strong></div><div className="stat-card"><span>AVERAGE</span><strong>{money(intel.price_intelligence.average_price, intel.price_intelligence.currency)}</strong></div><div className="stat-card saving"><span>POTENTIAL SAVINGS</span><strong>{money(intel.price_intelligence.potential_savings, intel.price_intelligence.currency)}</strong></div></div>
          <div className="detail-grid">
            <section className="info-card specs"><h3>Product specifications</h3>{product.description && <p className="description">{product.description}</p>}<dl><div><dt>Category</dt><dd>{product.category}</dd></div>{product.model_number && <div><dt>Model</dt><dd>{product.model_number}</dd></div>}{Object.entries(product.attributes || {}).map(([key, value]) => <div key={key}><dt>{key.replace(/_/g, " ")}</dt><dd>{String(value)}</dd></div>)}</dl></section>
            <section className="info-card evidence"><h3>Evidence quality <strong>{intel.evaluation.scores.evidence_quality}/100</strong></h3><div className="meter"><span style={{ width: `${intel.evaluation.scores.evidence_quality}%` }}/></div><p className="muted">Specifications {intel.evaluation.scores.specification_completeness}% complete · {intel.evaluation.status.replace(/_/g, " ")}</p><ul>{intel.evaluation.evidence_reasons.map((reason, i) => <li key={i}>{reason}</li>)}</ul></section>
          </div>
          <section className="info-card offers"><div className="card-heading"><h3>Marketplace offers</h3><span>{listings.length} listings</span></div>{listings.length === 0 ? <p className="muted">No marketplace listings were returned.</p> : <div className="table-wrap"><table><thead><tr><th>Marketplace</th><th>Price</th><th>Match</th><th>Availability</th><th></th></tr></thead><tbody>{listings.map(l => <tr key={l.listing_id}><td><b>{marketName(l.marketplace)}</b><small>{l.seller || l.title}</small></td><td className="price-cell">{money(l.price, l.currency)}</td><td><span className={`match-tag ${l.match_status}`}>{l.match_status} · {l.match_confidence}%</span><small>{l.match_reasons.join(" ")}</small></td><td>{l.availability.replace(/_/g, " ")}</td><td><a href={l.product_url} target="_blank" rel="noreferrer" aria-label={`Open ${marketName(l.marketplace)} listing`}><ExternalLink size={16}/></a></td></tr>)}</tbody></table></div>}</section>
          <div className="detail-grid lower-grid"><section className="info-card decision-card"><h3><ShieldCheck size={17}/> Purchase guidance</h3><span className={`decision-word ${decision.toLowerCase()}`}>{decision.replace(/_/g, " ")}</span><ul>{intel.decision.reasons.map((reason, i) => <li key={i}>{reason}</li>)}</ul><p className="muted">{intel.recommendation.reasons.join(" ")}</p></section>
            <section className="info-card alternatives"><h3><GitCompareArrows size={17}/> Better alternatives</h3>{intel.alternatives.alternatives.length ? intel.alternatives.alternatives.map(alt => <div className="alternative" key={alt.product_id}><div><b>{alt.title}</b><small>{Object.entries(alt.attributes).map(([k,v]) => `${k}: ${v}`).join(" · ")}</small><small>{alt.reasons.join(" ")}</small></div><strong>{money(alt.lowest_price, alt.currency)}</strong></div>) : <p className="muted">No alternatives were returned for this search.</p>}</section></div>
          {intel.evaluation.limitations.length > 0 && <p className="limitations">Evidence limits: {intel.evaluation.limitations.join(" ")}</p>}
        </article>
      </div>
    </section>}
    {!result && !loading && <section className="feature-grid" aria-label="CogniX capabilities"><article className="feature-card"><div className="feature-icon"><GitCompareArrows size={20}/></div><h2>Compare intelligently</h2><p>Bring product listings together and identify genuine matches across stores.</p></article><article className="feature-card"><div className="feature-icon"><Sparkles size={20}/></div><h2>Understand the value</h2><p>Look beyond the lowest price to evaluate specifications and overall value.</p></article><article className="feature-card"><div className="feature-icon"><ShieldCheck size={20}/></div><h2>Decide confidently</h2><p>Get transparent evidence to help decide whether to buy, wait, or avoid.</p></article></section>}
    <footer><span>COGNIX</span><span>Intelligence Behind Every Purchase.</span></footer>
  </main>;
}
