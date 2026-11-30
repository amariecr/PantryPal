# PantryPal 🥑

**Organize. Plan. Waste Less.**

PantryPal is a cloud-based food inventory and grocery management web application that helps individuals and households organize their kitchen inventory, track expiration dates, identify low-stock items, and plan grocery shopping. It connects inventory management and grocery planning in one centralized application.

## Live Application

- **Live website:** [PantryPal on Render](https://pantrypal-3539.onrender.com/)
- **Source code:** [GitHub repository](https://github.com/amariecr/PantryPal)

Create an account to start managing your own inventory. The hosted application may take a moment to load if the service has been inactive.

## Features

- **User authentication:** Register, log in, log out, and maintain a private inventory with hashed passwords and session-based authentication.
- **Food inventory management:** Add, view, edit, and delete food records, including quantities, units, categories, storage locations, and optional purchase and expiration dates.
- **Search and filtering:** Find food by name, category, storage location, or inventory status.
- **Expiration tracking:** Identify expired items and items expiring within three days (including today).
- **Low-stock detection:** Identify inventory records with quantities below their configured minimum.
- **Personalized dashboard:** View inventory totals, expiration alerts, low-stock items, and pending grocery counts.
- **Grocery shopping list:** Add groceries manually, generate entries from low-stock inventory, mark items as purchased or pending, delete entries, and clear purchased items.
- **Responsive interface:** Access the application on desktop and mobile browsers.

## Technology Stack

| Component | Technology |
| --- | --- |
| Frontend | HTML, CSS, JavaScript, Jinja2 |
| Backend | Python, Flask, Flask Blueprints |
| Database access | Flask-SQLAlchemy / SQLAlchemy |
| Local database | SQLite |
| Cloud database | PostgreSQL, Psycopg |
| Authentication and security | Flask-Login, Werkzeug password hashing, Flask-WTF CSRF protection, Flask-Limiter |
| Testing | Pytest |
| Production server | Gunicorn |
| Containerization | Docker |
| Cloud hosting | Render |
| Version control | Git and GitHub |

## Software Architecture

PantryPal follows a three-layer architecture. The presentation layer handles the user interface, the application layer processes requests and business rules, and the data layer manages persistent records.

```mermaid
flowchart TD
    U[User / Web Browser] --> P[Presentation Layer: HTML, CSS, JavaScript, Jinja2]
    P --> A[Application Layer: Flask]
    A --> B[Authentication, Dashboard, Inventory, Shopping Blueprints]
    B --> L[Business Logic: utils.py]
    B --> D[Data Layer: SQLAlchemy Models]
    D --> S[(SQLite - Local Development)]
    D --> R[(PostgreSQL - Render Deployment)]
```

The Flask application uses modular Blueprints to separate authentication, dashboard, inventory, and shopping list functionality. Database queries for private records are scoped to the authenticated user.

## Project Structure

```text
PantryPal/
├── app.py                  # Application factory and extension initialization
├── config.py               # Environment and database configuration
├── models.py               # SQLAlchemy database models
├── utils.py                # Inventory and expiration calculations
├── routes/
│   ├── __init__.py
│   ├── auth.py             # Registration, login, logout
│   ├── dashboard.py        # Dashboard statistics
│   ├── inventory.py        # Inventory CRUD, search and filters
│   └── shopping.py         # Grocery shopping list operations
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   ├── dashboard.html
│   ├── inventory.html
│   ├── add_food.html
│   ├── edit_food.html
│   └── shopping_list.html
├── static/
│   ├── css/style.css
│   └── js/script.js
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_inventory.py
│   ├── test_shopping.py
│   └── test_utils.py
├── test_database.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

The tree highlights active application components. Unused reporting scaffolding may also be present in the repository.

## Database Design

| Table | Purpose |
| --- | --- |
| `users` | Stores registered accounts and password hashes. |
| `food_items` | Stores each user's food inventory and stock thresholds. |
| `shopping_list_items` | Stores manual and inventory-linked grocery entries and purchase status. |
| `inventory_history` | Reserved for future consumption, disposal, and restocking history features. |

Each user can own multiple food and shopping list records. Automatically generated grocery entries can optionally reference a food inventory record.

## Local Installation

### Prerequisites

- Python 3.12 recommended
- Git
- Docker Desktop (only required for containerized execution)

### 1. Clone the repository

```bash
git clone https://github.com/amariecr/PantryPal.git
cd PantryPal
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Generate a secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Create a file named `.env` in the project root:

```dotenv
SECRET_KEY=replace_with_your_generated_secret_key
DATABASE_URL=sqlite:///pantrypal.db
APP_ENV=development
```

Replace the placeholder with your generated key. Never commit `.env`, real secret keys, or database credentials to GitHub.

### 5. Start the application

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). The SQLite database and its tables are initialized automatically on startup. Register a new account to begin using PantryPal.

## How to Use PantryPal

1. Register an account and log in.
2. Navigate to **Inventory → Add Food**.
3. Enter the food name, category, quantity, unit, minimum quantity, storage location, and optional dates.
4. Use the inventory page to search, filter, edit, or delete records.
5. Visit the dashboard to review expiration and low-stock alerts.
6. Open **Shopping List** and select **Generate from Low Stock**, or add grocery items manually.
7. Mark groceries as purchased during shopping and update inventory quantities manually afterward.

For example, if four eggs are available and the minimum quantity is six, PantryPal recommends purchasing two eggs.

## Automated Testing

Run the complete test suite from the project root with the virtual environment activated:

```bash
python -m pytest -v
```

### Final project test results

| Test category | Passed | Failed |
| --- | ---: | ---: |
| Database | 1 | 0 |
| Authentication | 18 | 0 |
| Inventory management | 20 | 0 |
| Utility functions | 12 | 0 |
| Shopping list | 18 | 0 |
| **Total** | **69** | **0** |

**Reported pass rate: 100% (69/69).**

Tests cover CRUD operations, password verification, input validation, authentication, user isolation, CSRF rejection, expiration boundaries, low-stock calculations, and grocery list operations. The automated suite uses temporary SQLite databases, so test records do not populate the normal application database. These results describe the reported local test run, not an independent verification of the hosted PostgreSQL service.

## Running with Docker

Start Docker Desktop (or a compatible Docker engine). From the project root, build the image:

```bash
docker build -t pantrypal:latest .
```

Run the container using the development `.env` file:

```bash
docker run --rm --name pantrypal-container -p 8000:8000 --env-file .env pantrypal:latest
```

Visit [http://localhost:8000](http://localhost:8000). The health endpoint is available at [http://localhost:8000/health](http://localhost:8000/health).

To stop the container, use another terminal:

```bash
docker stop pantrypal-container
```

The local container uses a separate SQLite database; its data is temporary unless persistent storage is configured. The production deployment uses PostgreSQL instead.

## Cloud Deployment

PantryPal is configured for deployment as a Docker web service on Render, with a separate PostgreSQL database.

1. Create a Render PostgreSQL database.
2. Create a Render web service connected to this GitHub repository.
3. Select the Docker runtime, the `main` branch, and the same region as the database.
4. Configure the following environment variables in Render:

   | Variable | Value |
   | --- | --- |
   | `APP_ENV` | `production` |
   | `SECRET_KEY` | A secure, independently generated secret key |
   | `DATABASE_URL` | The Render PostgreSQL internal connection URL |

5. Set the health check path to `/health` and deploy.

The Dockerfile starts Gunicorn using the hosting platform's assigned port. SQLAlchemy initializes the database tables at application startup. PostgreSQL credentials must remain private.

If deployment reports `ModuleNotFoundError: No module named 'psycopg'`, ensure `psycopg[binary]` is installed and the resulting dependencies are included in `requirements.txt`, then rebuild and redeploy.

## Security and Project Limitations

- Passwords are hashed rather than stored as plain text.
- Protected routes require authentication, and record-level ownership checks restrict access to private data.
- State-changing forms use CSRF tokens and production cookies are configured for HTTPS.
- Login and registration rate limits use in-memory storage for this academic project.
- Expiration statuses are reminders based on user-entered dates, not food safety determinations.
- Marking groceries as purchased does not automatically increase inventory quantities.
- Reporting, consumption history, barcode scanning, recipe recommendations, email verification, and password recovery are outside the current project scope.

## Future Improvements

Potential enhancements include food waste reports, automatic inventory restocking after purchases, barcode scanning, recipe suggestions based on available ingredients, expiration notifications, and shared household inventories.

## Author

**Amarie Crawford**  
Winston-Salem State University  
CSC 4350 — Software Engineering

PantryPal was developed as an individual academic software engineering project demonstrating product definition, software architecture, implementation, automated testing, version control, containerization, and cloud deployment.
