# FileSure CIN Checker

A clean, responsive, production-ready web application for validating and decoding **21-character Indian Corporate Identity Numbers (CIN)** based on the Ministry of Corporate Affairs (MCA) format specification.

Built by **Naga Naresh** for the **FileSure Internship Take-Home Assignment**.

> **Important Disclaimer:** This application performs **format validation only**. A valid result confirms that the CIN follows the expected 21-character MCA structural pattern; it does **not** confirm that a company is actually registered, active, or verified in the official MCA database.

---

## Project Overview

Indian companies registered under the Ministry of Corporate Affairs (MCA) receive a unique 21-character Corporate Identity Number (CIN). Manually reading or verifying these codes is error-prone because each slice of characters represents a different corporate attribute.

**CIN Checker** solves this by:
1. Normalizing user input automatically (trimming whitespace and converting to uppercase).
2. Validating length, allowed characters, regular-expression structure, and every individual component rule.
3. Extracting and displaying all 6 CIN attributes in clean, color-coded dashboard cards.
4. Providing clear, field-level error messages pointing to the exact character position of each mistake.

## Objective

Design and build a complete full-stack Python/Flask application featuring clean separation of backend validation logic (`validator.py`), REST API endpoints (`app.py`), a modern FileSure-inspired purple-and-white web dashboard (`templates/`, `static/`), automated testing (`pytest`), and deployment readiness.

---

## Key Features

- **Exact 21-Character Structural Validation** using regex `^([LU])(\d{5})([A-Z]{2})(\d{4})([A-Z]{3})(\d{6})$`
- **Automatic Uppercase Conversion** and whitespace trimming
- **Live 21-Character Segment Tracker** that highlights all 6 slices as you type
- **Field-Level Component Validation & Extraction:**
  1. **Listing Status** (Pos `1`): `L` (Listed) or `U` (Unlisted)
  2. **Industry Code** (Pos `2–6`): 5-digit NIC code (rejects placeholder `00000`)
  3. **State Code** (Pos `7–8`): Official MCA State/UT ROC jurisdiction codes (including legacy transitions such as `OR`/`OD`, `TG`/`TS`, `UR`/`UT`)
  4. **Incorporation Year** (Pos `9–12`): 4-digit year from `1850` through the current calendar year
  5. **Company Type** (Pos `13–15`): Official MCA classification codes (`PTC`, `PLC`, `OPC`, `NPL`, `FTC`, `GOI`, `SGC`, `ULL`, `ULT`, `NDH`)
  6. **Registration Number** (Pos `16–21`): 6-digit ROC sequential number (rejects `000000`)
- **Action Controls:** Validate CIN (with loading spinner), Example CIN (cycles curated format examples), Clear input, and Copy Result report
- **Quick-Load Example Chips** and tabbed **MCA Reference Code Dictionaries**
- **Notifications & Keyboard UX:** Toast notifications, `Enter` to validate, `Esc` to clear, accessible ARIA labels, and responsive mobile navigation
- **Security Hardening:** Content Security Policy (zero inline scripts), `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, payload size limit, and environment-based configuration

---

## Technologies Used

- **Backend:** Python 3, Flask 3.1.3, Gunicorn (production WSGI server for Linux hosts)
- **Frontend:** HTML5, CSS3 (custom design system inspired by FileSure purple & white branding), Vanilla ES6+ JavaScript
- **Testing:** Pytest 9.2.0
- **Deployment Configs:** `Procfile`, `render.yaml`, `runtime.txt`, `.env.example`

---

## Project Structure

```text
CIN-Checker/
├── app.py                   # Flask app factory, routes, REST API & security headers
├── validator.py             # Reusable CIN validation & component extraction module
├── requirements.txt         # Python dependencies
├── Procfile                 # Production start command (Gunicorn)
├── render.yaml              # Render.com Blueprint deployment configuration
├── runtime.txt              # Target Python runtime for hosting platforms
├── .env.example             # Sample environment variables (no secrets)
├── .gitignore               # Excludes venvs, caches, .env, IDE/OS files
├── README.md                # Project documentation
├── DEMO_SCRIPT.md           # 3–5 minute demonstration video script
├── SUBMISSION_CHECKLIST.md  # FileSure final submission checklist
├── templates/
│   └── index.html           # Main dashboard UI template
├── static/
│   ├── style.css            # Responsive purple & white styling
│   └── script.js            # Interactive UI logic & API integration
└── tests/
    └── test_validator.py    # Automated unit & API integration tests (78 tests)
