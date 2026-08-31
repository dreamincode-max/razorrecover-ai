-- RazorRecover AI: Supabase / PostgreSQL Schema Migration
-- Migration 001: Initial Core Schema

-- Enable UUID extension if not present
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- Helper Function: Auto-update updated_at timestamp
-- ============================================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- 1. CUSTOMERS TABLE
-- Stores merchant customer profile data and risk metrics
-- ============================================================================
CREATE TABLE IF NOT EXISTS customers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    merchant_id VARCHAR(64) NOT NULL,
    razorpay_customer_id VARCHAR(64) UNIQUE,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(32),
    risk_segment VARCHAR(32) NOT NULL DEFAULT 'MEDIUM' 
        CHECK (risk_segment IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'INACTIVE', 'DUNNING', 'CHURNED')),
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_customers_merchant_id ON customers(merchant_id);
CREATE INDEX IF NOT EXISTS idx_customers_email ON customers(email);
CREATE INDEX IF NOT EXISTS idx_customers_status ON customers(status);

CREATE TRIGGER update_customers_updated_at
    BEFORE UPDATE ON customers
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- 2. SUBSCRIPTIONS TABLE
-- Tracks customer subscription plans, billing intervals, and states
-- ============================================================================
CREATE TABLE IF NOT EXISTS subscriptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    razorpay_subscription_id VARCHAR(64) UNIQUE,
    plan_name VARCHAR(128) NOT NULL,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount >= 0),
    currency VARCHAR(3) NOT NULL DEFAULT 'INR',
    status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'HALTED', 'CANCELLED', 'PAUSED', 'COMPLETED')),
    billing_cycle VARCHAR(32) NOT NULL DEFAULT 'MONTHLY'
        CHECK (billing_cycle IN ('WEEKLY', 'MONTHLY', 'QUARTERLY', 'YEARLY')),
    current_period_start TIMESTAMPTZ,
    current_period_end TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_subscriptions_customer_id ON subscriptions(customer_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_status ON subscriptions(status);

CREATE TRIGGER update_subscriptions_updated_at
    BEFORE UPDATE ON subscriptions
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- 3. PAYMENTS TABLE
-- Records all payment transactions and payment failure details
-- ============================================================================
CREATE TABLE IF NOT EXISTS payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    subscription_id UUID REFERENCES subscriptions(id) ON DELETE SET NULL,
    razorpay_payment_id VARCHAR(64) UNIQUE,
    razorpay_invoice_id VARCHAR(64),
    amount NUMERIC(12, 2) NOT NULL CHECK (amount >= 0),
    currency VARCHAR(3) NOT NULL DEFAULT 'INR',
    status VARCHAR(32) NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('SUCCESS', 'FAILED', 'PENDING', 'REFUNDED', 'AUTHORIZED')),
    error_code VARCHAR(64),
    error_description TEXT,
    payment_method VARCHAR(32) NOT NULL DEFAULT 'CARD'
        CHECK (payment_method IN ('CARD', 'UPI', 'NETBANKING', 'NACH', 'WALLET')),
    attempt_count INT NOT NULL DEFAULT 1 CHECK (attempt_count >= 1),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_payments_customer_id ON payments(customer_id);
CREATE INDEX IF NOT EXISTS idx_payments_subscription_id ON payments(subscription_id);
CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status);
CREATE INDEX IF NOT EXISTS idx_payments_razorpay_id ON payments(razorpay_payment_id);

CREATE TRIGGER update_payments_updated_at
    BEFORE UPDATE ON payments
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- 4. REVENUE_CASES TABLE
-- Lifecycle tracking for failed payment recovery operations
-- ============================================================================
CREATE TABLE IF NOT EXISTS revenue_cases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    payment_id UUID NOT NULL REFERENCES payments(id) ON DELETE CASCADE,
    customer_id UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    subscription_id UUID REFERENCES subscriptions(id) ON DELETE SET NULL,
    amount_at_risk NUMERIC(12, 2) NOT NULL CHECK (amount_at_risk >= 0),
    recovered_amount NUMERIC(12, 2) NOT NULL DEFAULT 0.00 CHECK (recovered_amount >= 0),
    status VARCHAR(32) NOT NULL DEFAULT 'OPEN'
        CHECK (status IN ('OPEN', 'IN_RECOVERY', 'RECOVERED', 'WRITTEN_OFF', 'PAUSED')),
    recovery_health_score NUMERIC(5, 2) CHECK (recovery_health_score BETWEEN 0 AND 100),
    current_stage VARCHAR(64) NOT NULL DEFAULT 'INITIAL_RETRY',
    next_action_due_at TIMESTAMPTZ,
    resolved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_revenue_cases_payment_id ON revenue_cases(payment_id);
