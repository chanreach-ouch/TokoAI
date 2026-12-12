# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Cambodian social-commerce shop owners and their chat/fulfillment staff who sell through direct messages and want faster, accurate bilingual customer replies without losing control of pricing, stock, or payment verification. Curious prospective merchants and reviewers also visit the public front page (`/`) before entering `/register`, `/login`, or `/dashboard`.

## Product Purpose
TokoAI is an AI sales assistant and merchant workspace built for Cambodian social commerce. It answers buyer questions in natural spoken Khmer, Romanized Khmer (Khmeringlish), and English using the merchant's own saved product catalog and store FAQs, prepares order-specific Bakong KHQR payloads, tracks manual fulfillment and COD attestations, and lets staff pause AI automation per conversation at any moment for human takeover.

## Positioning
Unlike generic chatbots that hallucinate prices or reply in stiff machine-translated Khmer, TokoAI pairs natural spoken Khmer comprehension with deterministic backend verification for catalog pricing, inventory stock, tenant isolation, and human takeover controls.

## Operating Context
- Bilingual English (`EN`) and Khmer (`ខ្មែរ`) interface using Inter and Kantumruy Pro with generous line-height for Khmer diacritics and subscript consonants.
- One shop per owner policy; role-based access separating Shop Owner controls from Staff Agent chat handling.
- Currently running as a local/development preview: live messaging provider sends, live bank payment verification, and live carrier API booking remain disabled pending verified provider contracts and production infrastructure.

## Capabilities and Constraints
- Implemented locally: catalog search and variant/stock tracking, FAQ rules, spoken Khmer & Romanized Khmer catalog assistant, conversation inbox with 1-tap human takeover, EMVCo KHQR payload generation with CRC-16 checksum, manual fulfillment & owner-only COD receipt attestation, and merchant reporting.
- Hard truthfulness constraints: never invent live revenue metrics, customer counts, testimonials, certified response-time SLAs, or live pricing tiers; never claim live messaging, bank auto-verification, or carrier booking are active; never imply a generated QR or screenshot proves bank settlement.
- Spoken Khmer guardrail: avoid stiff translated transitions (`ជាដំបូង`, `សរុបមក`, `ទោះជាយ៉ាងណាក៏ដោយ`).

## Brand Commitments
- Name: **TokoAI**
- Public front page direction requested by owner: ultra-clean, calm, human-crafted Google-style clarity (`#FFFFFF` / `#F8F9FA` pure light surfaces, crisp typography, generous whitespace, zero "AI-generated" neon/aurora/sparkles/badge-soup clutter) so every visitor understands the product in seconds.

## Evidence on Hand
- Real Next.js 16 + React 19 application in `frontend/` and FastAPI + PostgreSQL/pgvector backend in `app/`.
- Verified local interactive workflows and sample Khmer catalog conversations; no live external merchant testimonials or certified production SLA benchmarks yet (must not be fabricated).

## Product Principles
1. **Clarity over hype:** Explain what TokoAI actually does in plain words; let a realistic interactive walkthrough prove value.
2. **Truthful boundaries:** Clearly distinguish interactive previews and local capabilities from not-yet-enabled live integrations without turning the hero into a wall of legal warnings.
3. **Human control always wins:** Make 1-tap human takeover and deterministic catalog/payment checks obvious and reassuring.
4. **Bilingual dignity:** Treat Khmer and English as equal first-class languages with proper typography and natural phrasing.

## Accessibility & Inclusion
- WCAG AA contrast (`>=4.5:1` body text, `>=3:1` large display text), visible keyboard focus states, `>=44px` interactive touch targets, full support for `prefers-reduced-motion`, and clean responsive layout down to 360px mobile screens.
