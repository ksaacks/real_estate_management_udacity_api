
# Real Estate Management API (Udacity Capstone)

This is the final capstone project for the Udacity Full-Stack Web Developer Nanodegree. While practicing the various skills learnt throughout this course, it aims to outline the basic relationship between landlord, property (real estate), tenant and lease agreement. Authorised users are able to call GET, POST, PATCH and DELETE methods on each available resource, ensuring data integrity and appropriate error handling.

All backend code follows [PEP8 style guidelines](https://www.python.org/dev/peps/pep-0008/).

---

## Getting Started

### Prerequisites and Installation
Ensure you have Python3, pip and PostgreSQL installed locally.

1. **Clone the repository and create a virtual environment:**
   ```bash
   git clone https://github.com/ksaacks/real_estate_management_udacity_api.git
   cd real_estate_management_udacity_api
   python -m venv remvenv
   source remvenv/bin/activate  # On Windows Git Bash (use remvenv\Scripts\activate on CMD)
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create the local PostgreSQL databases:**
   ```bash
   createdb -U postgres rem_db
   createdb -U postgres rem_db_test
   ```

4. **Configure your `.env` file** in the project root:
   ```env
   SQLALCHEMY_DATABASE_URI=postgresql://postgres@localhost:5432/rem_db
   TEST_DATABASE_URL=postgresql://postgres@localhost:5432/rem_db_test
   AUTH0_DOMAIN=fsndks.us.auth0.com
   ALGORITHMS=RS256
   API_AUDIENCE=REM_Udacity_api
   MANAGER_TOKEN=<your_manager_jwt_token>
   AGENT_TOKEN=<your_agent_jwt_token>
   ```

5. **Run database migrations and start the server:**
   ```bash
   flask db upgrade
   flask run
   ```
   By default, the API runs at `http://127.0.0.1:5000/`.

---

## Authentication & Role-Based Access Control (RBAC)

All endpoints require a valid Auth0 Bearer JWT in the `Authorization` header:
```http
Authorization: Bearer <YOUR_JWT_TOKEN>
```

| Role | Description | Permissions |
| :--- | :--- | :--- |
| **Manager** | Full administrative control over all resources | `get:landlords`, `get:landlord`, `post:landlord`, `patch:landlord`, `delete:landlord`, `get:properties`, `get:property`, `post:property`, `patch:property`, `delete:property`, `get:tenants`, `get:tenant`, `post:tenant`, `patch:tenant`, `delete:tenant`, `get:leases`, `get:lease`, `post:lease`, `patch:lease`, `delete:lease` |
| **Agent** | Read-only access across all resources | `get:landlords`, `get:landlord`, `get:properties`, `get:property`, `get:tenants`, `get:tenant`, `get:leases`, `get:lease` |

> **Note:** Auth0 tokens expire after a set period (typically 24 hours). If requests return `401 Unauthorized` (`token_expired`), generate fresh tokens in Auth0 and update your `.env` file.

### Generating Fresh Auth0 Tokens
1. Open the Auth0 login URL below in your browser (uses `prompt=login` so you can sign in as either the **Manager** or **Agent** user):
   ```text
   https://fsndks.us.auth0.com/authorize?audience=REM_Udacity_api&response_type=token&client_id=cdzaqsLOsqREILztQRQEMIF2WrhEvDKI&redirect_uri=https://real-estate-management-udacity-api.onrender.com&prompt=login
   ```
2. Sign in with the desired role credentials. After redirecting to the Render URL (which returns a `404` because `/` is not a defined API route), copy the JWT value after `#access_token=` in your browser's address bar.

---

## Running Tests

Ensure PostgreSQL is running, `rem_db_test` is created, and fresh `MANAGER_TOKEN` and `AGENT_TOKEN` values are set in `setup.sh` (or `.env`). Tables are automatically dropped, recreated, and seeded before each test.

```bash
source setup.sh
python test_app.py
```

*(For verbose output showing each test description:)*
```bash
python -m unittest -v test_app.py
```

---

## Postman Collection
A pre-configured Postman collection (`REM_Udacity.postman_collection.json`) is included in the root directory for manual endpoint and RBAC testing.

1. Open Postman and click **Import** → select `REM_Udacity.postman_collection.json`.
2. Open the collection's **Variables** tab and set:
   - `BASE_URL`: `http://127.0.0.1:5000` (or your deployed API URL)
   - `MANAGER_TOKEN`: `<your_manager_jwt_token>`
   - `AGENT_TOKEN`: `<your_agent_jwt_token>`
3. Ensure your Flask server is running (`flask run`), then execute requests across `/landlords`, `/properties`, `/tenants`, and `/leases`.

---

## API Reference

### Base URL
- **Production (Render):** `https://real-estate-management-udacity-api.onrender.com`
- **Local Development:** `http://127.0.0.1:5000`


### Error Handling
Errors are returned as JSON objects in the following format:
```json
{
    "success": false,
    "error": 400,
    "message": "bad request"
}
```

In addition to returning errors when authorisation fails, the API will return five error types when requests fail:
- 400: Bad Request
- 404: Resource Not Found
- 409: Duplicate Resource Exists
- 422: Unprocessable Request
- 500: Unexpected Server Error

---

### Endpoints

#### `GET /landlords`
- **Permission:** `get:landlords`
- **General:** Returns a list of all landlord objects, success value, and total count.
- **Sample:** `curl -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/landlords`
```json
{
    "landlords": [
        {
            "id": 12,
            "name": "Jack Sparrow"
        }
    ],
    "success": true,
    "total_landlords": 1
}
```

#### `GET /landlords/{landlord_id}`
- **Permission:** `get:landlord`
- **General:** Returns a specific landlord object for the given ID.
- **Sample:** `curl -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/landlords/12`
```json
{
    "landlord": {
        "id": 12,
        "name": "Jack Sparrow"
    },
    "success": true
}
```

#### `POST /landlords`
- **Permission:** `post:landlord`
- **General:** Creates a new landlord using the submitted `name`.
- **Sample:** `curl -X POST -H "Authorization: Bearer $MANAGER_TOKEN" -H "Content-Type: application/json" -d '{"name": "Jack Sparrow"}' http://127.0.0.1:5000/landlords`
```json
{
    "landlord": {
        "id": 12,
        "name": "Jack Sparrow"
    },
    "success": true
}
```

#### `PATCH /landlords/{landlord_id}`
- **Permission:** `patch:landlord`
- **General:** Updates an existing landlord's `name`.
- **Sample:** `curl -X PATCH -H "Authorization: Bearer $MANAGER_TOKEN" -H "Content-Type: application/json" -d '{"name": "Captain Jack Sparrow"}' http://127.0.0.1:5000/landlords/12`
```json
{
    "landlord": {
        "id": 12,
        "name": "Captain Jack Sparrow"
    },
    "success": true
}
```

#### `DELETE /landlords/{landlord_id}`
- **Permission:** `delete:landlord`
- **General:** Deletes a landlord by ID (returns `422` if still linked to properties).
- **Sample:** `curl -X DELETE -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/landlords/12`
```json
{
    "deleted": 12,
    "landlord_removed": {
        "id": 12,
        "name": "Captain Jack Sparrow"
    },
    "success": true
}
```

---

#### `GET /properties`
- **Permission:** `get:properties`
- **General:** Returns a list of all property objects, success value, and total count.
- **Sample:** `curl -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/properties`
```json
{
    "properties": [
        {
            "address": "7 Seas, Caribbean",
            "id": 11,
            "landlord_id": 12,
            "name": "Black Pearl"
        }
    ],
    "success": true,
    "total_properties": 1
}
```

#### `GET /properties/{property_id}`
- **Permission:** `get:property`
- **General:** Returns a specific property object for the given ID.
- **Sample:** `curl -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/properties/11`
```json
{
    "property": {
        "address": "7 Seas, Caribbean",
        "id": 11,
        "landlord_id": 12,
        "name": "Black Pearl"
    },
    "success": true
}
```

#### `POST /properties`
- **Permission:** `post:property`
- **General:** Creates a new property using `name`, `address`, and `landlord_id`.
- **Sample:** `curl -X POST -H "Authorization: Bearer $MANAGER_TOKEN" -H "Content-Type: application/json" -d '{"name": "Black Pearl", "address": "7 Seas, Caribbean", "landlord_id": 12}' http://127.0.0.1:5000/properties`
```json
{
    "property": {
        "address": "7 Seas, Caribbean",
        "id": 11,
        "landlord_id": 12,
        "name": "Black Pearl"
    },
    "success": true
}
```

#### `PATCH /properties/{property_id}`
- **Permission:** `patch:property`
- **General:** Updates an existing property's `name`, `address`, and/or `landlord_id`.
- **Sample:** `curl -X PATCH -H "Authorization: Bearer $MANAGER_TOKEN" -H "Content-Type: application/json" -d '{"name": "THE Black Pearl", "address": "Anywhere on the 7 Seas, Caribbean"}' http://127.0.0.1:5000/properties/11`
```json
{
    "property": {
        "address": "Anywhere on the 7 Seas, Caribbean",
        "id": 11,
        "landlord_id": 12,
        "name": "THE Black Pearl"
    },
    "success": true
}
```

#### `DELETE /properties/{property_id}`
- **Permission:** `delete:property`
- **General:** Deletes a property by ID.
- **Sample:** `curl -X DELETE -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/properties/11`
```json
{
    "deleted": 11,
    "property_removed": {
        "address": "Anywhere on the 7 Seas, Caribbean",
        "id": 11,
        "landlord_id": 12,
        "name": "THE Black Pearl"
    },
    "success": true
}
```

---

#### `GET /tenants`
- **Permission:** `get:tenants`
- **General:** Returns a list of all tenant objects, success value, and total count.
- **Sample:** `curl -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/tenants`
```json
{
    "success": true,
    "tenants": [
        {
            "id": 8,
            "name": "William Turner"
        }
    ],
    "total_tenants": 1
}
```

#### `GET /tenants/{tenant_id}`
- **Permission:** `get:tenant`
- **General:** Returns a specific tenant object for the given ID.
- **Sample:** `curl -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/tenants/8`
```json 
{
    "success": true,
    "tenant": {
        "id": 8,
        "name": "William Turner"
    }
}
```

#### `POST /tenants`
- **Permission:** `post:tenant`
- **General:** Creates a new tenant using the submitted name.
- **Sample:** `curl -X POST -H "Authorization: Bearer $MANAGER_TOKEN" -H "Content-Type: application/json" -d '{"name": "William Turner"}' http://127.0.0.1:5000/tenants`
```json
{
    "success": true,
    "tenant": {
        "id": 8,
        "name": "William Turner"
    }
}
```

#### `PATCH /tenants/{tenant_id}`
- **Permission:** `patch:tenant`
- **General:** Updates an existing tenant's `name`.
- **Sample:** `curl -X PATCH -H "Authorization: Bearer $MANAGER_TOKEN" -H "Content-Type: application/json" -d '{"name": "Sir William Turner"}' http://127.0.0.1:5000/tenants/8`
```json
{
    "tenant": {
        "id": 8,
        "name": "Sir William Turner"
    },
    "success": true
}
```

#### `DELETE /tenants/{tenant_id}`
- **Permission:** `delete:tenant`
- **General:** Deletes a tenant by ID.
- **Sample:** `curl -X DELETE -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/tenants/8`
```json
{
    "deleted": 8,
    "success": true,
    "tenant_removed": {
        "id": 8,
        "name": "Sir William Turner"
    }
}
```

---

#### `GET /leases`
- **Permission:** `get:leases`
- **General:** Returns a list of all lease objects, success value, and total count.
- **Sample:** `curl -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/leases`
```json
{
    "leases": [
        {
            "description": "The Heart of Davie Jones",
            "end_date": "2028-12-01",
            "id": 6,
            "property_id": 11,
            "start_date": "2027-01-15",
            "tenant_id": 8
        }
    ],
    "success": true,
    "total_leases": 1
}
```

#### `GET /leases/{lease_id}`
- **Permission:** `get:lease`
- **General:** Returns a specific lease object for the given ID.
- **Sample:** `curl -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/leases/6`
```json
{
    "lease": {
        "description": "The Heart of Davie Jones",
        "end_date": "2028-12-01",
        "id": 6,
        "property_id": 11,
        "start_date": "2027-01-15",
        "tenant_id": 8
    },
    "success": true
}
```

#### `POST /leases`
- **Permission:** `post:lease`
- **General:** Creates a new lease using `description`, `start_date`, `end_date` (optional), `property_id`, and `tenant_id`.
- **Sample:** `curl -X POST -H "Authorization: Bearer $MANAGER_TOKEN" -H "Content-Type: application/json" -d '{"description": "The Heart of Davie Jones", "start_date": "2027-01-15", "end_date": "2028-12-01", "property_id": 11, "tenant_id": 8}' http://127.0.0.1:5000/leases`
```json
{
    "lease": {
        "description": "The Heart of Davie Jones",
        "end_date": "2028-12-01",
        "id": 6,
        "property_id": 11,
        "start_date": "2027-01-15",
        "tenant_id": 8
    },
    "success": true
}
```

#### `PATCH /leases/{lease_id}`
- **Permission:** `patch:lease`
- **General:** Updates an existing lease's `description`, `start_date`, `end_date`, `property_id`, and/or `tenant_id`.
- **Sample:** `curl -X PATCH -H "Authorization: Bearer $MANAGER_TOKEN" -H "Content-Type: application/json" -d '{"description": "..eternity!", "start_date": "2027-02-01", "end_date": "", "property_id": 12, "tenant_id": 7}' http://127.0.0.1:5000/leases/6`
```json
{
    "lease": {
        "description": "..eternity!",
        "end_date": null,
        "id": 6,
        "property_id": 12,
        "start_date": "2027-02-01",
        "tenant_id": 7
    },
    "success": true
}
```

#### `DELETE /leases/{lease_id}`
- **Permission:** `delete:lease`
- **General:** Deletes a lease by ID.
- **Sample:** `curl -X DELETE -H "Authorization: Bearer $MANAGER_TOKEN" http://127.0.0.1:5000/leases/6`
```json
{
    "deleted": 6,
    "lease_removed": {
        "description": "..eternity!",
        "end_date": null,
        "id": 6,
        "property_id": 12,
        "start_date": "2027-02-01",
        "tenant_id": 7
    },
    "success": true
}
```

---

## Deployment
- **Live API URL:** `https://real-estate-management-udacity-api.onrender.com`
- **Hosting Platform:** Render (Web Service + Managed PostgreSQL)
- **Build Command:** `pip install -r requirements.txt && flask db upgrade`
- **Start Command:** `gunicorn app:app`
- **Production Environment Variables:** `SQLALCHEMY_DATABASE_URI`, `AUTH0_DOMAIN`, `ALGORITHMS`, `API_AUDIENCE`, `PYTHON_VERSION`

## Authors
* **Kyle Saacks** — API design, database modeling, Auth0 RBAC integration, and unit testing.

## Acknowledgements
* **Udacity Full-Stack Web Developer Nanodegree** instructors and mentors for the project architecture and curriculum guidance.
* **Google Gemini** for AI-assisted code review, debugging support, test suite structuring, and documentation refinement.