CREATE INDEX IF NOT EXISTS idx_revenue_cases_customer_id ON revenue_cases(customer_id);
CREATE INDEX IF NOT EXISTS idx_revenue_cases_status ON revenue_cases(status);
CREATE INDEX IF NOT EXISTS idx_revenue_cases_next_action ON revenue_cases(next_action_due_at);

CREATE TRIGGER update_revenue_cases_updated_at
    BEFORE UPDATE ON revenue_cases
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- 5. POLICIES TABLE
-- Merchant dunning policies and AI execution constraints
-- ============================================================================
CREATE TABLE IF NOT EXISTS policies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(128) NOT NULL,
    description TEXT,
    max_retry_attempts INT NOT NULL DEFAULT 3 CHECK (max_retry_attempts >= 0),
    dunning_window_days INT NOT NULL DEFAULT 14 CHECK (dunning_window_days > 0),
    grace_period_days INT NOT NULL DEFAULT 3 CHECK (grace_period_days >= 0),
    discount_offer_allowed BOOLEAN NOT NULL DEFAULT FALSE,
    max_discount_percentage NUMERIC(5, 2) NOT NULL DEFAULT 0.00 CHECK (max_discount_percentage BETWEEN 0 AND 100),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    rules JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_policies_is_active ON policies(is_active);

CREATE TRIGGER update_policies_updated_at
    BEFORE UPDATE ON policies
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- 6. AGENT_DECISIONS TABLE
-- Autonomous AI agent recovery decision records
-- ============================================================================
CREATE TABLE IF NOT EXISTS agent_decisions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    case_id UUID NOT NULL REFERENCES revenue_cases(id) ON DELETE CASCADE,
    policy_id UUID REFERENCES policies(id) ON DELETE SET NULL,
    agent_type VARCHAR(64) NOT NULL,
    decision_type VARCHAR(64) NOT NULL,
    confidence_score NUMERIC(5, 4) NOT NULL CHECK (confidence_score BETWEEN 0 AND 1),
    reasoning TEXT NOT NULL,
    parameters JSONB DEFAULT '{}'::jsonb,
    status VARCHAR(32) NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING', 'APPROVED', 'EXECUTED', 'REJECTED', 'FAILED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_agent_decisions_case_id ON agent_decisions(case_id);
CREATE INDEX IF NOT EXISTS idx_agent_decisions_policy_id ON agent_decisions(policy_id);
CREATE INDEX IF NOT EXISTS idx_agent_decisions_status ON agent_decisions(status);

-- ============================================================================
-- 7. AGENT_ACTIONS TABLE
-- Executed recovery operations across communication & payment channels
-- ============================================================================
CREATE TABLE IF NOT EXISTS agent_actions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    decision_id UUID NOT NULL REFERENCES agent_decisions(id) ON DELETE CASCADE,
    case_id UUID NOT NULL REFERENCES revenue_cases(id) ON DELETE CASCADE,
    action_type VARCHAR(64) NOT NULL,
    channel VARCHAR(32) CHECK (channel IN ('EMAIL', 'WHATSAPP', 'SMS', 'RAZORPAY_API', 'WEBHOOK', 'SYSTEM')),
    status VARCHAR(32) NOT NULL DEFAULT 'IN_PROGRESS'
        CHECK (status IN ('SUCCESS', 'FAILED', 'IN_PROGRESS', 'SKIPPED')),
    result JSONB DEFAULT '{}'::jsonb,
    executed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_agent_actions_decision_id ON agent_actions(decision_id);
CREATE INDEX IF NOT EXISTS idx_agent_actions_case_id ON agent_actions(case_id);
CREATE INDEX IF NOT EXISTS idx_agent_actions_status ON agent_actions(status);

-- ============================================================================
-- 8. AGENT_OUTCOMES TABLE
-- Action efficacy metrics & recovery feedback loop evaluation
-- ============================================================================
CREATE TABLE IF NOT EXISTS agent_outcomes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    action_id UUID NOT NULL REFERENCES agent_actions(id) ON DELETE CASCADE,
    case_id UUID NOT NULL REFERENCES revenue_cases(id) ON DELETE CASCADE,
    is_successful BOOLEAN NOT NULL,
    recovered_amount NUMERIC(12, 2) NOT NULL DEFAULT 0.00 CHECK (recovered_amount >= 0),
    feedback_metrics JSONB DEFAULT '{}'::jsonb,
    evaluated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_agent_outcomes_action_id ON agent_outcomes(action_id);
CREATE INDEX IF NOT EXISTS idx_agent_outcomes_case_id ON agent_outcomes(case_id);

-- ============================================================================
-- 9. AUDIT_LOGS TABLE
-- Complete event & state transition audit trail for compliance
-- ============================================================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type VARCHAR(64) NOT NULL,
    entity_id UUID,
    event_type VARCHAR(64) NOT NULL,
    performed_by VARCHAR(128) NOT NULL DEFAULT 'SYSTEM',
    payload JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);
