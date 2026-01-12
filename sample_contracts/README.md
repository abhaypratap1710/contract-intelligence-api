# Sample Contracts

This directory contains synthetically generated sample contracts for testing the Contract Intelligence API.

## Available Contracts

### 1. sample_nda.pdf
**Non-Disclosure Agreement**

- **Parties**: TechCorp Inc. & InnovateLabs LLC
- **Effective Date**: January 15, 2024
- **Term**: 5 years
- **Governing Law**: Delaware
- **Notable Clauses**:
  - ⚠️ Auto-renewal with only 15-day notice (HIGH RISK)
  - Liability cap: $100,000 USD
  - 7-year confidentiality obligation

### 2. sample_msa.pdf
**Master Services Agreement**

- **Parties**: GlobalSoft Solutions Inc. & Enterprise Systems Corp.
- **Effective Date**: February 1, 2024
- **Term**: 2 years
- **Governing Law**: New York
- **Notable Clauses**:
  - Auto-renewal with 90-day notice
  - Work-for-hire IP assignment
  - Liability cap: 12 months of fees
  - Arbitration for disputes

### 3. sample_saas.pdf
**Software as a Service Agreement**

- **Parties**: CloudApps Inc. & Business Solutions Ltd.
- **Effective Date**: March 10, 2024
- **Term**: 12 months
- **Governing Law**: California
- **Notable Clauses**:
  - ⚠️ Auto-renewal with 60-day notice
  - ⚠️ UNLIMITED liability for data breaches (CRITICAL RISK)
  - Price increase rights with 30-day notice
  - 99.5% uptime SLA
  - Indefinite confidentiality obligation

## Generation

These PDFs are generated using the script:
```bash
python3 scripts/generate_sample_contracts.py
```

## Legal Notice

**These are synthetic, demonstration contracts only.**

- Not real agreements
- Not legal advice
- Do not use in production
- For testing purposes only

## Sources

These contracts are based on common public contract templates but have been significantly modified and simplified for demonstration purposes. They contain fictional parties and terms.

## Risk Indicators

The contracts intentionally contain various risk indicators to demonstrate the API's auditing capabilities:

| Risk Type | NDA | MSA | SaaS |
|-----------|-----|-----|------|
| Auto-renewal (short notice) | ✅ Critical (15d) | ⚠️ Medium (90d) | ⚠️ Medium (60d) |
| Unlimited liability | ❌ | ❌ | ✅ Critical |
| Broad indemnity | ✅ | ✅ | ✅ |
| Perpetual confidentiality | ❌ | ❌ | ✅ |
| Price increase rights | ❌ | ⚠️ Limited | ✅ Unrestricted |

## Using Your Own Contracts

To test with your own contracts:

```bash
# Upload via API
curl -X POST http://localhost:8000/ingest \
  -F "files=@/path/to/your/contract.pdf"

# Or use the Swagger UI
# http://localhost:8000/docs
```

---

**Generated contracts are for demonstration purposes only.**
