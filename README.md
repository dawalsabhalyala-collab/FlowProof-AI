# FlowProof AI

**AI Workflow Testing and Reliability Platform**

FlowProof AI is a workflow testing and reliability platform built with Python, FastAPI and SQLite. It helps developers test workflow outputs, detect failures, validate customer registration data and perform regression checks.

> Current status: Working local prototype.

## Features

- **Workflow Testing:** Compare expected and actual workflow outputs.
- **Test History:** Store and review previous workflow test results.
- **Dashboard Statistics:** View total tests, passed tests, failed tests and success rate.
- **Failure Analysis:** Identify differences between expected and actual outputs.
- **Regression Testing:** Compare new workflow output against a previously saved successful baseline.
- **Customer Registration:** Register and store customer information.
- **Email Validation:** Reject invalid email addresses.
- **Phone Validation:** Validate 10-digit Indian mobile numbers starting with 6, 7, 8 or 9.
- **Duplicate Detection:** Identify existing customers using email addresses.
- **Customer Management:** Search, update and delete customer records.

## Technology Stack

- Python
- FastAPI
- SQLite
- Pydantic
- Uvicorn
- HTML, CSS and JavaScript
- Requests (automated testing)

## Project Structure

```text
DFlowProof-AI/
│
├── main.py
├── automated_tests.py
├── flowproof.db
├── README.md
│
├── static/
│   ├── index.html
│   └── index-backup.html
│
└── venv/
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd DFlowProof-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install fastapi uvicorn pydantic requests
```

### 5. Start the application

```bash
python -m uvicorn main:app --reload
```

## Open the Application

Dashboard:

http://127.0.0.1:8000/

API Documentation:

http://127.0.0.1:8000/docs

Health Check:

http://127.0.0.1:8000/health

## Automated Testing

Run:

```bash
python automated_tests.py
```

The current automated test suite checks:

1. Valid customer registration
2. Empty customer name
3. Invalid phone number
4. Invalid email address
5. Duplicate email registration

Latest verified result: **5 passed, 0 failed.**

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/health` | Health check |
| POST | `/register-customer` | Register customer |
| GET | `/customers` | List customers |
| GET | `/customer-stats` | Customer statistics |
| GET | `/search-customers` | Search customers |
| PUT | `/customers/{customer_id}` | Update customer |
| DELETE | `/customers/{customer_id}` | Delete customer |
| POST | `/test-workflow` | Test workflow |
| GET | `/test-history` | View test history |
| GET | `/dashboard-stats` | Dashboard statistics |
| POST | `/analyze-failure` | Analyze output differences |
| POST | `/regression-test` | Run regression test |

## How It Works

1. Submit expected and actual workflow outputs.
2. FlowProof AI compares both outputs.
3. The test result is saved in SQLite.
4. Failure analysis identifies output differences.
5. Regression testing checks new results against saved successful baselines.
6. Dashboard displays test statistics and history.

## Important Limitations

- This is currently a local prototype.
- Failure analysis uses comparison logic and predefined suggestions, not a trained AI model.
- Regression testing compares supplied outputs; it does not independently execute external n8n workflows.
- Production deployment requires additional security, authentication, access control and testing.

## Future Improvements

- Real AI-powered failure diagnosis.
- Direct n8n integration.
- User authentication and role management.
- Advanced workflow monitoring.
- Better reporting and analytics.
- Cloud deployment.

## Author

**FlowProof AI — Independent Developer Project**

Built as a learning and development project using free and open-source technologies.