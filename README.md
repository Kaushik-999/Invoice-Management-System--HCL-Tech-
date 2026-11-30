# Invoice and SLA Dispute Resolver

A full-stack application for reviewing vendor invoices against purchase orders, shipment records, and shared contract rules. Upload an invoice PDF, run validation, inspect discrepancies, and approve the invoice, raise a dispute, or request supporting documents.

## Features

- PDF invoice extraction with a 10 MB upload limit.
- Duplicate detection using file hashes and vendor/invoice-number pairs.
- Matching against purchase order and shipment data.
- Checks for quantity, price, fuel surcharge, additional charges, GST, invoice totals, and delivery SLA credits.
- Separate reporting of confirmed disputes, potential disputes, SLA credits, GST undercharges, and duplicate exposure.
- Dashboard, invoice details, analysis, disputes, and audit logs.
- Optional Gemini explanations, recommendations, and dispute drafts. The rules engine determines amounts and recommended status; AI does not change them or approve invoices.

## Technology

| Layer | Technologies |
| --- | --- |
| Frontend | React, React Router, Tailwind CSS, Axios, Lucide icons, Create React App |
| Backend | Python 3.12+, FastAPI, Pydantic, Uvicorn |
| Storage | MongoDB through PyMongo; uploaded PDFs on the local filesystem |
| Data processing | PyMuPDF, pandas, openpyxl |
| Optional AI | Gemini API through HTTPX |

## Local setup

You need Python 3.12 or later, `uv`, Node.js with npm, and a running MongoDB instance (local or hosted).

### 1. Configure the backend

From the repository root:

```sh
cd backend
uv sync --locked
cp .env.example .env
```

Copy the example only when creating a new `.env`; preserve any existing configuration. Edit `backend/.env` for your environment:

```dotenv
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=invoice_resolver
FRONTEND_URL=http://localhost:3000
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
```

`MONGODB_URI` is required. MongoDB must be reachable before starting the backend, which creates invoice indexes and checks the connection at startup. `FRONTEND_URL` is the browser origin allowed by CORS.

Leave `GEMINI_API_KEY` empty to use validation without AI explanations. If configured, the backend sends selected invoice fields, notes, purchase order/shipment data, and validation results to Gemini. AI request failures do not prevent rule-based analysis. The backend calls Gemini directly; no separate AI server is needed.

### 2. Load reference data

The `backend/app/backend/data/` directory is excluded from Git. Obtain the project dataset separately and place the workbook at:

```text
backend/app/backend/data/Vendor_PO_Shipment_Data.xlsx
```

The company seed script expects the supplied workbook's column names and date formats. Sample invoice PDFs can be placed in `backend/app/backend/data/Invoices/` for manual uploads. The contract seed script defines the shared rules in Python; it does not parse a contract PDF.

Run from `backend/`, with MongoDB available:

```sh
uv run python -m backend.scripts.seed_company
uv run python -m backend.scripts.seed_contract
```

These scripts upsert company records by `case_id` and the shared contract by `contract_id`, so rerunning them updates matching reference records. The seeded exercise rules include an 8% fuel surcharge cap, 18% GST, and a 2% line-haul SLA credit per started 24-hour delay period.

Without matching company data and the shared contract, invoice analysis returns `NEEDS_REVIEW`.

### 3. Start the backend

From `backend/`:

```sh
uv run uvicorn app.main:app --reload --port 8000
```

- API: <http://localhost:8000>
- Swagger UI: <http://localhost:8000/docs>
- Health check: <http://localhost:8000/health>

Keep this terminal running.

### 4. Start the frontend

In a second terminal, from the repository root:

```sh
cd frontend
npm ci
npm start
```

Open <http://localhost:3000>. The demo login is:

```text
Email: admin@gmail.com
Password: admin123
```

The login is implemented in the browser using local storage. The backend currently has no authentication or authorization.

The frontend defaults to `http://localhost:8000` for API requests. To change it, create `frontend/.env` with:

```dotenv
REACT_APP_API_URL=http://localhost:8000
```

