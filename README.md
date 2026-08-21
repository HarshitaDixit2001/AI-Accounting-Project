# 📊 AI Accounting Project

A .NET backend prototype for an **AI-assisted Chartered Accountant (CA) tool** that automatically classifies business transactions into accounting ledgers, generates journal entries, and produces core financial statements — with built-in review flags to route uncertain transactions to a human accountant.

## Overview

This project simulates the day-to-day work of a junior accountant: given a company's raw bank/transaction feed, it classifies each transaction into the correct ledger account, builds double-entry journal entries, and rolls everything up into a Balance Sheet, Income Statement, and Cash Flow Statement — while flagging anything it isn't confident about for CA review.

## Architecture

Built as an **ASP.NET Core 9 Web API** (minimal API style) with two core singleton services:

- **`AccountingAssistantAgent`** — classifies transactions, generates journal entries, and produces a CA review summary
- **`FinancialStatementAgent`** — aggregates classified transactions into a Balance Sheet, Income Statement, and Cash Flow Statement

## How It Works

### 1. Transaction Classification
Each transaction's description and counterparty are matched against a **rule-based keyword dictionary** (e.g. `"rent"` → Rent Expense, `"aws"` → Cloud Hosting Expense, `"loan"` → Loan Payable), with each rule carrying a pre-set **confidence score**. The longest matching keyword wins. Transactions that match nothing are routed to a **Suspense Account** with low confidence, pending manual review.

### 2. Review Flagging
Every classified transaction is checked against a set of risk rules:
- Low confidence score (< 0.7)
- Missing invoice/reference number
- High-value transaction (≥ ₹100,000)
- Unmapped ledger ("Other" account type)
- Large cash transactions (≥ ₹20,000)

Based on these flags and confidence, each transaction is assigned a status: **Auto-Approved**, **Needs CA Review**, or **High Risk**.

### 3. Journal Entry Generation
For each classified transaction, a double-entry journal entry (debit/credit lines) is automatically generated based on its account type — e.g. revenue transactions debit Bank/Cash and credit Sales Revenue; expense transactions debit the expense ledger and credit Bank/Cash.

### 4. Financial Statement Generation
Classified transactions feed into `FinancialStatementAgent`, which computes:
- **Balance Sheet** — assets, liabilities, and equity
- **Income Statement** — revenue, COGS, gross profit, operating expenses, net income
- **Cash Flow Statement** — operating, investing, and financing cash flows

### 5. CA Review Summary
A plain-language summary is generated covering how many transactions were auto-approved vs. flagged, and sanity checks like whether the balance sheet actually balances (Assets = Liabilities + Equity) and whether the company shows a net loss.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api` | API info and available endpoints |
| `GET`  | `/api/accounting-assistant/sample` | Sample company transaction dataset |
| `POST` | `/api/accounting-assistant/classify` | Classify a single transaction |
| `POST` | `/api/accounting-assistant/process` | Process a full company transaction set → classifications, journal entries, financial statements, CA review summary |
| `GET`  | `/api/financial-statements/sample` | Sample financial statement request |
| `POST` | `/api/financial-statements` | Generate financial statements from classified transactions |

## Tech Stack

- **.NET 9** / **ASP.NET Core** (Minimal APIs)
- **C# records** for immutable data models
- **OpenAPI** (Swagger-style) for API documentation and testing
- Static frontend hosting support (serves a `frontend/` folder alongside the API)

## Project Structure

```
backend-dotnet/AccountingAPI/
├── Services/
│   ├── AccountingAssistantAgent.cs      # Transaction classification, journal entries, CA review logic
│   ├── FinancialStatementAgent.cs       # Balance sheet / income statement / cash flow generation
│   └── FinancialStatementModels.cs      # Data models (transactions, journal entries, statements)
├── Program.cs                           # API startup, routing, DI configuration
├── AccountingAPI.csproj                 # Project file
└── appsettings.json                     # Configuration (excluded from version control)
```

## Running Locally

```bash
cd backend-dotnet/AccountingAPI
dotnet run
```

The API will start (check console output for the port) with OpenAPI docs available at `/openapi` in development mode. Try the sample endpoints first:

```bash
curl http://localhost:<port>/api/accounting-assistant/sample
```

## Key Concepts Demonstrated

- RESTful API design with ASP.NET Core Minimal APIs
- Dependency injection (singleton services)
- Rule-based transaction classification with confidence scoring
- Double-entry bookkeeping logic (automated journal entries)
- Financial statement generation from raw transaction data
- Risk/review flagging for human-in-the-loop workflows
- Strongly-typed domain modeling using C# records

## Future Improvements

- Replace the keyword-matching classifier with an actual ML/LLM-based classifier (e.g. embeddings + similarity, or a fine-tuned/prompted LLM) for more robust transaction categorization
- Add persistent storage (currently stateless/in-memory per request)
- Add authentication and multi-tenant company support
- Add unit tests for classification rules and financial statement calculations
- Expand GST/TDS handling with India-specific tax compliance logic

## Security Note

`appsettings.json` and `appsettings.Development.json` are excluded from version control as they may contain environment-specific configuration. Build output (`bin/`, `obj/`) and IDE files (`.vs/`) are also excluded — see `.gitignore`.
