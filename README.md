# Multimodal Product Listing Generator

An AI-assisted product catalogue workflow that converts product images
and seller-provided specifications into structured, SEO-ready product
listings. The application uses Claude Vision through a FastAPI backend
and a React + Vite frontend.

## Project highlights

-   **Image understanding:** analyse JPEG, PNG, and WEBP product images
    alongside seller-provided specifications.
-   **Brand-voice listing generation:** generate product titles,
    descriptions, feature bullets, and SEO keywords.
-   **Structured catalogue attributes:** extract catalogue-ready product
    information.
-   **Claim guardrails:** flag potentially restricted or unsupported
    claims for human review.
-   **Batch processing:** submit and process up to 50 product records in
    one batch.
-   **Human review:** inspect generated listings and approve or reject
    review records with comments.
-   **Usage and cost tracking:** record model token usage, request
    counts, and estimated AI costs.
-   **Responsive web interface:** use the workspace across desktop,
    tablet, and mobile layouts.

## Technology stack

  Layer              Technologies
  ------------------ --------------------------------------------
  Frontend           React, Vite, JavaScript, CSS, lucide-react
  Backend            Python, FastAPI, Pydantic
  AI                 Anthropic Claude Vision
  Image validation   Pillow
  Testing            pytest, FastAPI TestClient
  API format         REST, JSON, multipart form uploads

## Architecture

``` text
React + Vite frontend
        |
        | HTTP / multipart form data
        v
FastAPI application
        |
        +--> Image validation and storage
        |
        +--> Claude Vision image analysis
        |
        +--> Product listing generation
        |
        +--> Catalogue attribute extraction
        |
        +--> Claim guardrail validation
        |
        +--> Human review workflow
        |
        +--> Token and estimated-cost tracking
        |
        v
Structured API response
        |
        v
Frontend results, batch status, review and usage views
```

## Main workflow

1.  The seller enters a unique SKU and three product specifications.
2.  The seller selects a product image and brand voice.
3.  The backend validates the image. Supported formats are JPEG, PNG,
    and WEBP, with a maximum image size of 5 MB.
4.  Claude analyses visible product details using the image and supplied
    specifications.
5.  Claude generates a product listing and structured catalogue
    attributes.
6.  The claim guardrail checks the generated content and seller
    specifications for selected restricted or high-risk claims.
7.  A human-review record is created where review is required.
8.  Token usage and estimated cost are recorded and returned with the
    product result.

## Repository layout

``` text
multimodal-product-listing-generator/
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   ├── schemas/
│   │   └── services/
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
├── data/
│   └── uploads/
└── README.md
```

The exact set of modules may vary as the project evolves.

## Run locally on Windows

### Prerequisites

-   Python installed
-   Node.js and npm installed
-   An Anthropic API key with access to the configured Claude model

### 1. Configure the backend

Open the project folder in VS Code and open a normal PowerShell
terminal.

``` powershell
cd backend
```

Create or update the backend `.env` file using the variable names shown
in `backend/.env.example`. Add your Anthropic API key locally. Do not
commit `.env` or share its contents.

Install backend dependencies:

``` powershell
python -m pip install -r requirements.txt
```

Start the API:

``` powershell
python -m uvicorn app.main:app --reload
```

The backend should be available at:

-   API: `http://127.0.0.1:8000`
-   Interactive API documentation: `http://127.0.0.1:8000/docs`

### 2. Start the frontend

Open a second PowerShell terminal:

``` powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite, commonly `http://localhost:5173`.

### 3. Build and preview the frontend

From the `frontend` directory:

``` powershell
npm run build
npm run preview
```

Vite prints the preview URL in the terminal. The production preview in
the recorded verification session was served at
`http://localhost:4173/`.

## API endpoints

The product router is mounted under `/api/v1/products`.

  -----------------------------------------------------------------------
  Method                  Endpoint                Purpose
  ----------------------- ----------------------- -----------------------
  POST                    `/upload`               Process one product
                                                  image and its
                                                  specifications

  POST                    `/batch-upload`         Process a batch of
                                                  1--50 products

  GET                     `/cost-summary`         Retrieve aggregated
                                                  usage and cost
                                                  information

  GET                     `/reviews`              Retrieve all review
                                                  records

  GET                     `/reviews/pending`      Retrieve pending review
                                                  records

  GET                     `/reviews/{sku}`        Retrieve a review
                                                  record by SKU

  PUT                     `/reviews/{sku}`        Submit an approve or
                                                  reject decision and
                                                  reviewer comment
  -----------------------------------------------------------------------

See the FastAPI Swagger UI at `/docs` for request schemas and
interactive endpoint testing.

## Testing and verification

The backend test suite was run from the `backend` directory:

``` powershell
python -m pytest -v
```

**Recorded verification:** 25 tests passed.

The test output included product upload, image validation, batch upload,
continued batch processing after an individual product failure, and a
50-SKU batch test.

**Important test-scope note:** the 50-SKU automated test uses mocked AI
service calls. It verifies the batch processing path without making 50
paid live Claude API requests. A separate frontend batch demonstration
processed two products successfully, with two successful results and
zero failures.

The frontend production build was also run successfully:

``` powershell
npm run build
```

The Vite build reported 2,243 modules transformed and completed
successfully. `npm run preview` then started the production preview
server.

## Important implementation notes

-   The current review and cost-tracking services use in-memory state.
    Their records may reset when the backend process restarts. A
    persistent database would be a suitable next production enhancement.
-   Estimated AI costs depend on the configured model and pricing
    assumptions; they are estimates, not billing statements.
-   Image-based AI analysis cannot independently prove material
    composition, certifications, safety, or performance claims. Seller
    evidence and human review remain important.
-   Keep API credentials in local environment variables. Never commit
    `.env`, API keys, or secrets to GitHub.

## Resume-ready project description

**Multimodal Product Listing Generator \| Python, FastAPI, React, Claude
Vision**

Built an AI-powered product catalogue application that analyses product
images and seller specifications to generate brand-aligned, SEO-ready
listings and structured catalogue attributes. Implemented image
validation, restricted-claim guardrails, human approval workflows, batch
processing for up to 50 SKUs, and token/estimated-cost tracking.
Developed REST APIs with FastAPI and a responsive React frontend;
validated the backend with 25 passing automated tests, including a
mocked 50-SKU batch test.

## Suggested GitHub repository description

AI-powered product catalogue generator using Claude Vision, FastAPI, and
React. Generates SEO-ready listings and structured attributes from
product images, with claim guardrails, human review, batch processing,
and AI usage tracking.
