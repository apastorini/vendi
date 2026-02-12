# Contact Service

## Overview

Global contact pool per user with CSV import, deduplication, and tagging capabilities.

## Key Features

- **Per-User Contact Pool**: Each user maintains an isolated global contact pool
- **E.164 Phone Format**: Standardized phone numbering for international support
- **CSV Import**: Bulk import contacts with automatic deduplication logic
- **Tagging System**: Organize contacts with flexible tags
- **Soft Deletes**: Maintains data integrity with logical deletion
- **Row-Level Security (RLS)**: JWT-based user isolation

## Getting Started

### Requirements

- Python 3.11+
- PostgreSQL 13+
- FastAPI, SQLAlchemy, Pydantic

### Installation

```bash
pip install -r requirements.txt
```

### Environment

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Key variables:
- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET`: Secret key for JWT validation (must match Identity Service)

### Running Locally

```bash
python -m uvicorn app.main:app --port 8003 --reload
```

The service will be available at `http://localhost:8003`

### Health Check

```bash
curl http://localhost:8003/health
```

## API Endpoints

All endpoints require `Authorization: Bearer <JWT>` header.

### 1. Create Contact

```http
POST /contacts
Content-Type: application/json
Authorization: Bearer <token>

{
  "phone": "+12125551234",
  "email": "john@example.com",
  "name": "John Doe",
  "tags": ["friend", "vendor"]
}
```

**Response**: 201 Created
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "phone": "+12125551234",
  "email": "john@example.com",
  "name": "John Doe",
  "tags": [{"id": "uuid", "tag_name": "friend", "created_at": "2026-02-12T..."}],
  "created_at": "2026-02-12T...",
  "updated_at": "2026-02-12T...",
  "deleted_at": null
}
```

### 2. List Contacts

```http
GET /contacts?page=1&page_size=50&search=john
Authorization: Bearer <token>
```

**Response**: 200 OK
```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "page_size": 50
}
```

### 3. Get Contact

```http
GET /contacts/{contact_id}
Authorization: Bearer <token>
```

### 4. Update Contact

```http
PUT /contacts/{contact_id}
Authorization: Bearer <token>

{
  "phone": "+12125551234",
  "name": "John Smith",
  "tags": ["client"]
}
```

### 5. Delete Contact

```http
DELETE /contacts/{contact_id}
Authorization: Bearer <token>
```

**Response**: 204 No Content

### 6. Import Contacts from CSV

```http
POST /contacts/import
Authorization: Bearer <token>
Content-Type: multipart/form-data

