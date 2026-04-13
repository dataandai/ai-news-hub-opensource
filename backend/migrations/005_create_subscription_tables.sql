-- ============================================================
-- SUBSCRIPTION TABLES MIGRATION
-- Grand Master SaaS Service Database Schema
-- Run after 004_create_auth_tables.sql
-- ============================================================

-- Subscription Plans (pricing tiers)
CREATE TABLE IF NOT EXISTS subscription_plans (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,          -- basic, pro, enterprise
    display_name VARCHAR(100) NOT NULL,
    
    -- Stripe integration
    stripe_price_id_monthly VARCHAR(100),
    stripe_price_id_yearly VARCHAR(100),
    stripe_product_id VARCHAR(100),
    
    -- Pricing (EUR)
    price_monthly NUMERIC(10, 2) NOT NULL,
    price_yearly NUMERIC(10, 2),
    
    -- Limits
    article_limit_monthly INTEGER DEFAULT 5,
    api_requests_per_hour INTEGER DEFAULT 100,
    
    -- Features (JSON)
    features JSONB,
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    is_featured BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User Subscriptions
CREATE TABLE IF NOT EXISTS subscriptions (
    id SERIAL PRIMARY KEY,
    
    -- Relationships
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    plan_id INTEGER NOT NULL REFERENCES subscription_plans(id),
    
    -- Stripe integration
    stripe_subscription_id VARCHAR(100) UNIQUE,
    stripe_customer_id VARCHAR(100),
    
    -- Status
    status VARCHAR(20) DEFAULT 'incomplete',    -- active, trialing, past_due, canceled, unpaid
    
    -- Billing period
    current_period_start TIMESTAMP,
    current_period_end TIMESTAMP,
    cancel_at_period_end BOOLEAN DEFAULT FALSE,
    canceled_at TIMESTAMP,
    
    -- Trial
    trial_start TIMESTAMP,
    trial_end TIMESTAMP,
    
    -- Usage
    articles_used_this_period INTEGER DEFAULT 0,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User Articles (Grand Master outputs)
CREATE TABLE IF NOT EXISTS user_articles (
    id SERIAL PRIMARY KEY,
    
    -- Ownership
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    subscription_id INTEGER REFERENCES subscriptions(id) ON DELETE SET NULL,
    article_id INTEGER REFERENCES articles(id) ON DELETE SET NULL,
    
    -- Request details
    topic VARCHAR(500) NOT NULL,
    goal TEXT,
    custom_sources JSONB,
    
    -- Status
    status VARCHAR(20) DEFAULT 'queued',        -- queued, processing, completed, failed
    error_message TEXT,
    
    -- Metrics
    tokens_used INTEGER DEFAULT 0,
    execution_time_seconds INTEGER DEFAULT 0,
    
    -- Job queue
    job_id VARCHAR(100),
    
    -- Timestamps
    queued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP
);

-- Invoices (IGIC-compliant for Canary Islands)
CREATE TABLE IF NOT EXISTS invoices (
    id SERIAL PRIMARY KEY,
    
    -- Ownership
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    subscription_id INTEGER REFERENCES subscriptions(id) ON DELETE SET NULL,
    
    -- Stripe reference
    stripe_invoice_id VARCHAR(100) UNIQUE,
    
    -- Invoice identification
    invoice_number VARCHAR(20) UNIQUE NOT NULL,  -- Format: 2025-00001
    
    -- Amounts (EUR)
    amount_subtotal NUMERIC(10, 2) NOT NULL,
    amount_tax NUMERIC(10, 2) DEFAULT 0,         -- IGIC 7%
    amount_total NUMERIC(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'EUR',
    
    -- Tax info (IGIC for Canary Islands)
    tax_rate NUMERIC(5, 4) DEFAULT 0,            -- 0.07 for IGIC 7%
    tax_exempt BOOLEAN DEFAULT TRUE,             -- True if under threshold
    tax_exempt_reason VARCHAR(200),
    
    -- Status
    status VARCHAR(20) DEFAULT 'draft',          -- draft, open, paid, void, uncollectible
    
    -- PDF storage
    pdf_url TEXT,
    pdf_generated_at TIMESTAMP,
    
    -- Email delivery
    sent_to_email VARCHAR(255),
    sent_at TIMESTAMP,
    
    -- Period covered
    period_start TIMESTAMP,
    period_end TIMESTAMP,
    
    -- Customer details (snapshot at invoice time)
    customer_name VARCHAR(200),
    customer_email VARCHAR(255),
    customer_address TEXT,
    customer_nif VARCHAR(20),
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    paid_at TIMESTAMP,
    voided_at TIMESTAMP
);

-- ============================================================
-- INDEXES
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_subscriptions_user_id ON subscriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_status ON subscriptions(status);
CREATE INDEX IF NOT EXISTS idx_subscriptions_stripe_id ON subscriptions(stripe_subscription_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_customer_id ON subscriptions(stripe_customer_id);

CREATE INDEX IF NOT EXISTS idx_user_articles_user_id ON user_articles(user_id);
CREATE INDEX IF NOT EXISTS idx_user_articles_status ON user_articles(status);
CREATE INDEX IF NOT EXISTS idx_user_articles_job_id ON user_articles(job_id);

CREATE INDEX IF NOT EXISTS idx_invoices_user_id ON invoices(user_id);
CREATE INDEX IF NOT EXISTS idx_invoices_status ON invoices(status);
CREATE INDEX IF NOT EXISTS idx_invoices_stripe_id ON invoices(stripe_invoice_id);

-- ============================================================
-- SEED DATA: Default subscription plans with Stripe IDs
-- ============================================================

INSERT INTO subscription_plans (name, display_name, stripe_price_id_monthly, stripe_product_id, price_monthly, price_yearly, article_limit_monthly, api_requests_per_hour, features, is_featured, sort_order)
VALUES 
    ('basic', 'Basic', 'price_1SbL630k5j9nBgmle4yb7BUw', 'prod_TYS0GOsWzSThBZ', 19.95, 199.00, 5, 100, 
     '{"custom_topics": true, "priority_queue": false, "api_access": false, "support": "email"}', 
     FALSE, 1),
    ('pro', 'Pro', NULL, NULL, 99.00, 990.00, 50, 500, 
     '{"custom_topics": true, "priority_queue": true, "api_access": true, "support": "priority"}', 
     TRUE, 2),
    ('enterprise', 'Enterprise', NULL, NULL, 499.00, 4990.00, 500, 2000, 
     '{"custom_topics": true, "priority_queue": true, "api_access": true, "support": "dedicated", "custom_sources": true}', 
     FALSE, 3)
ON CONFLICT (name) DO UPDATE SET
    stripe_price_id_monthly = EXCLUDED.stripe_price_id_monthly,
    stripe_product_id = EXCLUDED.stripe_product_id,
    price_monthly = EXCLUDED.price_monthly,
    price_yearly = EXCLUDED.price_yearly,
    article_limit_monthly = EXCLUDED.article_limit_monthly,
    features = EXCLUDED.features;

-- ============================================================
-- Sequence for invoice numbering (YYYY-XXXXX format)
-- ============================================================

CREATE SEQUENCE IF NOT EXISTS invoice_number_seq START 1;
