# CogniX — Project Context

**Version:** 1.0  
**Project:** CogniX  
**Purpose:** AI-powered shopping intelligence and purchase decision support.

## 1. Product Vision

CogniX helps users make smarter purchasing decisions by comparing products across Indian e-commerce marketplaces.

It goes beyond finding the lowest price. It identifies matching products, evaluates specifications, analyses available pricing evidence and provides transparent purchase recommendations.

## 2. Initial Scope

- Initial category: Electronics & Gadgets.
- Target marketplaces: Amazon India, Flipkart and Tata CLiQ.
- Product input: Product name/model and product URL.
- Image-based product search: Future enhancement.
- Initial data provider: QuickCommerceAPI.
- API budget: Free APIs only.

## 3. Technology Stack

### Frontend
- React
- TypeScript
- Vite
- Plain CSS

### Backend
- Python
- FastAPI
- HTTPX
- Python-dotenv

### Initial storage
- SQLite

### Testing
- Pytest
- Frontend and integration testing

Do not introduce unnecessary dependencies or migrate to Tailwind CSS.

## 4. Architecture Principles

1. Build a modular monolith initially.
2. Keep frontend and backend responsibilities separate.
3. Keep all provider API calls inside the backend.
4. Use provider adapters to isolate external API dependencies.
5. Normalize provider responses into CogniX's canonical data models.
6. Keep matching, comparison and intelligence independent of the data provider.
7. Use local sample data for development and testing.
8. Make live, backup and sample data modes distinguishable.
9. Never fabricate missing product information or prices.

## 5. Data Provider Strategy

### Primary provider
QuickCommerceAPI.

- API key must remain in backend `.env`.
- Never expose API credentials in frontend code.
- Protect limited free API credits.
- Cache successful responses.
- Avoid unnecessary requests and automatic billable retries.

### Backup strategy

Design the application to support another permitted provider in the future.

If no live provider is available, use clearly labelled local sample data.

CogniX must not stop working simply because an API key expires or a provider becomes unavailable.

No paid API usage without explicit approval.

## 6. Core Intelligence Modules

Build the following modules independently:

1. Product input and URL parsing.
2. Product normalization.
3. Product and variant matching.
4. Cross-marketplace price comparison.
5. Specification comparison.
6. Value evaluation.
7. Purchase verdict generation.
8. Alternative product discovery.
9. Price history analysis (when sufficient historical data exists).

### Product matching

Every candidate must be classified as:

- Exact match
- Possible match
- Not a match

Do not treat different product variants as identical.

### Purchase recommendations

Supported outcomes:

- BUY
- WAIT
- AVOID
- INSUFFICIENT EVIDENCE

Every recommendation must include supporting evidence, reasoning and confidence.

Start with deterministic, explainable logic. AI can later assist with explanations but must not invent facts or replace reliable calculations.

## 7. Frontend Requirements

Preserve the existing React application and its layout during backend development.

The approved brand palette:

- Midnight Black: `#090B10`
- Electric Cobalt Blue: `#2855F5`
- Acid Lime: `#C7F536`

Supporting colours:

- Primary text: `#F1F3F8`
- Secondary text: `#929BAE`
- Surface: `#121722`

Do not redesign the interface unless explicitly requested.

## 8. Development Roadmap

Follow this order:

- Phase 0: Architecture handoff and project foundation.
- Phase 1: Backend contracts and sample data.
- Phase 2: Product matching engine.
- Phase 3: Shopping intelligence engine.
- Phase 4: Live API integration.
- Phase 5: Frontend integration.
- Phase 6: Reliability, testing and release.

Complete and test each phase before proceeding.

## 9. Development Rules for Codex

- Understand the existing codebase before editing.
- Never overwrite working code without inspecting it.
- Do not modify unrelated files.
- Preserve the current frontend during backend implementation.
- Provide complete, working implementations.
- Avoid unnecessary dependencies.
- Keep code modular and maintainable.
- Explain significant architectural changes before implementing them.
- Do not silently change agreed requirements.
- Run relevant tests after implementation.
- Never commit secrets, `.env` files or private API keys.

## 10. Project's Most Important Principle

CogniX is a shopping intelligence platform, not merely a price comparison application.

Its intelligence must remain independent of its data providers.

If live marketplace data becomes unavailable, the application must still support development, testing and sample-data demonstrations.

**All implementation decisions must support this vision.**