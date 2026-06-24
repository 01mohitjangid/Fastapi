# Address Book API

A minimal REST API to create, update, delete and search addresses by geographic
proximity — built with **FastAPI**, **SQLModel** and **SQLite**.

> Built for the Eastvantage Python Developer assignment.

## Features

- Full CRUD for addresses (create / read / update / delete)
- Coordinate validation (latitude −90..90, longitude −180..180) + non-blank fields
- Persistent **SQLite** storage
- **Search addresses within a distance** of a location (haversine formula)
- Structured logging + interactive Swagger docs at `/docs`
- 15 automated tests (pytest)

## Tech stack

FastAPI · SQLModel (SQLAlchemy 2.0 + Pydantic 2) · SQLite · Uvicorn · pytest

## Run the project

```bash
# 1. Create & activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
uvicorn app.main:app --reload
```

Open the interactive docs at **http://127.0.0.1:8000/docs**.
The SQLite file `address_book.db` is created automatically on first run.

![Swagger UI](docs/screenshots/swagger-ui.png)

## API endpoints

| Method   | Path                | Description                               |
| -------- | ------------------- | ----------------------------------------- |
| `POST`   | `/addresses`        | Create an address                         |
| `GET`    | `/addresses`        | List addresses (`?skip=&limit=`)          |
| `GET`    | `/addresses/nearby` | Addresses within a distance of a location |
| `GET`    | `/addresses/{id}`   | Get one address                           |
| `PATCH`  | `/addresses/{id}`   | Update an address                         |
| `DELETE` | `/addresses/{id}`   | Delete an address                         |

## Example commands

**Create:**
```bash
curl -X POST http://127.0.0.1:8000/addresses -H "Content-Type: application/json" \
  -d '{"name":"HQ","street":"1 Market St","city":"San Francisco","country":"USA","latitude":37.7749,"longitude":-122.4194}'
```

**List / Get one:**
```bash
curl http://127.0.0.1:8000/addresses
curl http://127.0.0.1:8000/addresses/1
```

**Update (PATCH — send only the fields to change):**
```bash
curl -X PATCH http://127.0.0.1:8000/addresses/1 -H "Content-Type: application/json" \
  -d '{"city":"Oakland"}'
```

**Delete:**
```bash
curl -X DELETE http://127.0.0.1:8000/addresses/1
```

**Search within 50 km of a location (headline feature):**
```bash
curl "http://127.0.0.1:8000/addresses/nearby?latitude=37.7749&longitude=-122.4194&distance_km=50"
```

Validated request/response schema (auto-generated):

![API schema](docs/screenshots/swagger-schema.png)

## Run the tests

```bash
pytest
```

## Inspect the database (DBeaver)

The data lives in `address_book.db`. To view it: **New Database Connection →
SQLite →** set Path to `address_book.db` → **Finish**, then open
`Tables → addresses → Data`.

![The addresses table data](docs/screenshots/dbeaver.png)

## Project layout

```
app/
├── core/      # config + logging
├── db/        # engine + session
├── models/    # SQLModel ORM table
├── schemas/   # validation models
├── crud/      # database operations
├── api/routes # HTTP routers
├── utils/     # haversine distance
└── main.py    # app factory + lifespan + middleware
tests/         # pytest suite
```

## Notes

- Distance search runs in Python over all rows — simple and correct for this
  scale; production would use a spatial index (e.g. PostGIS).
- SQLite stores timestamps without timezone, so they read back as naive UTC.