file: contacts.csv
```

**CSV Format**:
```csv
phone,email,name,tags
+12125551234,john@example.com,John Doe,friend,client
+14155551234,,Jane Smith,vendor
```

**Response**: 200 OK
```json
{
  "imported": 2,
  "updated": 0,
  "skipped": 0,
  "errors": []
}
```

### 7. List Tags

```http
GET /contacts/tags
Authorization: Bearer <token>
```

**Response**: 200 OK
```json
{
  "tags": ["client", "friend", "vendor"],
  "total": 3
}
```

### 8. Deduplicate Contacts

```http
POST /contacts/deduplicate
Authorization: Bearer <token>
```

**Response**: 200 OK
```json
{
  "merged": 2,
  "deleted": 3
}
```

## Database Schema

### contacts table

| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| user_id | UUID | INDEX, foreign key (identity.users) |
| phone | VARCHAR(20) | INDEX, E.164 format |
| email | VARCHAR(255) | Optional |
| name | VARCHAR(255) | Optional |
| created_at | TIMESTAMP | Default: now() |
| updated_at | TIMESTAMP | Default: now() |
| deleted_at | TIMESTAMP | Optional (soft delete) |

**Constraints**:
- Unique: (user_id, phone)
- RLS: WHERE user_id = current_user

### contact_tags table

| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| contact_id | UUID | FK → contacts.id |
| user_id | UUID | INDEX |
| tag_name | VARCHAR(100) | |
| created_at | TIMESTAMP | Default: now() |

**Constraints**:
- Unique: (contact_id, tag_name)
- Cascade delete on contact_id

## Design Decisions

### Why E.164 for Phone Numbers?

E.164 is the international standard for phone number formatting (ITU-T E.164):
- Ensures global consistency
- Enables international message routing
- Simplifies validation and searching
- Essential for multi-platform messaging (WhatsApp, SMS, etc.)

Example: `+1-212-555-1234` → `+12125551234`

### Why Soft Deletes?

Soft deletes (setting `deleted_at` instead of hard deletes):
- Preserves audit trails and message history
- Prevents referential integrity issues
- Allows future recovery of deleted contacts
- Enables analytics on delete patterns

### CSV Import Logic

- **Update-if-exists**: If (user_id, phone) exists, update the contact
- **Create-if-new**: If phone is new, create a new contact
- **Skip-if-empty**: Rows without phone numbers are silently skipped
- **Error-resilience**: Import continues even if individual rows fail

### Deduplication Strategy

- **Group by phone**: Finds all contacts sharing the same phone
- **Keep newest**: Within each group, preserves the contact created most recently
- **Soft-delete old**: Marks older duplicates as deleted, preserving history
- **User-isolated**: Only deduplicates within same user's contact pool

## Testing

### With curl

```bash
# Create contact
curl -X POST http://localhost:8003/contacts \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+12125551234",
    "email": "john@example.com",
    "name": "John Doe"
  }'

# List contacts
curl http://localhost:8003/contacts \
  -H "Authorization: Bearer <token>"

# Delete contact
curl -X DELETE http://localhost:8003/contacts/<id> \
  -H "Authorization: Bearer <token>"
```

### Security Testing

#### Test RLS (Row-Level Security)

1. Create contact as user_id_A
2. Try accessing as user_id_B - should return 404

```bash
# As user_a
curl -X POST http://localhost:8003/contacts \
  -H "Authorization: Bearer <token_a>" \
  -d {...}  # Returns id: abc123

# As user_b (should fail)
curl http://localhost:8003/contacts/abc123 \
  -H "Authorization: Bearer <token_b>"
# Expected: 404 Not Found
```

## Error Codes

| Status | Error | Meaning |
|--------|-------|---------|
| 400 | Bad Request | Invalid phone format, invalid request body |
| 401 | Unauthorized | Missing or invalid JWT token |
| 404 | Not Found | Contact doesn't exist |
| 409 | Conflict | Phone already exists for user |
| 500 | Internal Server Error | Database error, processing error |

## Development

### Project Structure

```
app/
├── __init__.py
├── main.py              # FastAPI app and routes
├── database.py          # SQLAlchemy setup
├── models/
│   ├── __init__.py
│   └── contact.py       # Contact, ContactTag SQLAlchemy models
├── schemas.py           # Pydantic request/response schemas
├── repositories/
│   ├── __init__.py
│   └── contact.py       # ContactRepository CRUD logic
└── utils/
    ├── __init__.py
    └── security.py      # JWT validation
```

### Adding New Endpoints

1. Add schema in `schemas.py`
2. Add repository method in `repositories/contact.py`
3. Add route in `main.py`
4. Test with curl or Postman

### Running Tests

```bash
pytest tests/ -v
```

## Deployment

### Docker

```bash
docker build -t contact-service .
docker run -p 8003:8003 \
  -e DATABASE_URL=... \
  -e JWT_SECRET=... \
  contact-service
```

### Environment Variables

Must be set before starting:
- `DATABASE_URL`: PostgreSQL connection
- `JWT_SECRET`: JWT signing key

## Contact

For issues or questions, refer to the bitácora documentation:
- `.ai/bitacora/2026-02-12_005_contact-service/`
