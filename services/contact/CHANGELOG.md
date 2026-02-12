# Changelog - Contact Service

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-02-12

### Added

#### Core Features
- Contact CRUD operations (Create, Read, Update, Delete)
- Global contact pool per user (isolated by user_id)
- Soft delete functionality with deleted_at timestamp
- JWT-based authentication and row-level security (RLS)

#### Database Models
- `contacts` table with E.164 phone format, optional email/name, soft delete
- `contact_tags` table for flexible contact organization
- Unique constraint on (user_id, phone) to prevent duplicates per user
- Cascading deletes on tag removal

#### REST API Endpoints (8 endpoints)
- `POST /contacts` - Create single contact
- `GET /contacts` - List contacts with pagination and search
- `GET /contacts/{contact_id}` - Get single contact details
- `PUT /contacts/{contact_id}` - Update contact
- `DELETE /contacts/{contact_id}` - Soft delete contact
- `POST /contacts/import` - CSV bulk import with upsert logic
- `GET /contacts/tags` - List all unique tags for user
- `POST /contacts/deduplicate` - Find and merge duplicate contacts by phone

#### CSV Import
- Multipart file upload support
- E.164 phone format validation
- Automatic deduplication: update if exists, create if new
- Error resilience: skip invalid rows, continue processing
- Tag parsing from CSV (comma-separated values)

#### Deduplication
- Find contacts with duplicate phone numbers
- Keep newest contact (by created_at)
- Soft-delete older duplicates
- User-isolated: only deduplicates within same user's pool

#### Security
- JWT token validation from Authorization header
- User ID extraction from token claims
- RLS enforcement: users can only access their own contacts
- Invalid token returns 401 Unauthorized

#### Infrastructure
- FastAPI with async/await support
- SQLAlchemy with PostgreSQL
- Pydantic request/response validation
- CORS middleware for cross-origin requests
- Structured logging

#### Documentation
- README.md with API documentation and examples
- .env.example configuration template
- Inline code documentation and docstrings
- Bitácora documentation files

### Technical Details

#### Phone Number Handling
- Stored in E.164 international format (e.g., +12125551234)
- Validated on create and update
- Enables international messaging platform integration

#### Database Design
- Soft deletes preserve audit trails and message history
- Timestamps for created_at and updated_at
- User-scoped unique constraint on phone
- Indexed for fast lookups (user_id, phone, deleted_at, tags)

#### CSV Import Logic
- Row-by-row processing with error resilience
- Supports optional email, name, and tags per row
- Skips rows without phone numbers
- Returns summary: imported count, updated count, skipped count, error messages

#### Contact Tagging
- Tags are separate entities (contact_tags table)
- Multiple tags per contact supported
- Cascade delete when contact is deleted
- Unique constraint prevents duplicate tags on same contact

### Dependencies Added

```
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
pydantic==2.5.0
pydantic-settings==2.1.0
python-multipart==0.0.6
python-dateutil==2.8.2
email-validator==2.1.0
python-dotenv==1.0.0
```

### Known Limitations (Iteration 1)

- No tag creation endpoint (tags are created implicitly during contact creation/import)
- CSV import limited to 10,000 rows per request (configurable)
- No bulk delete endpoint
- Deduplication only by phone (not by email or fuzzy matching)
- No audit logging (soft deletes provide basic audit trail)

### Integration Points

- Connects to Identity Service for JWT verification (same SECRET_KEY)
- Uses shared PostgreSQL database instance
- Port: 8003

### Next Steps (Iteration 2)

- [ ] Tag management endpoints (create, update, delete tags)
- [ ] Bulk delete contacts endpoint
- [ ] Contact search improvements (email, fuzzy name matching)
- [ ] Email-based deduplication option
- [ ] Contact export (CSV, vCard)
- [ ] Contact groups/categories
- [ ] Integration with business profiles (UC-02)
- [ ] Contact activity logging