```

---

## Installation & Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/naganaresh53-coder/CINchecker.git
cd CINchecker
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables (optional)

Copy `.env.example` to `.env` if you want to customize `PORT`, `SECRET_KEY`, or `FLASK_DEBUG`. Never commit `.env`.

### 5. Start the application

```bash
python app.py
```

Open your browser at: **http://127.0.0.1:5000**

> **Windows Note:** `gunicorn` is included in `requirements.txt` for Linux cloud deployment (Render/Railway). On Windows, run locally with `python app.py`.

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Renders the web dashboard |
| `POST` | `/api/validate` | Validates JSON body `{"cin": "..."}` and returns structured JSON |
| `GET` | `/api/examples` | Returns curated format-example CINs |
| `GET` | `/health` | Lightweight health-check endpoint (`{"status": "ok"}`) |

### Example Request

```bash
curl -X POST http://127.0.0.1:5000/api/validate \
  -H "Content-Type: application/json" \
  -d '{"cin": "L01631KA2010PTC096843"}'
```

### Example Response

```json
{
  "valid": true,
  "cin": "L01631KA2010PTC096843",
  "status": "valid_format",
  "format_only": true,
  "message": "Valid CIN format! 'L01631KA2010PTC096843' matches the standard 21-character MCA structure. All 6 components passed format validation.",
  "errors": [],
  "details": {
    "listing_status": { "code": "L", "position": "1", "valid": true, "description": "Listed Company (listed on a recognized Indian stock exchange)" },
    "industry_code": { "code": "01631", "position": "2–6", "valid": true, "description": "5-digit NIC (National Industrial Classification) economic activity code" },
    "state_code": { "code": "KA", "position": "7–8", "valid": true, "description": "Karnataka" },
    "incorporation_year": { "code": "2010", "position": "9–12", "valid": true, "description": "Calendar year of incorporation (2010)" },
    "company_type": { "code": "PTC", "position": "13–15", "valid": true, "description": "Private Limited Company" },
    "registration_number": { "code": "096843", "position": "16–21", "valid": true, "description": "6-digit sequential registration number assigned by the ROC" }
  }
}
```

---

## Automated Testing

Run the full `pytest` suite (78 tests covering normalization, valid CINs, invalid formats, empty input, length checks, special characters, boundary years/numbers, and Flask API endpoints):

```bash
pytest -v
```

---

## Screenshots

Add screenshots of your running application here before final submission:

- `docs/screenshot-home.png` — Desktop dashboard & validator form
- `docs/screenshot-valid.png` — Valid-format CIN result with 6 extracted component cards
- `docs/screenshot-error.png` — Invalid CIN with field-level position errors
- `docs/screenshot-mobile.png` — Responsive mobile view

---

## Deployment Instructions (Render.com)

This repository is pre-configured with `render.yaml`, `Procfile`, `runtime.txt`, and a `/health` endpoint.

1. Push this project to a **public GitHub repository**.
2. Sign in to [Render](https://render.com) and click **New → Web Service** (or **Blueprint** to auto-read `render.yaml`).
3. Connect your GitHub repository.
4. Confirm settings:
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60`
   - **Health Check Path:** `/health`
   - **Environment Variables:** `FLASK_DEBUG=false`, `SECRET_KEY=<auto-generated>`
5. Deploy and verify the live URL by testing:
   - Homepage loads cleanly
   - Valid-format example CIN (`L01631KA2010PTC096843`) decodes properly
   - Invalid CIN shows field-level error cards
   - `/health` returns `{"status": "ok"}`

*(Also compatible with Railway, Heroku, or PythonAnywhere using the included `Procfile` and `requirements.txt`.)*

---

## Limitations

- Performs **structural format validation only** — does not connect to MCA live portals or third-party corporate registries.
- Cannot confirm whether a company currently exists, is active/struck off, or matches a specific company name.
- NIC 5-digit industry codes are checked for numeric structure (`00001`–`99999`) rather than cross-checked against every historical NIC sub-class revision.
- Legacy MCA state codes (`OR`, `TG`, `UR`) are accepted alongside modern codes (`OD`, `TS`, `UT`) for backward compatibility with older CINs.

---

## Developer

- **Name:** Naga Naresh
- **Assignment:** FileSure Internship Take-Home Assignment — CIN Checker
