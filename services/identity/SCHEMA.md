---
config:
    ER:
        layoutDirection: TB
---
erDiagram
    TENANT ||--o{ USER : "has many through user_tenant"
    USER ||--o{ USER_TENANT : "belongs to"
    TENANT ||--o{ USER_TENANT : "belongs to"
    USER ||--o{ AUTH_PROVIDER : "has"
    USER ||--o{ PASSWORD_RESET : "has"
    USER ||--o{ EMAIL_VERIFICATION : "has"
    
    TENANT {
        uuid id PK
        string name UK
        string slug UK "URL-friendly"
        string description
        string logo_url
        boolean is_active
        string subscription_tier "free, pro, enterprise"
        int max_users
        timestamp created_at
        timestamp updated_at
        string created_by
        string updated_by
    }
    
    USER {
        uuid id PK
        string email UK "Unique email"
        string first_name
        string last_name
        string phone
        string password_hash "NULL if OAuth"
        boolean is_email_verified
        timestamp email_verified_at
        boolean is_active
        timestamp last_login_at
        int login_count
        string preferred_language "es, en, etc"
        string timezone "UTC, America/..."
        timestamp created_at
        timestamp updated_at
        string created_by
        string updated_by
    }
    
    USER_TENANT {
        uuid user_id FK,PK
        uuid tenant_id FK,PK
        string role "super_admin, admin, manager, user"
        timestamp created_at
        timestamp updated_at
    }
    
    AUTH_PROVIDER {
        uuid id PK
        uuid user_id FK
        string provider "email, google, facebook, linkedin"
        string provider_user_id
        string provider_email
        string provider_data "JSON"
        boolean is_primary
        timestamp last_used_at
        timestamp created_at
        timestamp updated_at
        string created_by
        string updated_by
    }
    
    PASSWORD_RESET {
        uuid id PK
        uuid user_id FK
        string token UK "Reset token"
        timestamp expires_at
        boolean is_used
        timestamp used_at
        timestamp created_at
        timestamp updated_at
        string created_by
        string updated_by
    }
    
    EMAIL_VERIFICATION {
        uuid id PK
        uuid user_id FK
        string email
        string token UK "Verification token"
        timestamp expires_at
        boolean is_used
        timestamp verified_at
        timestamp created_at
        timestamp updated_at
        string created_by
        string updated_by
    }
