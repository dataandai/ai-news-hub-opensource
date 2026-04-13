-- ============================================================
-- STRIPE SUBSCRIPTION PLANS SETUP
-- Run this script to configure the subscription plans with Stripe IDs
-- ============================================================

-- First, clear existing plans (optional, comment out if you want to keep existing data)
-- DELETE FROM subscription_plans;

-- Insert or Update Custom Builder Plan
INSERT INTO subscription_plans (
    name, 
    display_name, 
    stripe_product_id,
    stripe_price_id_monthly, 
    stripe_price_id_yearly,
    price_monthly, 
    price_yearly,
    article_limit_monthly,
    features,
    is_active,
    is_featured,
    sort_order
) VALUES (
    'custom',
    'Custom Builder',
    'prod_Tc2mXfu01bF9vO',
    'price_1SeohF1DhGNIcHSU8PW74HGF',
    'price_1SepAZ1DhGNIcHSUTh4kh9L3',  -- Yearly price for Custom Builder
    4.99,
    49.00,  -- Yearly price (used in frontend even if no Stripe ID)
    10,  -- 10 articles per month
    '{"custom_topics": true, "priority_queue": false, "api_access": false, "support": "priority_email", "custom_sources": false, "knowledge_graphs": true, "personalized_digest": true, "research_requests": 1}',
    true,
    true,  -- Featured plan
    1
)
ON CONFLICT (name) DO UPDATE SET
    display_name = EXCLUDED.display_name,
    stripe_product_id = EXCLUDED.stripe_product_id,
    stripe_price_id_monthly = EXCLUDED.stripe_price_id_monthly,
    stripe_price_id_yearly = EXCLUDED.stripe_price_id_yearly,
    price_monthly = EXCLUDED.price_monthly,
    price_yearly = EXCLUDED.price_yearly,
    article_limit_monthly = EXCLUDED.article_limit_monthly,
    features = EXCLUDED.features,
    is_active = EXCLUDED.is_active,
    is_featured = EXCLUDED.is_featured,
    sort_order = EXCLUDED.sort_order;

-- Insert or Update Grand Master / Premium Plan
INSERT INTO subscription_plans (
    name, 
    display_name, 
    stripe_product_id,
    stripe_price_id_monthly, 
    stripe_price_id_yearly,
    price_monthly, 
    price_yearly,
    article_limit_monthly,
    features,
    is_active,
    is_featured,
    sort_order
) VALUES (
    'premium',
    'Grand Master',
    'prod_Tc2p1AZuCVGW1X',
    'price_1SeojZ1DhGNIcHSUTQwSTsXX',
    'price_1SepFV1DhGNIcHSUEde1OqML',
    9.99,
    99.00,
    50,  -- 50 articles per month
    '{"custom_topics": true, "priority_queue": true, "api_access": true, "support": "premium", "custom_sources": true, "knowledge_graphs": true, "personalized_digest": true, "research_requests": 5, "pdf_downloads": true, "agent_backlog": true, "early_access": true}',
    true,
    false,
    2
)
ON CONFLICT (name) DO UPDATE SET
    display_name = EXCLUDED.display_name,
    stripe_product_id = EXCLUDED.stripe_product_id,
    stripe_price_id_monthly = EXCLUDED.stripe_price_id_monthly,
    stripe_price_id_yearly = EXCLUDED.stripe_price_id_yearly,
    price_monthly = EXCLUDED.price_monthly,
    price_yearly = EXCLUDED.price_yearly,
    article_limit_monthly = EXCLUDED.article_limit_monthly,
    features = EXCLUDED.features,
    is_active = EXCLUDED.is_active,
    is_featured = EXCLUDED.is_featured,
    sort_order = EXCLUDED.sort_order;

-- Verify the plans
SELECT 
    id,
    name, 
    display_name, 
    stripe_product_id,
    stripe_price_id_monthly,
    stripe_price_id_yearly,
    price_monthly,
    price_yearly,
    article_limit_monthly,
    is_active,
    is_featured,
    sort_order
FROM subscription_plans 
ORDER BY sort_order;
