-- Newsletter Payment Migration
-- Version: 2024.12.12
-- Description: Add payment tier support to newsletter system

-- ============================================
-- 1. Extend newsletter_subscribers table
-- ============================================

-- Link to user account
ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS user_id INTEGER;

-- Subscription tier
ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS subscription_tier VARCHAR(20) DEFAULT 'free';

CREATE INDEX IF NOT EXISTS idx_newsletter_subscribers_tier 
ON newsletter_subscribers(subscription_tier);

-- Stripe integration
ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS stripe_customer_id VARCHAR(100);

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS stripe_subscription_id VARCHAR(100);

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS subscription_status VARCHAR(20) DEFAULT 'none';

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS subscription_started_at TIMESTAMP;

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS subscription_ends_at TIMESTAMP;

CREATE INDEX IF NOT EXISTS idx_newsletter_subscribers_stripe 
ON newsletter_subscribers(stripe_customer_id);

-- Custom tier category selections
ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS custom_categories TEXT DEFAULT '[]';

-- Monthly agent request fields
ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS agent_request_topic TEXT;

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS agent_request_date_from TIMESTAMP;

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS agent_request_date_to TIMESTAMP;

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS agent_request_source_count INTEGER DEFAULT 3;

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS agent_request_description TEXT;

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS agent_request_submitted_at TIMESTAMP;

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS agent_request_status VARCHAR(20);

ALTER TABLE newsletter_subscribers 
ADD COLUMN IF NOT EXISTS agent_request_reset_at TIMESTAMP;


-- ============================================
-- 2. Create custom_newsletter_content table
-- ============================================

CREATE TABLE IF NOT EXISTS custom_newsletter_content (
    id SERIAL PRIMARY KEY,
    subscriber_id INTEGER REFERENCES newsletter_subscribers(id) ON DELETE CASCADE,
    edition_id INTEGER REFERENCES newsletter_editions(id) ON DELETE SET NULL,
    
    -- Weekly category summaries
    category_summaries JSONB,
    
    -- Agent-generated custom article
    agent_article_title VARCHAR(300),
    agent_article_content TEXT,
    agent_article_summary TEXT,
    agent_article_knowledge_graph JSONB,
    agent_article_sources JSONB,
    
    -- Metadata
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    content_type VARCHAR(50) DEFAULT 'category_summary',
    
    -- PDF generation
    pdf_path VARCHAR(500),
    pdf_generated_at TIMESTAMP,
    
    -- Delivery tracking
    included_in_newsletter BOOLEAN DEFAULT FALSE,
    delivered_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_custom_content_subscriber 
ON custom_newsletter_content(subscriber_id);

CREATE INDEX IF NOT EXISTS idx_custom_content_edition 
ON custom_newsletter_content(edition_id);


-- ============================================
-- 3. Create grandmaster_backlogs table
-- ============================================

CREATE TABLE IF NOT EXISTS grandmaster_backlogs (
    id SERIAL PRIMARY KEY,
    subscriber_id INTEGER REFERENCES newsletter_subscribers(id) ON DELETE CASCADE,
    content_id INTEGER REFERENCES custom_newsletter_content(id) ON DELETE SET NULL,
    
    -- Session identification
    session_id VARCHAR(100) UNIQUE,
    
    -- Timing
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    execution_time_seconds INTEGER,
    
    -- Request context
    topic VARCHAR(200),
    date_from TIMESTAMP,
    date_to TIMESTAMP,
    source_count_requested INTEGER,
    original_request TEXT,
    
    -- Full transparency data
    steps JSONB DEFAULT '[]',
    tools_used JSONB DEFAULT '[]',
    sources_consulted JSONB DEFAULT '[]',
    
    -- Final output
    final_article_title VARCHAR(300),
    knowledge_graph JSONB,
    
    -- Metrics
    total_tokens_used INTEGER,
    total_api_calls INTEGER,
    status VARCHAR(20) DEFAULT 'running',
    error_message TEXT
);

CREATE INDEX IF NOT EXISTS idx_backlog_subscriber 
ON grandmaster_backlogs(subscriber_id);

CREATE INDEX IF NOT EXISTS idx_backlog_session 
ON grandmaster_backlogs(session_id);

CREATE INDEX IF NOT EXISTS idx_backlog_status 
ON grandmaster_backlogs(status);


-- ============================================
-- 4. Verify migration
-- ============================================

-- Check new columns exist
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'newsletter_subscribers' 
AND column_name IN ('subscription_tier', 'stripe_customer_id', 'custom_categories');

-- Check new tables exist
SELECT table_name 
FROM information_schema.tables 
WHERE table_name IN ('custom_newsletter_content', 'grandmaster_backlogs');
