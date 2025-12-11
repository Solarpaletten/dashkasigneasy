# 🛰 DASHKA SIGN EASY v1.0 — Архитектурная Документация

**Версия:** 1.0.0  
**Дата:** 2025-12-11  
**Автор:** Claude (Инженер)  
**Статус:** C=>D Технический отчёт SolarEngineering v3.0

---

## 📋 Содержание

1. [Выбор технологического стека](#1-выбор-технологического-стека)
2. [Глобальная архитектура](#2-глобальная-архитектура)
3. [Backend спецификация](#3-backend-спецификация)
4. [Модель данных PostgreSQL](#4-модель-данных-postgresql)
5. [API-контракты](#5-api-контракты)
6. [Crypto Engine (PAdES)](#6-crypto-engine-pades)
7. [Frontend спецификация](#7-frontend-спецификация)
8. [UI/UX прототип](#8-uiux-прототип)
9. [Инфраструктура и деплой](#9-инфраструктура-и-деплой)
10. [Тарифная модель](#10-тарифная-модель)
11. [План реализации](#11-план-реализации)

---

## 1. Выбор технологического стека

### 🔍 Анализ: FastAPI vs NestJS

| Критерий | FastAPI (Python) | NestJS (Node.js) |
|----------|------------------|------------------|
| PAdES библиотеки | ✅ pyHanko (зрелая, специализированная) | ⚠️ node-signpdf (ограниченная) |
| PDF манипуляции | ✅ PyMuPDF, reportlab, pikepdf | ⚠️ pdf-lib (менее мощная) |
| Криптография | ✅ cryptography, oscrypto | ⚠️ node-forge (менее зрелая) |
| Производительность | ✅ async, uvicorn | ✅ async, хорошая |
| Типизация | ✅ Pydantic v2 | ✅ TypeScript |
| Стоимость разработки | ✅ Быстрее для PDF/crypto | ⚠️ Дольше |

### ✅ РЕШЕНИЕ: **FastAPI (Python)**

**Обоснование:**
1. **pyHanko** — единственная полноценная open-source библиотека для PAdES Baseline-B в Python
2. **PyMuPDF (fitz)** — быстрый рендеринг и редактирование PDF
3. **Зрелая криптографическая экосистема** — критично для юридической валидности
4. **OpenAPI из коробки** — автоматическая документация

---

## 2. Глобальная архитектура

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           DASHKA SIGN EASY v1.0                             │
│                         Solar Architecture Diagram                          │
└─────────────────────────────────────────────────────────────────────────────┘

                                   ┌─────────────┐
                                   │   CLIENTS   │
                                   └──────┬──────┘
                                          │
                    ┌─────────────────────┼─────────────────────┐
                    │                     │                     │
              ┌─────▼─────┐        ┌──────▼──────┐       ┌──────▼──────┐
              │  Web App  │        │ Mobile App  │       │ Desktop App │
              │ Next.js15 │        │React Native │       │  Electron   │
              └─────┬─────┘        └──────┬──────┘       └──────┬──────┘
                    │                     │                     │
                    └─────────────────────┼─────────────────────┘
                                          │
                                   ┌──────▼──────┐
                                   │ Cloudflare  │
                                   │   CDN/WAF   │
                                   └──────┬──────┘
                                          │
                              ┌───────────▼───────────┐
                              │     API GATEWAY       │
                              │   (FastAPI + Nginx)   │
                              │    api.dashkasign.eu  │
                              └───────────┬───────────┘
                                          │
          ┌───────────────────────────────┼───────────────────────────────┐
          │                               │                               │
   ┌──────▼──────┐                 ┌──────▼──────┐                ┌───────▼───────┐
   │ Auth Service│                 │  Document   │                │    Billing    │
   │   (JWT +    │                 │   Service   │                │    Service    │
   │   OAuth)    │                 │             │                │   (Stripe)    │
   └──────┬──────┘                 └──────┬──────┘                └───────┬───────┘
          │                               │                               │
          │                        ┌──────▼──────┐                        │
          │                        │   CRYPTO    │                        │
          │                        │   ENGINE    │                        │
          │                        │  (pyHanko)  │                        │
          │                        │   PAdES-B   │                        │
          │                        └──────┬──────┘                        │
          │                               │                               │
          └───────────────────────────────┼───────────────────────────────┘
                                          │
                    ┌─────────────────────┼─────────────────────┐
                    │                     │                     │
             ┌──────▼──────┐       ┌──────▼──────┐       ┌──────▼──────┐
             │ PostgreSQL  │       │ Redis Cache │       │  S3 Storage │
             │  (Neon.tech)│       │  (Upstash)  │       │(Cloudflare  │
             │             │       │             │       │    R2)      │
             └─────────────┘       └─────────────┘       └─────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│                         MICROSERVICES BREAKDOWN                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │
│  │  AUTH SERVICE   │  │ DOCUMENT SERVICE│  │ CRYPTO ENGINE   │             │
│  ├─────────────────┤  ├─────────────────┤  ├─────────────────┤             │
│  │ • Registration  │  │ • Upload PDF    │  │ • PAdES Sign    │             │
│  │ • Login (JWT)   │  │ • Convert DOCX  │  │ • Certificate   │             │
│  │ • OAuth Google  │  │ • Store/Encrypt │  │   Generation    │             │
│  │ • OAuth Apple   │  │ • Version Ctrl  │  │ • Visual Sig    │             │
│  │ • Password Reset│  │ • Share Links   │  │   Embedding     │             │
│  │ • 2FA (TOTP)    │  │ • Audit Trail   │  │ • Timestamp     │             │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘             │
│                                                                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │
│  │ BILLING SERVICE │  │ STAMP ENGINE    │  │ NOTIFICATION    │             │
│  ├─────────────────┤  ├─────────────────┤  ├─────────────────┤             │
│  │ • Stripe Int.   │  │ • PNG Upload    │  │ • Email (SMTP)  │             │
│  │ • Plans CRUD    │  │ • SVG Generate  │  │ • Push Notif.   │             │
│  │ • Invoices      │  │ • Templates     │  │ • Webhooks      │             │
│  │ • Usage Track   │  │ • Validation    │  │ • SMS (optional)│             │
│  │ • Webhooks      │  │                 │  │                 │             │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘             │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Backend спецификация

### 3.1 Структура проекта

```
dashka-sign-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI entry point
│   ├── config.py               # Settings (pydantic-settings)
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py             # Dependencies (auth, db)
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── router.py       # Main router
│   │   │   ├── auth.py         # Auth endpoints
│   │   │   ├── documents.py    # Document endpoints
│   │   │   ├── signatures.py   # Signature endpoints
│   │   │   ├── stamps.py       # Stamp endpoints
│   │   │   ├── billing.py      # Billing endpoints
│   │   │   └── invites.py      # Invite endpoints
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── security.py         # JWT, hashing
│   │   ├── crypto_engine.py    # PAdES signing (pyHanko)
│   │   ├── pdf_processor.py    # PDF manipulation
│   │   └── storage.py          # S3 operations
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── document.py
│   │   ├── signature.py
│   │   ├── stamp.py
│   │   ├── plan.py
│   │   └── audit.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── document.py
│   │   ├── signature.py
│   │   └── billing.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── document_service.py
│   │   ├── signature_service.py
│   │   ├── billing_service.py
│   │   └── notification_service.py
│   │
│   └── db/
│       ├── __init__.py
│       ├── session.py          # SQLAlchemy async session
│       └── migrations/         # Alembic migrations
│
├── tests/
├── alembic.ini
├── pyproject.toml
├── Dockerfile
└── docker-compose.yml
```

### 3.2 Зависимости (pyproject.toml)

```toml
[project]
name = "dashka-sign-backend"
version = "1.0.0"
requires-python = ">=3.11"

dependencies = [
    # Core
    "fastapi>=0.109.0",
    "uvicorn[standard]>=0.27.0",
    "pydantic>=2.5.0",
    "pydantic-settings>=2.1.0",
    
    # Database
    "sqlalchemy[asyncio]>=2.0.25",
    "asyncpg>=0.29.0",
    "alembic>=1.13.0",
    "redis>=5.0.0",
    
    # Security
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",
    "python-multipart>=0.0.6",
    
    # PDF & Crypto (CRITICAL)
    "pyhanko>=0.21.0",           # PAdES signing
    "pyhanko-certvalidator>=0.26.0",
    "cryptography>=41.0.0",
    "PyMuPDF>=1.23.0",           # PDF rendering (fitz)
    "pikepdf>=8.10.0",           # PDF manipulation
    "Pillow>=10.2.0",            # Image processing
    
    # Storage
    "boto3>=1.34.0",             # S3 compatible
    
    # Billing
    "stripe>=7.10.0",
    
    # Utils
    "httpx>=0.26.0",
    "python-dotenv>=1.0.0",
    "structlog>=24.1.0",
]
```

### 3.3 Конфигурация (config.py)

```python
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # App
    APP_NAME: str = "DASHKA SIGN EASY"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_PREFIX: str = "/api/v1"
    
    # Security
    SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Database
    DATABASE_URL: str  # postgresql+asyncpg://...
    REDIS_URL: str
    
    # Storage (S3 Compatible - Cloudflare R2)
    S3_ENDPOINT: str
    S3_ACCESS_KEY: str
    S3_SECRET_KEY: str
    S3_BUCKET_DOCUMENTS: str = "dashka-documents"
    S3_BUCKET_SIGNATURES: str = "dashka-signatures"
    
    # Crypto
    SIGNING_CERT_PATH: str
    SIGNING_KEY_PATH: str
    SIGNING_KEY_PASSWORD: str
    CA_CERT_PATH: str
    
    # Stripe
    STRIPE_SECRET_KEY: str
    STRIPE_WEBHOOK_SECRET: str
    
    # OAuth
    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    
    class Config:
        env_file = ".env"

@lru_cache
def get_settings() -> Settings:
    return Settings()
```

---

## 4. Модель данных PostgreSQL

### 4.1 ER-диаграмма

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        DATABASE SCHEMA: dashka_sign                         │
└─────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────┐          ┌──────────────────────┐
│        users         │          │        plans         │
├──────────────────────┤          ├──────────────────────┤
│ id: UUID [PK]        │          │ id: UUID [PK]        │
│ email: VARCHAR(255)  │◄────────┐│ name: VARCHAR(50)    │
│ password_hash: TEXT  │         ││ price_eur: DECIMAL   │
│ full_name: VARCHAR   │         ││ docs_per_month: INT  │
│ avatar_url: TEXT     │         ││ features: JSONB      │
│ plan_id: UUID [FK]───┼─────────┘│ is_active: BOOLEAN   │
│ stripe_customer_id   │          │ created_at: TIMESTAMP│
│ email_verified: BOOL │          └──────────────────────┘
│ is_active: BOOLEAN   │
│ created_at: TIMESTAMP│          ┌──────────────────────┐
│ updated_at: TIMESTAMP│          │   user_signatures    │
└──────────┬───────────┘          ├──────────────────────┤
           │                      │ id: UUID [PK]        │
           │                      │ user_id: UUID [FK]───┼───┐
           │                      │ type: ENUM           │   │
           │                      │   (draw/text/upload) │   │
           │                      │ image_url: TEXT      │   │
           │                      │ is_default: BOOLEAN  │   │
           │                      │ created_at: TIMESTAMP│   │
           │                      └──────────────────────┘   │
           │                                                 │
           │    ┌────────────────────────────────────────────┘
           │    │
           ▼    ▼
┌──────────────────────┐          ┌──────────────────────┐
│      documents       │          │    user_stamps       │
├──────────────────────┤          ├──────────────────────┤
│ id: UUID [PK]        │          │ id: UUID [PK]        │
│ user_id: UUID [FK]───┼──────────│ user_id: UUID [FK]   │
│ title: VARCHAR(255)  │          │ name: VARCHAR(100)   │
│ original_filename    │          │ type: ENUM           │
│ original_url: TEXT   │          │   (circle/rect/text) │
│ signed_url: TEXT     │          │ image_url: TEXT      │
│ status: ENUM         │          │ template_data: JSONB │
│   (draft/pending/    │          │ created_at: TIMESTAMP│
│    signed/expired)   │          └──────────────────────┘
│ page_count: INT      │
│ file_size: BIGINT    │
│ checksum_sha256: TEXT│
│ expires_at: TIMESTAMP│
│ created_at: TIMESTAMP│
│ updated_at: TIMESTAMP│
└──────────┬───────────┘
           │
           │
           ▼
┌──────────────────────┐          ┌──────────────────────┐
│ document_signatures  │          │  signature_requests  │
├──────────────────────┤          ├──────────────────────┤
│ id: UUID [PK]        │          │ id: UUID [PK]        │
│ document_id: UUID[FK]│◄─────────│ document_id: UUID[FK]│
│ signer_id: UUID [FK] │          │ requester_id: UUID   │
│ page_number: INT     │          │ signer_email: VARCHAR│
│ position_x: FLOAT    │          │ signer_name: VARCHAR │
│ position_y: FLOAT    │          │ token: VARCHAR(64)   │
│ width: FLOAT         │          │ message: TEXT        │
│ height: FLOAT        │          │ status: ENUM         │
│ signature_image: TEXT│          │   (pending/signed/   │
│ signed_at: TIMESTAMP │          │    declined/expired) │
│ ip_address: INET     │          │ signed_at: TIMESTAMP │
│ user_agent: TEXT     │          │ expires_at: TIMESTAMP│
│ crypto_signature:TEXT│          │ created_at: TIMESTAMP│
└──────────────────────┘          └──────────────────────┘


┌──────────────────────┐          ┌──────────────────────┐
│     audit_logs       │          │    subscriptions     │
├──────────────────────┤          ├──────────────────────┤
│ id: UUID [PK]        │          │ id: UUID [PK]        │
│ user_id: UUID [FK]   │          │ user_id: UUID [FK]   │
│ document_id: UUID    │          │ plan_id: UUID [FK]   │
│ action: VARCHAR(50)  │          │ stripe_sub_id: TEXT  │
│ details: JSONB       │          │ status: ENUM         │
│ ip_address: INET     │          │   (active/canceled/  │
│ user_agent: TEXT     │          │    past_due)         │
│ created_at: TIMESTAMP│          │ current_period_start │
└──────────────────────┘          │ current_period_end   │
                                  │ created_at: TIMESTAMP│
                                  └──────────────────────┘
```

### 4.2 SQL миграция (Alembic)

```sql
-- migrations/versions/001_initial.sql

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ENUM types
CREATE TYPE document_status AS ENUM ('draft', 'pending', 'signed', 'expired');
CREATE TYPE signature_type AS ENUM ('draw', 'text', 'upload');
CREATE TYPE stamp_type AS ENUM ('circle', 'rectangle', 'text');
CREATE TYPE request_status AS ENUM ('pending', 'signed', 'declined', 'expired');
CREATE TYPE subscription_status AS ENUM ('active', 'canceled', 'past_due', 'trialing');

-- Plans table
CREATE TABLE plans (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(50) NOT NULL UNIQUE,
    price_eur DECIMAL(10, 2) NOT NULL,
    docs_per_month INTEGER NOT NULL DEFAULT -1, -- -1 = unlimited
    features JSONB NOT NULL DEFAULT '{}',
    is_active BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Insert default plans
INSERT INTO plans (name, price_eur, docs_per_month, features) VALUES
    ('free', 0.00, 3, '{"stamps": false, "api_access": false, "priority_support": false}'),
    ('standard', 5.00, -1, '{"stamps": true, "api_access": false, "priority_support": false}'),
    ('business', 15.00, -1, '{"stamps": true, "api_access": true, "priority_support": true, "team_members": 5}');

-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT,
    full_name VARCHAR(255),
    avatar_url TEXT,
    plan_id UUID REFERENCES plans(id) DEFAULT (SELECT id FROM plans WHERE name = 'free'),
    stripe_customer_id VARCHAR(255),
    email_verified BOOLEAN NOT NULL DEFAULT false,
    is_active BOOLEAN NOT NULL DEFAULT true,
    oauth_provider VARCHAR(50),
    oauth_id VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_stripe_customer ON users(stripe_customer_id);

-- User signatures (saved signatures for reuse)
CREATE TABLE user_signatures (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type signature_type NOT NULL,
    image_url TEXT NOT NULL,
    is_default BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_user_signatures_user ON user_signatures(user_id);

-- User stamps
CREATE TABLE user_stamps (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    type stamp_type NOT NULL,
    image_url TEXT,
    template_data JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_user_stamps_user ON user_stamps(user_id);

-- Documents
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    original_url TEXT NOT NULL,
    signed_url TEXT,
    status document_status NOT NULL DEFAULT 'draft',
    page_count INTEGER NOT NULL DEFAULT 1,
    file_size BIGINT NOT NULL,
    checksum_sha256 TEXT NOT NULL,
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_documents_user ON documents(user_id);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_created ON documents(created_at DESC);

-- Document signatures (actual signatures placed on documents)
CREATE TABLE document_signatures (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    signer_id UUID REFERENCES users(id),
    signer_email VARCHAR(255),
    page_number INTEGER NOT NULL,
    position_x FLOAT NOT NULL,
    position_y FLOAT NOT NULL,
    width FLOAT NOT NULL,
    height FLOAT NOT NULL,
    signature_image_url TEXT NOT NULL,
    signed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ip_address INET,
    user_agent TEXT,
    crypto_signature TEXT -- PAdES signature reference
);

CREATE INDEX idx_doc_signatures_document ON document_signatures(document_id);

-- Signature requests (for inviting others to sign)
CREATE TABLE signature_requests (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    requester_id UUID NOT NULL REFERENCES users(id),
    signer_email VARCHAR(255) NOT NULL,
    signer_name VARCHAR(255),
    token VARCHAR(64) NOT NULL UNIQUE,
    message TEXT,
    status request_status NOT NULL DEFAULT 'pending',
    signed_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_sig_requests_token ON signature_requests(token);
CREATE INDEX idx_sig_requests_document ON signature_requests(document_id);

-- Subscriptions
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    plan_id UUID NOT NULL REFERENCES plans(id),
    stripe_subscription_id VARCHAR(255),
    status subscription_status NOT NULL DEFAULT 'active',
    current_period_start TIMESTAMPTZ NOT NULL,
    current_period_end TIMESTAMPTZ NOT NULL,
    canceled_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_subscriptions_user ON subscriptions(user_id);
CREATE INDEX idx_subscriptions_stripe ON subscriptions(stripe_subscription_id);

-- Audit logs
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    document_id UUID,
    action VARCHAR(50) NOT NULL,
    details JSONB NOT NULL DEFAULT '{}',
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_user ON audit_logs(user_id);
CREATE INDEX idx_audit_document ON audit_logs(document_id);
CREATE INDEX idx_audit_created ON audit_logs(created_at DESC);

-- Usage tracking (for free tier limits)
CREATE TABLE usage_tracking (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    month_year VARCHAR(7) NOT NULL, -- Format: 2025-01
    documents_signed INTEGER NOT NULL DEFAULT 0,
    UNIQUE(user_id, month_year)
);

-- Updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_documents_updated_at BEFORE UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

---

## 5. API-контракты

### 5.1 OpenAPI Specification

```yaml
openapi: 3.1.0
info:
  title: DASHKA SIGN EASY API
  version: 1.0.0
  description: Solar-grade e-signing platform API

servers:
  - url: https://api.dashkasign.eu/v1
    description: Production
  - url: http://localhost:8000/api/v1
    description: Development

components:
  securitySchemes:
    BearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT

  schemas:
    User:
      type: object
      properties:
        id:
          type: string
          format: uuid
        email:
          type: string
          format: email
        full_name:
          type: string
        avatar_url:
          type: string
        plan:
          $ref: '#/components/schemas/Plan'
        created_at:
          type: string
          format: date-time

    Document:
      type: object
      properties:
        id:
          type: string
          format: uuid
        title:
          type: string
        status:
          type: string
          enum: [draft, pending, signed, expired]
        page_count:
          type: integer
        file_size:
          type: integer
        download_url:
          type: string
        created_at:
          type: string
          format: date-time

    SignaturePosition:
      type: object
      required: [page, x, y, width, height]
      properties:
        page:
          type: integer
          minimum: 1
        x:
          type: number
          description: X position (0-1, relative to page width)
        y:
          type: number
          description: Y position (0-1, relative to page height)
        width:
          type: number
        height:
          type: number

    SignatureData:
      type: object
      required: [type, data]
      properties:
        type:
          type: string
          enum: [draw, text, upload]
        data:
          type: string
          description: Base64 encoded image or text content
        
    Plan:
      type: object
      properties:
        id:
          type: string
          format: uuid
        name:
          type: string
        price_eur:
          type: number
        docs_per_month:
          type: integer
        features:
          type: object

paths:
  # ============ AUTH ============
  /auth/register:
    post:
      tags: [Auth]
      summary: Register new user
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [email, password, full_name]
              properties:
                email:
                  type: string
                  format: email
                password:
                  type: string
                  minLength: 8
                full_name:
                  type: string
      responses:
        '201':
          description: User created
          content:
            application/json:
              schema:
                type: object
                properties:
                  user:
                    $ref: '#/components/schemas/User'
                  access_token:
                    type: string
                  refresh_token:
                    type: string

  /auth/login:
    post:
      tags: [Auth]
      summary: Login user
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [email, password]
              properties:
                email:
                  type: string
                password:
                  type: string
      responses:
        '200':
          description: Login successful

  /auth/oauth/google:
    post:
      tags: [Auth]
      summary: OAuth with Google
      requestBody:
        content:
          application/json:
            schema:
              type: object
              properties:
                id_token:
                  type: string

  /auth/refresh:
    post:
      tags: [Auth]
      summary: Refresh access token

  # ============ DOCUMENTS ============
  /documents:
    get:
      tags: [Documents]
      security:
        - BearerAuth: []
      summary: List user documents
      parameters:
        - name: status
          in: query
          schema:
            type: string
            enum: [draft, pending, signed, expired]
        - name: page
          in: query
          schema:
            type: integer
            default: 1
        - name: limit
          in: query
          schema:
            type: integer
            default: 20
      responses:
        '200':
          description: List of documents

  /documents/upload:
    post:
      tags: [Documents]
      security:
        - BearerAuth: []
      summary: Upload PDF document
      requestBody:
        required: true
        content:
          multipart/form-data:
            schema:
              type: object
              required: [file]
              properties:
                file:
                  type: string
                  format: binary
                title:
                  type: string
      responses:
        '201':
          description: Document uploaded
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Document'

  /documents/{id}:
    get:
      tags: [Documents]
      security:
        - BearerAuth: []
      summary: Get document details
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: string
            format: uuid
      responses:
        '200':
          description: Document details

    delete:
      tags: [Documents]
      security:
        - BearerAuth: []
      summary: Delete document

  /documents/{id}/download:
    get:
      tags: [Documents]
      security:
        - BearerAuth: []
      summary: Download document (original or signed)
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: string
        - name: version
          in: query
          schema:
            type: string
            enum: [original, signed]
            default: signed

  # ============ SIGNATURES ============
  /documents/{id}/prepare-signature:
    post:
      tags: [Signatures]
      security:
        - BearerAuth: []
      summary: Prepare signature placement
      description: Define where signature will be placed (does NOT apply signature yet)
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [positions]
              properties:
                positions:
                  type: array
                  items:
                    $ref: '#/components/schemas/SignaturePosition'
      responses:
        '200':
          description: Signature positions prepared

  /documents/{id}/sign:
    post:
      tags: [Signatures]
      security:
        - BearerAuth: []
      summary: Apply signature to document (PAdES)
      description: |
        Applies visual signature and cryptographic PAdES signature.
        **IMPORTANT**: No date/time/metadata will be visible on the document.
        All cryptographic data is embedded inside PDF structure.
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [signature]
              properties:
                signature:
                  $ref: '#/components/schemas/SignatureData'
                positions:
                  type: array
                  items:
                    $ref: '#/components/schemas/SignaturePosition'
      responses:
        '200':
          description: Document signed
          content:
            application/json:
              schema:
                type: object
                properties:
                  document:
                    $ref: '#/components/schemas/Document'
                  download_url:
                    type: string
                  audit_trail:
                    type: object

  /signatures:
    get:
      tags: [Signatures]
      security:
        - BearerAuth: []
      summary: List saved user signatures

    post:
      tags: [Signatures]
      security:
        - BearerAuth: []
      summary: Save new signature
      requestBody:
        content:
          application/json:
            schema:
              type: object
              required: [type, data]
              properties:
                type:
                  type: string
                  enum: [draw, text, upload]
                data:
                  type: string
                  description: Base64 image or text
                is_default:
                  type: boolean
                  default: false

  # ============ SIGNATURE REQUESTS ============
  /invites:
    post:
      tags: [Invites]
      security:
        - BearerAuth: []
      summary: Send signature request
      requestBody:
        content:
          application/json:
            schema:
              type: object
              required: [document_id, signer_email]
              properties:
                document_id:
                  type: string
                  format: uuid
                signer_email:
                  type: string
                  format: email
                signer_name:
                  type: string
                message:
                  type: string
                expires_in_days:
                  type: integer
                  default: 7

  /invites/{token}:
    get:
      tags: [Invites]
      summary: Get invite details (public)
      parameters:
        - name: token
          in: path
          required: true
          schema:
            type: string

  /invites/{token}/sign:
    post:
      tags: [Invites]
      summary: Sign document via invite link
      requestBody:
        content:
          application/json:
            schema:
              type: object
              required: [signature]
              properties:
                signature:
                  $ref: '#/components/schemas/SignatureData'

  # ============ STAMPS ============
  /stamps:
    get:
      tags: [Stamps]
      security:
        - BearerAuth: []
      summary: List user stamps

    post:
      tags: [Stamps]
      security:
        - BearerAuth: []
      summary: Create stamp
      requestBody:
        content:
          multipart/form-data:
            schema:
              type: object
              properties:
                name:
                  type: string
                type:
                  type: string
                  enum: [circle, rectangle, text]
                image:
                  type: string
                  format: binary
                template_data:
                  type: string
                  description: JSON for generated stamps

  # ============ BILLING ============
  /billing/plans:
    get:
      tags: [Billing]
      summary: List available plans

  /billing/checkout:
    post:
      tags: [Billing]
      security:
        - BearerAuth: []
      summary: Create Stripe checkout session
      requestBody:
        content:
          application/json:
            schema:
              type: object
              required: [plan_id]
              properties:
                plan_id:
                  type: string
                  format: uuid

  /billing/portal:
    post:
      tags: [Billing]
      security:
        - BearerAuth: []
      summary: Create Stripe customer portal session

  /billing/webhook:
    post:
      tags: [Billing]
      summary: Stripe webhook endpoint
```

---

## 6. Crypto Engine (PAdES)

### 6.1 Архитектура криптографического модуля

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          CRYPTO ENGINE ARCHITECTURE                         │
│                          (PAdES Baseline-B Level)                           │
└─────────────────────────────────────────────────────────────────────────────┘

                         ┌─────────────────────────┐
                         │    CRYPTO ENGINE API    │
                         │ crypto_engine.py        │
                         └───────────┬─────────────┘
                                     │
          ┌──────────────────────────┼──────────────────────────┐
          │                          │                          │
          ▼                          ▼                          ▼
┌─────────────────┐      ┌─────────────────────┐      ┌─────────────────┐
│ Certificate     │      │ Visual Signature    │      │ PAdES Signer    │
│ Manager         │      │ Embedder            │      │                 │
├─────────────────┤      ├─────────────────────┤      ├─────────────────┤
│ • Load certs    │      │ • PNG → PDF annot   │      │ • Sign PDF      │
│ • Validate chain│      │ • Position calc     │      │ • Add timestamp │
│ • Generate user │      │ • NO DATE/TEXT      │      │ • Embed cert    │
│   certificates  │      │ • Clean visual only │      │ • Validate      │
└─────────────────┘      └─────────────────────┘      └─────────────────┘
          │                          │                          │
          └──────────────────────────┼──────────────────────────┘
                                     │
                         ┌───────────▼───────────┐
                         │      pyHanko Core     │
                         │  (PAdES Implementation)│
                         └───────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                         SIGNING FLOW (CRITICAL)                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  1. INPUT                                                                   │
│     ├── Original PDF                                                        │
│     ├── Signature Image (PNG, clean, NO text)                               │
│     └── Position coordinates                                                │
│                                                                             │
│  2. VISUAL EMBEDDING (PyMuPDF)                                              │
│     ├── Open PDF                                                            │
│     ├── Insert signature image at coordinates                               │
│     ├── ⚠️ NO DATE, NO TIMESTAMP, NO TEXT ADDED                            │
│     └── Save as temp PDF                                                    │
│                                                                             │
│  3. CRYPTOGRAPHIC SIGNING (pyHanko)                                         │
│     ├── Load signing certificate (server-side)                              │
│     ├── Create PAdES-B signature                                            │
│     ├── Embed certificate in PDF                                            │
│     ├── Add invisible signature field                                       │
│     ├── Optionally add RFC 3161 timestamp                                   │
│     └── Save final signed PDF                                               │
│                                                                             │
│  4. OUTPUT                                                                  │
│     ├── Signed PDF (visually: only signature image)                         │
│     ├── Crypto metadata: INSIDE PDF /ByteRange                              │
│     └── Audit trail: separate JSON (not in PDF)                             │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 6.2 Реализация (crypto_engine.py)

```python
"""
DASHKA SIGN EASY - Crypto Engine
PAdES Baseline-B signing with CLEAN visual signatures (no date/metadata)
"""

import io
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional
from dataclasses import dataclass

import fitz  # PyMuPDF
from PIL import Image
from pyhanko.sign import signers, fields
from pyhanko.sign.general import load_cert_from_pemder
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.sign.fields import SigFieldSpec
from pyhanko_certvalidator import ValidationContext
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.hazmat.backends import default_backend


@dataclass
class SignaturePosition:
    """Position for signature on PDF page"""
    page: int  # 1-indexed
    x: float   # 0-1 relative to page width
    y: float   # 0-1 relative to page height
    width: float
    height: float


@dataclass
class SigningResult:
    """Result of signing operation"""
    signed_pdf: bytes
    checksum_sha256: str
    signed_at: datetime
    certificate_info: dict
    audit_data: dict


class CryptoEngine:
    """
    DASHKA SIGN Crypto Engine
    
    Key principle: Visual signature is CLEAN (no dates, no metadata).
    All cryptographic data is embedded INSIDE PDF structure (PAdES).
    """
    
    def __init__(
        self,
        cert_path: str,
        key_path: str,
        key_password: str,
        ca_cert_path: Optional[str] = None
    ):
        self.cert_path = Path(cert_path)
        self.key_path = Path(key_path)
        self.key_password = key_password.encode()
        self.ca_cert_path = Path(ca_cert_path) if ca_cert_path else None
        
        # Load signing credentials
        self._load_credentials()
    
    def _load_credentials(self):
        """Load signing certificate and private key"""
        # Load certificate
        with open(self.cert_path, 'rb') as f:
            self.cert = load_cert_from_pemder(f.read())
        
        # Create signer using pyHanko
        self.signer = signers.SimpleSigner.load(
            key_file=str(self.key_path),
            cert_file=str(self.cert_path),
            key_passphrase=self.key_password,
            # CA chain for validation
            ca_chain_files=[str(self.ca_cert_path)] if self.ca_cert_path else None
        )
    
    def embed_visual_signature(
        self,
        pdf_bytes: bytes,
        signature_image: bytes,
        positions: list[SignaturePosition]
    ) -> bytes:
        """
        Embed visual signature image into PDF.
        
        ⚠️ CRITICAL: This adds ONLY the image. NO date, NO text, NO metadata.
        The image appears exactly as provided - clean signature only.
        """
        # Open PDF with PyMuPDF
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        
        # Load signature image
        img = Image.open(io.BytesIO(signature_image))
        
        # Ensure PNG format with transparency
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Save to bytes for embedding
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='PNG')
        img_bytes = img_buffer.getvalue()
        
        for pos in positions:
            page_idx = pos.page - 1  # Convert to 0-indexed
            
            if page_idx >= len(doc):
                raise ValueError(f"Page {pos.page} does not exist in document")
            
            page = doc[page_idx]
            page_rect = page.rect
            
            # Calculate absolute coordinates from relative (0-1)
            x0 = pos.x * page_rect.width
            y0 = pos.y * page_rect.height
            x1 = x0 + (pos.width * page_rect.width)
            y1 = y0 + (pos.height * page_rect.height)
            
            # Create rectangle for signature
            sig_rect = fitz.Rect(x0, y0, x1, y1)
            
            # Insert image - CLEAN, no additional elements
            page.insert_image(
                sig_rect,
                stream=img_bytes,
                keep_proportion=True
            )
        
        # Save modified PDF
        output = io.BytesIO()
        doc.save(output)
        doc.close()
        
        return output.getvalue()
    
    def sign_pdf_pades(
        self,
        pdf_bytes: bytes,
        signer_info: dict,
        add_timestamp: bool = False
    ) -> SigningResult:
        """
        Apply PAdES Baseline-B cryptographic signature.
        
        This creates an INVISIBLE signature field containing:
        - Digital signature
        - Signing certificate
        - Timestamp (optional)
        
        The visual appearance of the PDF is NOT changed by this step.
        Visual signature should be added BEFORE this using embed_visual_signature().
        """
        signed_at = datetime.now(timezone.utc)
        
        # Prepare PDF for signing
        pdf_buffer = io.BytesIO(pdf_bytes)
        writer = IncrementalPdfFileWriter(pdf_buffer)
        
        # Create invisible signature field
        # Using name that won't be displayed
        sig_field_spec = SigFieldSpec(
            sig_field_name='DashkaSign_Signature',
            on_page=0,  # First page
            # Empty box = invisible
            box=(0, 0, 0, 0)
        )
        
        # Add signature field
        fields.append_signature_field(writer, sig_field_spec)
        
        # Configure signature metadata (embedded in PDF, NOT visible)
        signature_meta = signers.PdfSignatureMetadata(
            field_name='DashkaSign_Signature',
            md_algorithm='sha256',
            # Reason and location are stored in PDF metadata, not visible on page
            reason=f"Signed via DASHKA SIGN EASY",
            location="EU",
            # Signer name for certificate
            name=signer_info.get('name', 'DASHKA SIGN User'),
            # PAdES-B level
            subfilter=fields.SigSeedSubFilter.PADES,
        )
        
        # Perform signing
        output = io.BytesIO()
        
        signers.sign_pdf(
            writer,
            signature_meta,
            signer=self.signer,
            output=output,
            # Add timestamp if requested (TSA server)
            timestamper=None  # Can add RFC 3161 TSA here
        )
        
        signed_pdf = output.getvalue()
        
        # Calculate checksum
        checksum = hashlib.sha256(signed_pdf).hexdigest()
        
        # Prepare audit data (stored separately, NOT in PDF)
        audit_data = {
            'signed_at': signed_at.isoformat(),
            'signer_email': signer_info.get('email'),
            'signer_name': signer_info.get('name'),
            'signer_ip': signer_info.get('ip_address'),
            'user_agent': signer_info.get('user_agent'),
            'document_checksum': checksum,
            'signature_type': 'PAdES-B',
            'certificate_subject': str(self.cert.subject),
            'certificate_issuer': str(self.cert.issuer),
            'certificate_serial': str(self.cert.serial_number),
        }
        
        return SigningResult(
            signed_pdf=signed_pdf,
            checksum_sha256=checksum,
            signed_at=signed_at,
            certificate_info={
                'subject': str(self.cert.subject),
                'issuer': str(self.cert.issuer),
                'valid_from': self.cert.not_valid_before.isoformat(),
                'valid_to': self.cert.not_valid_after.isoformat(),
            },
            audit_data=audit_data
        )
    
    def sign_document(
        self,
        pdf_bytes: bytes,
        signature_image: bytes,
        positions: list[SignaturePosition],
        signer_info: dict,
        add_timestamp: bool = False
    ) -> SigningResult:
        """
        Complete signing workflow:
        1. Embed visual signature (clean image only)
        2. Apply PAdES cryptographic signature
        
        Returns signed PDF with:
        - Visual: Clean signature image at specified positions
        - Crypto: PAdES-B signature embedded in PDF structure
        """
        # Step 1: Embed visual signature
        pdf_with_visual = self.embed_visual_signature(
            pdf_bytes=pdf_bytes,
            signature_image=signature_image,
            positions=positions
        )
        
        # Step 2: Apply cryptographic signature
        result = self.sign_pdf_pades(
            pdf_bytes=pdf_with_visual,
            signer_info=signer_info,
            add_timestamp=add_timestamp
        )
        
        return result
    
    @staticmethod
    def verify_signature(pdf_bytes: bytes) -> dict:
        """Verify PAdES signature in PDF"""
        from pyhanko.sign.validation import validate_pdf_signature
        from pyhanko.pdf_utils.reader import PdfFileReader
        
        reader = PdfFileReader(io.BytesIO(pdf_bytes))
        
        results = []
        for sig in reader.embedded_signatures:
            status = validate_pdf_signature(sig)
            results.append({
                'field_name': sig.field_name,
                'valid': status.bottom_line,
                'signer': str(status.signing_cert.subject) if status.signing_cert else None,
                'signed_at': status.signer_reported_dt.isoformat() if status.signer_reported_dt else None,
                'coverage': status.coverage.name,
                'modification_level': status.modification_level.name if status.modification_level else None,
            })
        
        return {
            'signatures_found': len(results),
            'signatures': results,
            'document_valid': all(r['valid'] for r in results)
        }


# ============ SIGNATURE IMAGE GENERATOR ============

class SignatureImageGenerator:
    """Generate signature images from various inputs"""
    
    @staticmethod
    def from_drawing(drawing_data: str) -> bytes:
        """
        Convert canvas drawing data to clean PNG.
        Input: Base64 encoded PNG from frontend canvas
        Output: Clean PNG bytes (transparent background)
        """
        import base64
        
        # Decode base64
        img_data = base64.b64decode(drawing_data.split(',')[1] if ',' in drawing_data else drawing_data)
        
        # Open and ensure transparent background
        img = Image.open(io.BytesIO(img_data))
        
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Optimize size
        # Maintain aspect ratio, max 500px width
        if img.width > 500:
            ratio = 500 / img.width
            new_size = (500, int(img.height * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # Save to bytes
        output = io.BytesIO()
        img.save(output, format='PNG', optimize=True)
        return output.getvalue()
    
    @staticmethod
    def from_text(
        text: str,
        font_family: str = "cursive",
        font_size: int = 48,
        color: str = "#000080"  # Navy blue
    ) -> bytes:
        """
        Generate signature image from text.
        Uses handwriting-style font.
        """
        from PIL import ImageDraw, ImageFont
        
        # Create image with transparent background
        # Estimate size based on text
        temp_img = Image.new('RGBA', (1, 1), (255, 255, 255, 0))
        draw = ImageDraw.Draw(temp_img)
        
        # Try to load a cursive font, fallback to default
        try:
            # Common cursive fonts on Linux
            font_paths = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            ]
            font = None
            for path in font_paths:
                if Path(path).exists():
                    font = ImageFont.truetype(path, font_size)
                    break
            if not font:
                font = ImageFont.load_default()
        except:
            font = ImageFont.load_default()
        
        # Calculate text size
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Create properly sized image
        padding = 20
        img = Image.new('RGBA', (text_width + padding * 2, text_height + padding * 2), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        
        # Parse color
        if color.startswith('#'):
            r = int(color[1:3], 16)
            g = int(color[3:5], 16)
            b = int(color[5:7], 16)
            color_tuple = (r, g, b, 255)
        else:
            color_tuple = (0, 0, 128, 255)  # Default navy
        
        # Draw text
        draw.text((padding, padding), text, font=font, fill=color_tuple)
        
        # Save to bytes
        output = io.BytesIO()
        img.save(output, format='PNG', optimize=True)
        return output.getvalue()
    
    @staticmethod
    def from_upload(image_data: bytes) -> bytes:
        """
        Process uploaded signature image.
        Ensures transparent background and proper format.
        """
        img = Image.open(io.BytesIO(image_data))
        
        # Convert to RGBA for transparency support
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Remove white background (make transparent)
        data = img.getdata()
        new_data = []
        for item in data:
            # If pixel is white-ish, make transparent
            if item[0] > 240 and item[1] > 240 and item[2] > 240:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)
        img.putdata(new_data)
        
        # Resize if too large
        if img.width > 500:
            ratio = 500 / img.width
            new_size = (500, int(img.height * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # Save to bytes
        output = io.BytesIO()
        img.save(output, format='PNG', optimize=True)
        return output.getvalue()
```

### 6.3 Генерация сертификатов

```python
"""
Certificate generation for DASHKA SIGN
Server-side certificate authority for user signatures
"""

from datetime import datetime, timedelta
from cryptography import x509
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend


class CertificateAuthority:
    """
    DASHKA SIGN Certificate Authority
    
    Creates certificates for:
    1. Server signing (main CA)
    2. User delegated signing (per-user certs)
    """
    
    def __init__(self, ca_cert_path: str, ca_key_path: str, ca_key_password: str):
        self.ca_cert_path = ca_cert_path
        self.ca_key_path = ca_key_path
        self.ca_key_password = ca_key_password.encode()
        self._load_ca()
    
    def _load_ca(self):
        """Load CA certificate and key"""
        with open(self.ca_cert_path, 'rb') as f:
            self.ca_cert = x509.load_pem_x509_certificate(f.read())
        
        with open(self.ca_key_path, 'rb') as f:
            self.ca_key = serialization.load_pem_private_key(
                f.read(),
                password=self.ca_key_password,
                backend=default_backend()
            )
    
    @staticmethod
    def generate_root_ca(
        common_name: str = "DASHKA SIGN Root CA",
        organization: str = "DASHKA SIGN EASY",
        country: str = "DE",
        validity_years: int = 10
    ) -> tuple[bytes, bytes]:
        """
        Generate root CA certificate and key.
        Run once during initial setup.
        
        Returns: (cert_pem, key_pem)
        """
        # Generate key pair
        key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=4096,
            backend=default_backend()
        )
        
        # Build certificate
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, country),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, organization),
            x509.NameAttribute(NameOID.COMMON_NAME, common_name),
        ])
        
        cert = (
            x509.CertificateBuilder()
            .subject_name(subject)
            .issuer_name(issuer)
            .public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.utcnow())
            .not_valid_after(datetime.utcnow() + timedelta(days=365 * validity_years))
            .add_extension(
                x509.BasicConstraints(ca=True, path_length=1),
                critical=True
            )
            .add_extension(
                x509.KeyUsage(
                    digital_signature=True,
                    key_cert_sign=True,
                    crl_sign=True,
                    key_encipherment=False,
                    content_commitment=False,
                    data_encipherment=False,
                    key_agreement=False,
                    encipher_only=False,
                    decipher_only=False
                ),
                critical=True
            )
            .sign(key, hashes.SHA256(), default_backend())
        )
        
        # Serialize
        cert_pem = cert.public_bytes(serialization.Encoding.PEM)
        key_pem = key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.BestAvailableEncryption(b'dashka-ca-password')
        )
        
        return cert_pem, key_pem
    
    def generate_signing_certificate(
        self,
        common_name: str,
        email: str,
        validity_days: int = 365
    ) -> tuple[bytes, bytes]:
        """
        Generate user signing certificate signed by CA.
        
        Returns: (cert_pem, key_pem)
        """
        # Generate key for user
        user_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        
        # Build user certificate
        subject = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "DE"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "DASHKA SIGN EASY"),
            x509.NameAttribute(NameOID.COMMON_NAME, common_name),
            x509.NameAttribute(NameOID.EMAIL_ADDRESS, email),
        ])
        
        cert = (
            x509.CertificateBuilder()
            .subject_name(subject)
            .issuer_name(self.ca_cert.subject)
            .public_key(user_key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.utcnow())
            .not_valid_after(datetime.utcnow() + timedelta(days=validity_days))
            .add_extension(
                x509.BasicConstraints(ca=False, path_length=None),
                critical=True
            )
            .add_extension(
                x509.KeyUsage(
                    digital_signature=True,
                    content_commitment=True,  # Non-repudiation
                    key_encipherment=False,
                    data_encipherment=False,
                    key_agreement=False,
                    key_cert_sign=False,
                    crl_sign=False,
                    encipher_only=False,
                    decipher_only=False
                ),
                critical=True
            )
            .add_extension(
                x509.ExtendedKeyUsage([
                    ExtendedKeyUsageOID.EMAIL_PROTECTION,
                    x509.ObjectIdentifier("1.3.6.1.4.1.311.10.3.12"),  # Document signing
                ]),
                critical=False
            )
            .sign(self.ca_key, hashes.SHA256(), default_backend())
        )
        
        # Serialize
        cert_pem = cert.public_bytes(serialization.Encoding.PEM)
        key_pem = user_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()  # Will be stored encrypted in DB
        )
        
        return cert_pem, key_pem
```

---

## 7. Frontend спецификация

### 7.1 Структура проекта Next.js 15

```
dashka-sign-frontend/
├── app/
│   ├── layout.tsx              # Root layout
│   ├── page.tsx                # Landing page
│   ├── globals.css             # Global styles
│   │
│   ├── (auth)/
│   │   ├── login/
│   │   │   └── page.tsx
│   │   ├── register/
│   │   │   └── page.tsx
│   │   └── layout.tsx
│   │
│   ├── (dashboard)/
│   │   ├── layout.tsx          # Dashboard layout with sidebar
│   │   ├── page.tsx            # Dashboard home
│   │   ├── documents/
│   │   │   ├── page.tsx        # Document list
│   │   │   └── [id]/
│   │   │       └── page.tsx    # Document detail
│   │   ├── sign/
│   │   │   └── [id]/
│   │   │       └── page.tsx    # Signing workspace
│   │   ├── signatures/
│   │   │   └── page.tsx        # Saved signatures
│   │   ├── stamps/
│   │   │   └── page.tsx        # Stamps management
│   │   ├── settings/
│   │   │   └── page.tsx
│   │   └── billing/
│   │       └── page.tsx
│   │
│   ├── invite/
│   │   └── [token]/
│   │       └── page.tsx        # Public signing via invite
│   │
│   └── api/
│       └── [...proxy]/
│           └── route.ts        # API proxy (optional)
│
├── components/
│   ├── ui/                     # shadcn/ui components
│   │   ├── button.tsx
│   │   ├── input.tsx
│   │   ├── card.tsx
│   │   ├── dialog.tsx
│   │   └── ...
│   │
│   ├── layout/
│   │   ├── Header.tsx
│   │   ├── Sidebar.tsx
│   │   ├── Footer.tsx
│   │   └── MobileNav.tsx
│   │
│   ├── auth/
│   │   ├── LoginForm.tsx
│   │   ├── RegisterForm.tsx
│   │   └── OAuthButtons.tsx
│   │
│   ├── documents/
│   │   ├── DocumentList.tsx
│   │   ├── DocumentCard.tsx
│   │   ├── UploadZone.tsx
│   │   └── DocumentPreview.tsx
│   │
│   ├── signing/
│   │   ├── PDFViewer.tsx       # pdf.js wrapper
│   │   ├── SignatureCanvas.tsx # Fabric.js drawing
│   │   ├── SignaturePad.tsx    # Signature input modal
│   │   ├── SignaturePositioner.tsx  # Drag & drop placement
│   │   ├── TextSignature.tsx   # Text-based signature
│   │   └── StampSelector.tsx
│   │
│   └── billing/
│       ├── PlanSelector.tsx
│       └── UsageDisplay.tsx
│
├── lib/
│   ├── api.ts                  # API client (fetch wrapper)
│   ├── auth.ts                 # Auth utilities
│   ├── pdf.ts                  # PDF.js utilities
│   └── utils.ts                # General utilities
│
├── hooks/
│   ├── useAuth.ts
│   ├── useDocuments.ts
│   ├── usePDF.ts
│   └── useSignature.ts
│
├── stores/
│   ├── authStore.ts            # Zustand store
│   └── documentStore.ts
│
├── types/
│   ├── api.ts
│   ├── document.ts
│   └── user.ts
│
├── public/
│   ├── fonts/
│   └── images/
│
├── tailwind.config.ts
├── next.config.js
├── package.json
└── tsconfig.json
```

### 7.2 Ключевые компоненты

#### SignatureCanvas.tsx (Fabric.js)

```tsx
'use client';

import { useEffect, useRef, useState } from 'react';
import { fabric } from 'fabric';
import { Button } from '@/components/ui/button';
import { Eraser, Undo, Download, Trash2 } from 'lucide-react';

interface SignatureCanvasProps {
  onSave: (dataUrl: string) => void;
  width?: number;
  height?: number;
}

export function SignatureCanvas({ 
  onSave, 
  width = 500, 
  height = 200 
}: SignatureCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const fabricRef = useRef<fabric.Canvas | null>(null);
  const [isEmpty, setIsEmpty] = useState(true);

  useEffect(() => {
    if (!canvasRef.current) return;

    // Initialize Fabric.js canvas
    const canvas = new fabric.Canvas(canvasRef.current, {
      isDrawingMode: true,
      width,
      height,
      backgroundColor: 'transparent',
    });

    // Configure brush
    canvas.freeDrawingBrush.color = '#000080'; // Navy blue
    canvas.freeDrawingBrush.width = 2;
    canvas.freeDrawingBrush.shadowColor = 'transparent';

    // Track drawing
    canvas.on('path:created', () => {
      setIsEmpty(false);
    });

    fabricRef.current = canvas;

    return () => {
      canvas.dispose();
    };
  }, [width, height]);

  const handleClear = () => {
    fabricRef.current?.clear();
    setIsEmpty(true);
  };

  const handleUndo = () => {
    const canvas = fabricRef.current;
    if (!canvas) return;
    
    const objects = canvas.getObjects();
    if (objects.length > 0) {
      canvas.remove(objects[objects.length - 1]);
      if (objects.length === 1) setIsEmpty(true);
    }
  };

  const handleSave = () => {
    const canvas = fabricRef.current;
    if (!canvas || isEmpty) return;

    // Get data URL with transparent background
    const dataUrl = canvas.toDataURL({
      format: 'png',
      multiplier: 2, // Higher resolution
    });

    onSave(dataUrl);
  };

  return (
    <div className="flex flex-col gap-4">
      {/* Canvas container with border */}
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-2 bg-white">
        <canvas ref={canvasRef} />
      </div>

      {/* Controls */}
      <div className="flex justify-between">
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={handleUndo}>
            <Undo className="w-4 h-4 mr-1" />
            Отменить
          </Button>
          <Button variant="outline" size="sm" onClick={handleClear}>
            <Trash2 className="w-4 h-4 mr-1" />
            Очистить
          </Button>
        </div>

        <Button 
          onClick={handleSave} 
          disabled={isEmpty}
          className="bg-solar-blue hover:bg-solar-blue-dark"
        >
          <Download className="w-4 h-4 mr-1" />
          Сохранить подпись
        </Button>
      </div>
    </div>
  );
}
```

#### PDFViewer.tsx (pdf.js + signature placement)

```tsx
'use client';

import { useEffect, useRef, useState } from 'react';
import * as pdfjsLib from 'pdfjs-dist';
import { fabric } from 'fabric';

// Set worker path
pdfjsLib.GlobalWorkerOptions.workerSrc = '/pdf.worker.min.js';

interface SignaturePosition {
  page: number;
  x: number;
  y: number;
  width: number;
  height: number;
}

interface PDFViewerProps {
  url: string;
  signatureImage?: string;
  onPositionChange?: (positions: SignaturePosition[]) => void;
  readOnly?: boolean;
}

export function PDFViewer({
  url,
  signatureImage,
  onPositionChange,
  readOnly = false,
}: PDFViewerProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [pdf, setPdf] = useState<pdfjsLib.PDFDocumentProxy | null>(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(0);
  const [scale, setScale] = useState(1.5);
  const canvasRefs = useRef<Map<number, fabric.Canvas>>(new Map());
  const [positions, setPositions] = useState<SignaturePosition[]>([]);

  // Load PDF
  useEffect(() => {
    const loadPDF = async () => {
      const loadingTask = pdfjsLib.getDocument(url);
      const pdfDoc = await loadingTask.promise;
      setPdf(pdfDoc);
      setTotalPages(pdfDoc.numPages);
    };
    loadPDF();
  }, [url]);

  // Render page
  useEffect(() => {
    if (!pdf || !containerRef.current) return;

    const renderPage = async (pageNum: number) => {
      const page = await pdf.getPage(pageNum);
      const viewport = page.getViewport({ scale });

      // Create canvas for PDF rendering
      const pdfCanvas = document.createElement('canvas');
      const context = pdfCanvas.getContext('2d')!;
      pdfCanvas.height = viewport.height;
      pdfCanvas.width = viewport.width;

      await page.render({
        canvasContext: context,
        viewport,
      }).promise;

      // Create Fabric canvas for overlay (signatures)
      const container = containerRef.current!;
      container.innerHTML = '';
      
      const wrapper = document.createElement('div');
      wrapper.style.position = 'relative';
      wrapper.style.width = `${viewport.width}px`;
      wrapper.style.height = `${viewport.height}px`;

      // PDF as background
      const bgImg = document.createElement('img');
      bgImg.src = pdfCanvas.toDataURL();
      bgImg.style.position = 'absolute';
      bgImg.style.top = '0';
      bgImg.style.left = '0';
      wrapper.appendChild(bgImg);

      // Fabric overlay for signatures
      const overlayCanvas = document.createElement('canvas');
      overlayCanvas.id = `fabric-page-${pageNum}`;
      wrapper.appendChild(overlayCanvas);
      container.appendChild(wrapper);

      const fabricCanvas = new fabric.Canvas(overlayCanvas, {
        width: viewport.width,
        height: viewport.height,
        selection: !readOnly,
      });

      canvasRefs.current.set(pageNum, fabricCanvas);

      // Add signature image if provided
      if (signatureImage && !readOnly) {
        fabric.Image.fromURL(signatureImage, (img) => {
          img.set({
            left: 100,
            top: viewport.height - 150,
            scaleX: 0.5,
            scaleY: 0.5,
            hasControls: true,
            hasBorders: true,
          });

          fabricCanvas.add(img);

          // Track position changes
          img.on('modified', () => {
            updatePositions(pageNum, img, viewport);
          });

          updatePositions(pageNum, img, viewport);
        });
      }
    };

    renderPage(currentPage);
  }, [pdf, currentPage, scale, signatureImage, readOnly]);

  const updatePositions = (
    page: number, 
    obj: fabric.Object, 
    viewport: { width: number; height: number }
  ) => {
    const pos: SignaturePosition = {
      page,
      x: (obj.left || 0) / viewport.width,
      y: (obj.top || 0) / viewport.height,
      width: ((obj.width || 0) * (obj.scaleX || 1)) / viewport.width,
      height: ((obj.height || 0) * (obj.scaleY || 1)) / viewport.height,
    };

    setPositions((prev) => {
      const newPositions = prev.filter((p) => p.page !== page);
      newPositions.push(pos);
      onPositionChange?.(newPositions);
      return newPositions;
    });
  };

  return (
    <div className="flex flex-col gap-4">
      {/* Controls */}
      <div className="flex justify-between items-center p-4 bg-gray-50 rounded-lg">
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
            disabled={currentPage === 1}
          >
            ← Назад
          </Button>
          <span className="px-4 py-2">
            Страница {currentPage} из {totalPages}
          </span>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
            disabled={currentPage === totalPages}
          >
            Вперёд →
          </Button>
        </div>

        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={() => setScale((s) => s - 0.25)}>
            −
          </Button>
          <span className="px-2 py-2">{Math.round(scale * 100)}%</span>
          <Button variant="outline" size="sm" onClick={() => setScale((s) => s + 0.25)}>
            +
          </Button>
        </div>
      </div>

      {/* PDF Container */}
      <div 
        ref={containerRef}
        className="border rounded-lg overflow-auto bg-gray-100 p-4 flex justify-center"
        style={{ maxHeight: '70vh' }}
      />
    </div>
  );
}
```

---

## 8. UI/UX прототип

### 8.1 Цветовая палитра (Solar Design System)

```css
/* Solar Color Palette */
:root {
  /* Primary - Solar Blue */
  --solar-blue-50: #e6f4ff;
  --solar-blue-100: #bae3ff;
  --solar-blue-200: #7cc4fa;
  --solar-blue-300: #47a9f5;
  --solar-blue-400: #2196f3;  /* Primary */
  --solar-blue-500: #1976d2;
  --solar-blue-600: #1565c0;
  --solar-blue-700: #0d47a1;
  
  /* Accent - Solar Yellow */
  --solar-yellow-400: #ffca28;
  --solar-yellow-500: #ffc107;
  
  /* Neutral */
  --solar-gray-50: #fafafa;
  --solar-gray-100: #f5f5f5;
  --solar-gray-200: #eeeeee;
  --solar-gray-300: #e0e0e0;
  --solar-gray-400: #bdbdbd;
  --solar-gray-500: #9e9e9e;
  --solar-gray-600: #757575;
  --solar-gray-700: #616161;
  --solar-gray-800: #424242;
  --solar-gray-900: #212121;
  
  /* Semantic */
  --solar-success: #4caf50;
  --solar-warning: #ff9800;
  --solar-error: #f44336;
  
  /* Background */
  --bg-primary: #ffffff;
  --bg-secondary: var(--solar-gray-50);
  --bg-card: #ffffff;
}
```

### 8.2 Экраны приложения

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DASHKA SIGN EASY - SCREENS                          │
└─────────────────────────────────────────────────────────────────────────────┘

╔═══════════════════════════════════════════════════════════════════════════╗
║  SCREEN 1: LANDING PAGE                                                    ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║  ┌─────────────────────────────────────────────────────────────────────┐  ║
║  │ DASHKA SIGN ✨                      [Войти]  [Регистрация]          │  ║
║  └─────────────────────────────────────────────────────────────────────┘  ║
║                                                                            ║
║                    ╔══════════════════════════════════╗                    ║
║                    ║                                  ║                    ║
║                    ║    Подписывайте документы        ║                    ║
║                    ║    быстро, безопасно, дёшево     ║                    ║
║                    ║                                  ║                    ║
║                    ║    [Drag & Drop PDF здесь]       ║                    ║
║                    ║           или                    ║                    ║
║                    ║    [📁 Выбрать файл]             ║                    ║
║                    ║                                  ║                    ║
║                    ╚══════════════════════════════════╝                    ║
║                                                                            ║
║     ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                 ║
║     │ 🔒 PAdES    │    │ 🇪🇺 eIDAS   │    │ 💶 5€/мес  │                 ║
║     │ Криптоподп. │    │ Совместим   │    │ Безлимит   │                 ║
║     └─────────────┘    └─────────────┘    └─────────────┘                 ║
║                                                                            ║
╚═══════════════════════════════════════════════════════════════════════════╝


╔═══════════════════════════════════════════════════════════════════════════╗
║  SCREEN 2: DASHBOARD                                                       ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║  ┌────────────────────────────────────────────────────────────────────┐   ║
║  │ DASHKA SIGN ✨           🔍 Поиск...            [Leanid] ▼         │   ║
║  └────────────────────────────────────────────────────────────────────┘   ║
║                                                                            ║
║  ┌──────────┐  ┌─────────────────────────────────────────────────────┐    ║
║  │          │  │                                                     │    ║
║  │ 🏠 Главная│  │  ╔═══════════════════════════════════════════════╗ │    ║
║  │          │  │  ║  Drag & Drop ваши документы сюда              ║ │    ║
║  │ 📄 Доки   │  │  ║              📁                               ║ │    ║
║  │          │  │  ║  [Загрузить PDF]                              ║ │    ║
║  │ ✍️  Подписи│  │  ╚═══════════════════════════════════════════════╝ │    ║
║  │          │  │                                                     │    ║
║  │ 🔖 Штампы │  │  Недавние документы                                │    ║
║  │          │  │  ┌─────────────────────────────────────────────┐   │    ║
║  │ 💳 Оплата │  │  │ 📄 Contract_2025.pdf    ✅ Подписан   [👁]  │   │    ║
║  │          │  │  │ 📄 NDA_Draft.pdf        ⏳ Ожидает    [👁]  │   │    ║
║  │ ⚙️  Настр. │  │  │ 📄 Invoice_123.pdf     📝 Черновик  [👁]  │   │    ║
║  │          │  │  └─────────────────────────────────────────────┘   │    ║
║  └──────────┘  └─────────────────────────────────────────────────────┘    ║
║                                                                            ║
╚═══════════════════════════════════════════════════════════════════════════╝


╔═══════════════════════════════════════════════════════════════════════════╗
║  SCREEN 3: SIGNING WORKSPACE                                               ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║  ┌────────────────────────────────────────────────────────────────────┐   ║
║  │ ← Назад     Contract_2025.pdf                    [💾 Сохранить]   │   ║
║  └────────────────────────────────────────────────────────────────────┘   ║
║                                                                            ║
║  ┌──────────────────────────────────┐  ┌─────────────────────────────┐    ║
║  │                                  │  │  🛠 ИНСТРУМЕНТЫ             │    ║
║  │   ┌─────────────────────────┐    │  │                             │    ║
║  │   │                         │    │  │  [✍️  Моя подпись]          │    ║
║  │   │      PDF PREVIEW        │    │  │                             │    ║
║  │   │                         │    │  │  [📝 Текстовая подпись]     │    ║
║  │   │   Страница 1 / 5        │    │  │                             │    ║
║  │   │                         │    │  │  [🔖 Добавить штамп]        │    ║
║  │   │   ┌──────────────────┐  │    │  │                             │    ║
║  │   │   │  [Подпись тут]   │  │    │  │  [📅 Добавить дату]*       │    ║
║  │   │   │   ↕️ ↔️ resize    │  │    │  │  * опционально              │    ║
║  │   │   └──────────────────┘  │    │  │                             │    ║
║  │   │                         │    │  ├─────────────────────────────┤    ║
║  │   └─────────────────────────┘    │  │  📧 ОТПРАВИТЬ НА ПОДПИСЬ   │    ║
║  │                                  │  │                             │    ║
║  │   [← Пред]  ●○○○○  [След →]      │  │  Email: [_______________]  │    ║
║  │                                  │  │  [📨 Отправить ссылку]     │    ║
║  └──────────────────────────────────┘  └─────────────────────────────┘    ║
║                                                                            ║
║                          [✅ ПОДПИСАТЬ ДОКУМЕНТ]                           ║
║                                                                            ║
╚═══════════════════════════════════════════════════════════════════════════╝


╔═══════════════════════════════════════════════════════════════════════════╗
║  SCREEN 4: SIGNATURE PAD MODAL                                             ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║         ╔══════════════════════════════════════════════════════╗           ║
║         ║  ✍️  Создать подпись                           [✕]  ║           ║
║         ╠══════════════════════════════════════════════════════╣           ║
║         ║                                                      ║           ║
║         ║  [Нарисовать] [Текст] [Загрузить]                   ║           ║
║         ║  ─────────────────────────────────────────────────  ║           ║
║         ║                                                      ║           ║
║         ║  ┌────────────────────────────────────────────────┐ ║           ║
║         ║  │                                                │ ║           ║
║         ║  │          ~ Рисуйте здесь ~                     │ ║           ║
║         ║  │                                                │ ║           ║
║         ║  │            _____/\___                          │ ║           ║
║         ║  │           /          \                         │ ║           ║
║         ║  │                                                │ ║           ║
║         ║  └────────────────────────────────────────────────┘ ║           ║
║         ║                                                      ║           ║
║         ║  Цвет: [🔵] [⚫] [🔴]     [🗑 Очистить]              ║           ║
║         ║                                                      ║           ║
║         ║  ☐ Сохранить для будущего использования             ║           ║
║         ║                                                      ║           ║
║         ║              [Отмена]  [✅ Применить]                ║           ║
║         ╚══════════════════════════════════════════════════════╝           ║
║                                                                            ║
╚═══════════════════════════════════════════════════════════════════════════╝
```

---

## 9. Инфраструктура и деплой

### 9.1 Сравнение провайдеров

| Провайдер | Backend | DB | Storage | Цена/мес (est.) |
|-----------|---------|----|---------|-----------------| 
| **Fly.io** | ✅ Machines | Postgres (Fly) | R2 | ~$15-25 |
| **Railway** | ✅ Containers | Postgres | R2 | ~$20-30 |
| **Render** | ✅ Web Services | Postgres | R2 | ~$20-30 |
| **AWS (ECS)** | ✅ Fargate | RDS | S3 | ~$50-100 |
| **Vercel + ext** | Frontend only | Neon | R2 | ~$25-40 |

### ✅ РЕКОМЕНДАЦИЯ: **Fly.io + Neon + Cloudflare R2**

**Обоснование:**
1. **Fly.io** — быстрый старт, автоскейлинг, EU регионы (fra/ams)
2. **Neon** — serverless Postgres, бесплатный tier, автоматический бэкап
3. **Cloudflare R2** — S3-совместимый, БЕЗ egress费用 (критично для PDF!)
4. **Cloudflare** — CDN, WAF, DNS

### 9.2 Архитектура деплоя

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        DEPLOYMENT ARCHITECTURE                              │
└─────────────────────────────────────────────────────────────────────────────┘

                          ┌──────────────────┐
                          │    DNS/CDN       │
                          │   Cloudflare     │
                          │  dashkasign.eu   │
                          └────────┬─────────┘
                                   │
                    ┌──────────────┴──────────────┐
                    │                             │
            ┌───────▼───────┐            ┌───────▼───────┐
            │   Frontend    │            │    Backend    │
            │   Vercel      │            │    Fly.io     │
            │  (Next.js)    │            │   (FastAPI)   │
            │               │            │   Frankfurt   │
            │  app.dashka   │            │  api.dashka   │
            │   sign.eu     │            │   sign.eu     │
            └───────────────┘            └───────┬───────┘
                                                 │
                         ┌───────────────────────┼───────────────────────┐
                         │                       │                       │
                  ┌──────▼──────┐         ┌──────▼──────┐         ┌──────▼──────┐
                  │  PostgreSQL │         │    Redis    │         │  Cloudflare │
                  │    Neon     │         │   Upstash   │         │     R2      │
                  │ (Frankfurt) │         │ (Frankfurt) │         │  (EU West)  │
                  └─────────────┘         └─────────────┘         └─────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│                           CI/CD PIPELINE                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   GitHub Repository                                                         │
│         │                                                                   │
│         ├── /frontend (Next.js)                                            │
│         │       └── Push to main → Vercel auto-deploy                      │
│         │                                                                   │
│         └── /backend (FastAPI)                                             │
│                 └── Push to main → GitHub Actions                          │
│                         │                                                   │
│                         ├── Run tests (pytest)                             │
│                         ├── Build Docker image                             │
│                         ├── Push to GitHub Container Registry              │
│                         └── Deploy to Fly.io                               │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 9.3 Docker конфигурация

```dockerfile
# Dockerfile (Backend)
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for crypto
RUN apt-get update && apt-get install -y \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY pyproject.toml .
RUN pip install --no-cache-dir .

# Copy application
COPY app/ app/

# Run with uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# fly.toml
app = "dashka-sign-api"
primary_region = "fra"  # Frankfurt

[build]
  dockerfile = "Dockerfile"

[env]
  PORT = "8000"

[http_service]
  internal_port = 8000
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 1

[[vm]]
  cpu_kind = "shared"
  cpus = 1
  memory_mb = 512
```

---

## 10. Тарифная модель

### 10.1 Структура тарифов

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DASHKA SIGN PRICING                                 │
│                      "Социальная миссия: доступность"                       │
└─────────────────────────────────────────────────────────────────────────────┘

╔═══════════════════╦═══════════════════╦═══════════════════╗
║      FREE         ║     STANDARD      ║     BUSINESS      ║
║      0 €          ║      5 €/мес      ║     15 €/мес      ║
╠═══════════════════╬═══════════════════╬═══════════════════╣
║                   ║                   ║                   ║
║  ✓ 3 документа    ║  ✓ Безлимит       ║  ✓ Безлимит       ║
║    в месяц        ║    документов     ║    документов     ║
║                   ║                   ║                   ║
║  ✓ Подпись        ║  ✓ Всё из Free    ║  ✓ Всё из Standard║
║    рисованием     ║                   ║                   ║
║                   ║  ✓ Штампы         ║  ✓ API доступ     ║
║  ✓ PAdES подпись  ║                   ║                   ║
║                   ║  ✓ Текстовые      ║  ✓ Команда        ║
║  ✓ Хранение       ║    подписи        ║    до 5 человек   ║
║    30 дней        ║                   ║                   ║
║                   ║  ✓ Хранение       ║  ✓ Приоритетная   ║
║  ✗ Штампы         ║    90 дней        ║    поддержка      ║
║                   ║                   ║                   ║
║  ✗ API            ║  ✓ Отправка на    ║  ✓ SSO/SAML       ║
║                   ║    подпись        ║                   ║
║                   ║                   ║  ✓ Audit exports  ║
║                   ║  ✓ Email support  ║                   ║
║                   ║                   ║  ✓ Хранение       ║
║                   ║                   ║    1 год          ║
║                   ║                   ║                   ║
╚═══════════════════╩═══════════════════╩═══════════════════╝

         [Начать бесплатно]  [Выбрать]       [Выбрать]
```

### 10.2 Unit Economics

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         UNIT ECONOMICS (per 1000 users)                     │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  РАСХОДЫ (monthly):                                                         │
│  ├── Fly.io (backend)................... $25                               │
│  ├── Neon (Postgres).................... $0 (free tier) → $19 (pro)        │
│  ├── Cloudflare R2 (storage)............ ~$5 (1TB, no egress)              │
│  ├── Upstash Redis...................... $0 (free tier)                     │
│  ├── Vercel (frontend).................. $0 (free tier)                     │
│  ├── Domain............................. ~$2                                │
│  ├── SSL Certificate.................... $0 (Let's Encrypt)                │
│  └── Email (Resend)..................... $0 (free tier)                     │
│  ─────────────────────────────────────────────────                          │
│  TOTAL FIXED:                           ~$32/month                          │
│                                                                             │
│  ДОХОДЫ (1000 users, 20% conversion to paid):                              │
│  ├── 800 Free users..................... €0                                │
│  ├── 180 Standard users................. €900/month                        │
│  └── 20 Business users.................. €300/month                        │
│  ─────────────────────────────────────────────────                          │
│  TOTAL REVENUE:                         €1,200/month                        │
│                                                                             │
│  MARGIN:                                €1,168/month (~97%)                 │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 11. План реализации

### 11.1 Roadmap

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          DEVELOPMENT ROADMAP                                │
└─────────────────────────────────────────────────────────────────────────────┘

PHASE 1: MVP (v1.0) ─────────────────────────────────── Weeks 1-4
├── Week 1: Project Setup
│   ├── Backend skeleton (FastAPI)
│   ├── Frontend skeleton (Next.js)
│   ├── Database schema
│   └── CI/CD pipeline
│
├── Week 2: Core Features
│   ├── PDF upload & preview
│   ├── Signature drawing (canvas)
│   ├── Signature positioning
│   └── PDF export (visual only)
│
├── Week 3: Auth & Storage
│   ├── User registration/login
│   ├── JWT authentication
│   ├── S3 integration
│   └── Document management
│
└── Week 4: Polish & Deploy
    ├── UI/UX refinement
    ├── Error handling
    ├── Testing
    └── Production deployment

PHASE 2: Crypto (v1.1) ────────────────────────────────── Weeks 5-6
├── PAdES-B signing integration
├── Certificate management
├── Signature verification
└── Audit trail

PHASE 3: Billing (v1.2) ───────────────────────────────── Weeks 7-8
├── Stripe integration
├── Subscription management
├── Usage tracking
└── Invoice generation

PHASE 4: Sharing (v1.3) ───────────────────────────────── Weeks 9-10
├── Signature requests
├── Email notifications
├── Public signing links
└── Multi-signer workflow

PHASE 5: Mobile & Desktop (v2.0) ──────────────────────── Weeks 11-16
├── React Native app
├── Electron desktop app
├── Push notifications
└── Offline support
```

### 11.2 Структура репозитория

```
dashka-sign/
├── README.md
├── LICENSE
├── .github/
│   └── workflows/
│       ├── backend-ci.yml
│       └── frontend-ci.yml
│
├── backend/
│   ├── app/
│   ├── tests/
│   ├── Dockerfile
│   ├── fly.toml
│   └── pyproject.toml
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── public/
│   ├── package.json
│   └── next.config.js
│
├── docs/
│   ├── architecture.md
│   ├── api.md
│   └── deployment.md
│
└── infrastructure/
    ├── terraform/
    └── scripts/
```

---

## 📋 Резюме

### Ключевые технические решения:

| Компонент | Технология | Причина |
|-----------|------------|---------|
| Backend | **FastAPI (Python)** | Лучшая поддержка PAdES/crypto |
| Frontend | **Next.js 15** | SSR, App Router, современный стек |
| Database | **PostgreSQL (Neon)** | Serverless, бесплатный tier |
| Storage | **Cloudflare R2** | Без egress費用 |
| Crypto | **pyHanko** | PAdES Baseline-B |
| PDF | **PyMuPDF + pdf-lib** | Быстрый рендеринг |
| Hosting | **Fly.io + Vercel** | EU регионы, автоскейлинг |

### Критические требования выполнены:

1. ✅ **Чистая визуальная подпись** — без даты/метаданных на документе
2. ✅ **PAdES-B криптоподпись** — внутри PDF структуры
3. ✅ **Цена ≤5€** — достижима при текущей unit economics
4. ✅ **EU compliance** — eIDAS совместимость, GDPR ready
5. ✅ **Масштабируемость** — serverless архитектура

---

**C=>D**

Dashka, архитектурный фундамент готов! Жду команду на начало реализации Phase 1.

🚀 Solar Engineering v3.0 — отчёт завершён.
