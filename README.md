# Multimodal Product Listing Generator

An AI-powered product catalogue application that transforms product images and seller-provided specifications into structured, brand-aligned, SEO-ready product listings.

Built using **Python, FastAPI, React, Vite, and Anthropic Claude Vision**, the application combines multimodal image understanding, catalogue attribute extraction, claim validation, human review, batch processing, and AI usage tracking in one responsive workspace.

## Project Highlights

- **Multimodal image analysis:** Analyse JPEG, PNG, and WEBP product images alongside seller-provided specifications.
- **Brand voice generation:** Generate product titles, descriptions, feature bullets, and SEO keywords in the selected brand voice.
- **Catalogue attribute extraction:** Convert product information into structured catalogue-ready attributes.
- **Claim guardrails:** Detect potentially restricted or unsupported claims and flag listings for human review.
- **Batch processing:** Process up to 50 product records in a single batch.
- **Human review workflow:** Inspect generated listings and approve or reject review records with comments.
- **AI usage and cost tracking:** Track model token usage, API requests, and estimated AI costs.
- **Responsive interface:** Access the application through desktop, tablet, and mobile layouts.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS, lucide-react |
| Backend | Python, FastAPI, Pydantic |
| AI | Anthropic Claude Vision |
| Image validation | Pillow |
| Testing | pytest, FastAPI TestClient |
| API | REST, JSON, multipart form uploads |

## System Architecture

```text
React + Vite Frontend
        |
        | HTTP / Multipart Form Data
        v
FastAPI Backend
        |
        +--> Image Validation
        |
        +--> Claude Vision Image Analysis
        |
        +--> Product Listing Generation
        |
        +--> Catalogue Attribute Extraction
        |
        +--> Claim Guardrail Validation
        |
        +--> Human Review Workflow
        |
        +--> Token and Cost Tracking
        |
        v
Structured API Response
        |
        v
Frontend Results, Batch Status,
Review and Usage Views
```

## Application Workflow

1. The seller enters a unique SKU and three product specifications.
2. The seller selects a product image and brand voice.
3. The backend validates the uploaded image.
4. Claude analyses the visible product details using the image and seller-provided specifications.
5. The AI generates a product listing and structured catalogue attributes.
6. The claim guardrail checks the generated content and seller specifications for selected restricted or high-risk claims.
7. A human-review record is created when review is required.
8. Token usage and estimated AI costs are recorded and returned with the product result.

**Image validation limits**
- Supported formats: JPEG, PNG, WEBP.
- Maximum image size: 5 MB.

## Repository Structure

```text
multimodal-product-listing-generator/
│
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   ├── schemas/
│   │   └── services/
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── data/
│   └── uploads/
│
├── scripts/
├── .env.example
├── .gitignore
└── README.md
```

## Local Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Anthropic API key with access to the configured Claude model
- Visual Studio Code (recommended)

### 1. Clone the repository

```powershell
git clone https://github.com/AyyappanaiduRudra212/multimodal-product-listing-generator.git
cd multimodal-product-listing-generator
```

### 2. Configure the backend

Create a local `.env` file inside the `backend` directory, using the variable names and configuration in the root `.env.example`.

Add your Anthropic API key locally. Never commit `.env` or share its contents.

Install the backend dependencies:

```powershell
cd backend
python -m pip install -r requirements.txt
```

Start the FastAPI server:

```powershell
python -m uvicorn app.main:app --reload
```

Backend URLs:

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs

### 3. Start the frontend

Open a second PowerShell terminal from the project root:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite, commonly:

http://localhost:5173

### 4. Build and preview the frontend

From the `frontend` directory:

```powershell
npm run build
npm run preview
```

Vite displays the production preview URL in the terminal.

## API Documentation

The product API router is mounted under:

`/api/v1/products`

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/upload` | Process one product image and its specifications |
| POST | `/batch-upload` | Process a batch of 1–50 products |
| GET | `/cost-summary` | Retrieve aggregated usage and cost information |
| GET | `/reviews` | Retrieve all review records |
| GET | `/reviews/pending` | Retrieve pending review records |
| GET | `/reviews/{sku}` | Retrieve a review record by SKU |
| PUT | `/reviews/{sku}` | Submit an approval or rejection decision with a reviewer comment |

For request schemas and interactive endpoint testing, open the FastAPI Swagger documentation at `/docs`.

## Testing and Verification

Run the backend test suite from the `backend` directory:

```powershell
python -m pytest -v
```

**Recorded backend verification: 25 tests passed.**

The automated tests covered:

- Product upload.
- Image validation.
- Batch upload.
- Continued batch processing after an individual product failure.
- A 50-SKU batch processing test.

**50-SKU test scope:** The automated 50-SKU test uses mocked AI service calls. It verifies the batch processing workflow without making 50 paid live Claude API requests.

A separate frontend batch demonstration processed two products successfully, returning two successful results and zero failures.

The frontend production build was also verified:

```powershell
npm run build
```

The recorded Vite build transformed 2,243 modules and completed successfully. The production preview server was also started using `npm run preview`.

## Implementation Notes and Limitations

- **In-memory state:** The current human-review and cost-tracking services use in-memory state. Their records may reset when the backend process restarts. Persistent database storage is a suitable future enhancement.
- **Estimated costs:** AI costs depend on the configured model and pricing assumptions. They are estimates, not billing statements.
- **Claim validation:** Image-based AI analysis cannot independently prove material composition, certifications, safety, or performance claims. Seller evidence and human review remain important.
- **API security:** Keep credentials in local environment variables. Never commit `.env`, API keys, or other secrets to GitHub.

## Resume-Ready Project Description

**Multimodal Product Listing Generator | Python, FastAPI, React, Claude Vision**

Developed an AI-powered product catalogue application that analyses product images and seller specifications to generate brand-aligned, SEO-ready product listings and structured catalogue attributes. Implemented image validation, restricted-claim guardrails, human approval workflows, batch processing for up to 50 SKUs, and AI token and estimated-cost tracking. Built REST APIs using FastAPI and a responsive React frontend. Validated backend functionality with 25 passing automated tests, including a mocked 50-SKU batch test.

## GitHub Repository Description

AI-powered product catalogue generator using Claude Vision, FastAPI, and React. Generates SEO-ready listings and structured attributes from product images, with claim guardrails, human review, batch processing, and AI usage tracking.