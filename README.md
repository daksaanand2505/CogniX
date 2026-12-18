# CogniX — Intelligence Behind Every Purchase.

**Stop comparing tabs. Start making smarter buying decisions.**

CogniX is a shopping intelligence platform designed to help people make better-informed online purchases. It brings product matching, marketplace price comparison, product evaluation, and purchase guidance into one place.

Finding the cheapest listing is easy. Finding the right deal is harder.

A product may appear cheaper because it is a different storage variant, an unavailable offer, or simply not the same product. CogniX looks beyond the displayed price to help users understand what they are actually comparing.

---

## The Problem

Imagine wanting to buy a smartphone.

You check Amazon. Then Flipkart. Then Tata CLiQ. You compare prices, open multiple listings, verify specifications, and still wonder whether you've found the best deal.

**Too many tabs. Too many listings. Not enough clarity.**

CogniX aims to simplify this process by turning scattered shopping information into a more structured purchase decision.

## What CogniX Does

- **Product Search:** Search for products and explore available marketplace listings.
- **Intelligent Product Matching:** Distinguish exact matches, possible matches, and unrelated listings.
- **Price Intelligence:** Compare valid offers and identify the lowest, highest, average, and potential savings.
- **Product Evaluation:** Examine specification completeness, listing accuracy, and offer availability.
- **Purchase Guidance:** Generate explainable BUY, WAIT, AVOID, or INSUFFICIENT EVIDENCE decisions.
- **Budget Analysis:** Evaluate purchase decisions against a user's spending limit.
- **Alternative Discovery:** Explore other products available in the search results.

## How It Works

1. A user searches for a product.
2. CogniX retrieves product listings from the configured data provider.
3. The matching engine identifies corresponding products and variants.
4. The intelligence engine evaluates prices, specifications, and available evidence.
5. The platform presents comparisons, recommendations, and alternatives.

The goal is not simply to find the lowest price. It is to help users understand the quality of the information behind a purchase decision.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | CSS |
| Backend | Python, FastAPI |
| API Communication | HTTPX, REST |
| Data Integration | QuickCommerceAPI |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Architecture

CogniX follows a modular architecture that separates the user interface, API layer, marketplace providers, product matching, and shopping intelligence logic.

```text
                 USER
                   |
                   v
          React + TypeScript
                   |
                   v
             FastAPI
                   |
          Provider Manager
                   |
          +--------+--------+
          |                 |
          v                 v
     Sample Data      QuickCommerceAPI
          |                 |
          +--------+--------+
                   |
                   v
          Product Matching
                   |
                   v
         Shopping Intelligence
                   |
          +--------+--------+
          |        |        |
          v        v        v
        Price   Evaluation Decision
        Analysis  Engine    Engine
                   |
                   v
          Recommendations
                   |
                   v
             Frontend
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 20+
- npm

### 1. Clone the repository

```bash
git clone https://github.com/daksaanand2505/CogniX.git
cd CogniX
```

### 2. Set up the backend

```powershell
cd backend

py -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt

Copy-Item .env.example .env
```

Keep the provider in sample mode for initial testing.

Start the backend:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Set up the frontend

Open another terminal:

```bash
cd frontend

npm install
npm run dev
```

Open the local frontend URL displayed by Vite, usually:

`http://localhost:5173`

### 4. Explore the API

FastAPI interactive documentation:

`http://127.0.0.1:8000/docs`

Available endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend health check |
| GET | `/api/providers/status` | Provider status |
| POST | `/api/products/search` | Search and evaluate products |

## Data Sources

CogniX currently supports:

- Local sample data for safe development and demonstrations.
- QuickCommerceAPI integration for marketplace data retrieval.

The sample provider is the default configuration. Live provider mode requires an API key and explicit configuration. External API usage may consume credits.

## Current Scope & Limitations

We believe transparent limitations are just as important as advertised features.

- Sample mode uses demonstration data, not current marketplace prices.
- Live marketplace availability depends on the configured provider and its response.
- Historical price information is not currently available, limiting reliable WAIT recommendations.
- Alternative discovery is currently restricted to products returned by the same search.
- Product evaluation uses available listing and specification evidence; it does not independently verify product performance or customer reviews.
- Purchase decisions are deterministic and explainable, rather than generated by an implemented LLM.

## Testing

Backend tests:

```bash
cd backend
python -m pytest -q
```

## Project Vision

CogniX is being developed towards a broader shopping intelligence platform — one that helps people move beyond comparing prices and towards understanding products, evaluating evidence, and making confident purchase decisions.

**Less searching. More understanding. Smarter shopping.**

---

*CogniX — Intelligence Behind Every Purchase.*