Restart the frontend after changing its environment variables. If its browser origin changes, update `FRONTEND_URL` in `backend/.env` and restart the backend too.

## Invoice workflow

1. Sign in and open **Invoices**.
2. Upload an invoice PDF. The backend extracts fields, checks for duplicates, and stores the invoice as `PENDING` or `DUPLICATE`.
3. Open the invoice and select **Analyse Invoice**. Uploading alone does not run the validation checks.
4. Review the findings, financial summary, missing documents, and optional AI explanation.
5. Approve an eligible invoice, raise a dispute, or request review. Review cases require a comment before approval; duplicate invoices cannot be approved.
6. Use the dashboard, disputes page, and audit logs to track results and actions.

Analysis uses `PROCESSING` while running and recommends `APPROVAL_READY`, `NEEDS_REVIEW`, `DISPUTED`, or `DUPLICATE`. Approval sets the status to `APPROVED`.

The extractor reads embedded PDF text using the expected invoice field labels; it does not perform OCR. Image-only scans or invoices with a different layout may fail extraction.

## API endpoints

Use Swagger UI for request and response schemas. Upload requests use multipart form data with a field named `file`.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | Backend welcome message |
| GET | `/health` | Backend and MongoDB health |
| POST | `/invoices/upload` | Upload and extract a PDF invoice |
| GET | `/invoices` | List invoices |
| GET | `/invoices/{invoice_id}` | Get invoice details |
| POST | `/invoices/{invoice_id}/analyze` | Run matching, validation, and optional AI explanation |
| GET | `/invoices/{invoice_id}/analysis` | Retrieve stored analysis |
| POST | `/invoices/{invoice_id}/approve` | Approve an eligible invoice |
| POST | `/invoices/{invoice_id}/dispute` | Record a user-raised dispute |
| POST | `/invoices/{invoice_id}/review` | Request review and supporting documents |
| GET | `/dashboard` | Get summary metrics and recent invoices |
| GET | `/disputes` | List disputed invoices and review cases |
| GET | `/audit-logs` | Get upload and action history |

The approve, dispute, and review endpoints accept `performed_by`, `comment`, and `requested_documents` in a JSON body. The review action uses `requested_documents` to record the documents being requested.

## Project structure

```text
backend/
  .env.example             Backend configuration template
  pyproject.toml           Python dependencies and packaging
  app/
    main.py               Entry point for app.main:app
    backend/
      main.py             FastAPI application and router registration
      configureDB.py      Environment settings
      database.py         MongoDB collections and indexes
      models.py           Pydantic data models
      routes/             Invoice and reporting endpoints
      services/           Extraction, duplicates, matching, validation, AI
      validators/         Individual validation rules
      scripts/            Company and contract seed scripts
      data/               Local reference data (excluded from Git)
      uploads/            Uploaded PDFs (excluded from Git)
frontend/
  public/                 Static assets
  src/
    components/           Shared layout and UI components
    pages/                Login, dashboard, invoices, analysis, disputes, logs
    services/api.js       Axios client and backend URL configuration
```

## Useful commands and troubleshooting

Build the frontend from `frontend/` with `npm run build`; output is written to `frontend/build/`.

- **Backend fails to connect:** confirm MongoDB is running and `MONGODB_URI` is correct. Run backend commands from `backend/` so settings load the intended `.env`.
- **Frontend requests fail:** check that the API is running on port 8000 and that `REACT_APP_API_URL` and `FRONTEND_URL` match your local setup.
- **Invoice routes are missing in Swagger:** start the application with `uv run uvicorn app.main:app --reload --port 8000` from `backend/`, then refresh `/docs`.
- **Analysis needs matching records:** seed the workbook and contract, then check that the vendor name, PO number, and shipment ID match the uploaded invoice.
- **Upload returns 400, 413, or 422:** check that the file is a valid PDF, is no larger than 10 MB, and contains extractable text in the expected invoice format.
- **AI is unavailable:** configure `GEMINI_API_KEY` to enable it. Validation remains available without AI.
