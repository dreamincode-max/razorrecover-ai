#!/usr/bin/env python3
"""
RazorRecover AI - Synthetic Fintech Dataset Generator
Generates realistic customer, subscription, payment, and revenue recovery case data.
"""

import os
import csv
import random
from datetime import datetime, timedelta, timezone
from uuid import uuid4

# Set reproducible random seed
RANDOM_SEED = 42
random.seed(RANDOM_SEED)

NUM_CUSTOMERS = 1200          # Exceeds 1,000 constraint
NUM_PAYMENTS = 10500          # Exceeds 10,000 constraint

RAW_DATA_DIR = os.path.join(os.path.dirname(__file__), "raw")
os.makedirs(RAW_DATA_DIR, exist_ok=True)

# Synthetic pools for data generation
MERCHANT_IDS = [f"mer_rzp_{i:04d}" for i in range(1, 11)]

FIRST_NAMES = ["Aarav", "Aditi", "Rohan", "Priya", "Ananya", "Vikram", "Neha", "Rahul", "Sneha", "Karan", 
               "Meera", "Siddharth", "Pooja", "Arjun", "Tanya", "Dev", "Kavya", "Amit", "Ishita", "Varun"]
LAST_NAMES = ["Sharma", "Verma", "Patel", "Gupta", "Singh", "Kumar", "Mehta", "Joshi", "Nair", "Rao", 
              "Reddy", "Chatterjee", "Deshmukh", "Iyer", "Banerjee", "Bhat", "Kapoor", "Saxena", "Chawla", "Dutta"]
COMPANY_DOMAINS = ["techcorp.in", "fintechsolutions.io", "cloudscale.com", "growthlabs.co", "devstudio.net", 
                   "nextgen.org", "cybernet.in", "alphatech.co", "synergy.io", "nexus.in"]

SUBSCRIPTION_PLANS = [
    {"name": "Starter Plan", "amount": 999.00, "cycle": "MONTHLY"},
    {"name": "Growth Pro", "amount": 2999.00, "cycle": "MONTHLY"},
    {"name": "Enterprise Suite", "amount": 9999.00, "cycle": "MONTHLY"},
    {"name": "Annual Premium", "amount": 29999.00, "cycle": "YEARLY"}
]

FAILURE_REASONS = [
    "bank_declined",
    "insufficient_funds",
    "network_error",
    "timeout",
    "authentication_failed",
    "temporary_bank_issue"
]

PAYMENT_METHODS = ["CARD", "UPI", "NETBANKING", "NACH", "WALLET"]

def generate_dataset():
    print(f"Starting synthetic dataset generation (Seed: {RANDOM_SEED})...")
    
    start_date = datetime(2025, 1, 1, tzinfo=timezone.utc)
    now = datetime(2026, 8, 29, tzinfo=timezone.utc)
    date_range_days = (now - start_date).days

    # -------------------------------------------------------------------------
    # 1. GENERATE CUSTOMERS
    # -------------------------------------------------------------------------
    customers = []
    # Risk Segment Distribution: 60% LOW, 25% MEDIUM, 15% HIGH
    for i in range(1, NUM_CUSTOMERS + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        domain = random.choice(COMPANY_DOMAINS)
        email = f"{first.lower()}.{last.lower()}{i}@{domain}"
        
        # Risk segmentation logic
        r_val = random.random()
        if r_val < 0.60:
            risk_segment = "LOW"
            status = "ACTIVE"
        elif r_val < 0.85:
            risk_segment = "MEDIUM"
            status = random.choice(["ACTIVE", "DUNNING"])
        else:
            risk_segment = "HIGH"
            status = random.choice(["ACTIVE", "DUNNING", "CHURNED"])
            
        created_at = start_date + timedelta(days=random.randint(0, date_range_days // 2))
        
        cust = {
            "id": str(uuid4()),
            "merchant_id": random.choice(MERCHANT_IDS),
            "razorpay_customer_id": f"cust_rzp_{i:06d}",
            "name": f"{first} {last}",
            "email": email,
            "phone": f"+9198{random.randint(10000000, 99999999)}",
            "risk_segment": risk_segment,
            "status": status,
            "metadata": f'{{"company": "{domain.split(".")[0].capitalize()}"}}',
            "created_at": created_at.isoformat(),
            "updated_at": created_at.isoformat()
        }
        customers.append(cust)

    # -------------------------------------------------------------------------
    # 2. GENERATE SUBSCRIPTIONS
    # -------------------------------------------------------------------------
    subscriptions = []
    for cust in customers:
        # 90% of customers have active subscriptions
        if random.random() < 0.90:
            plan = random.choice(SUBSCRIPTION_PLANS)
            sub_created = datetime.fromisoformat(cust["created_at"]) + timedelta(days=random.randint(0, 10))
            
            sub = {
                "id": str(uuid4()),
                "customer_id": cust["id"],
                "razorpay_subscription_id": f"sub_rzp_{random.randint(100000, 999999)}",
                "plan_name": plan["name"],
                "amount": f"{plan['amount']:.2f}",
                "currency": "INR",
                "status": "ACTIVE" if cust["status"] == "ACTIVE" else "HALTED",
                "billing_cycle": plan["cycle"],
                "current_period_start": sub_created.isoformat(),
                "current_period_end": (sub_created + timedelta(days=30)).isoformat(),
                "created_at": sub_created.isoformat(),
                "updated_at": sub_created.isoformat()
            }
            subscriptions.append(sub)

    # Map customer to subscriptions for payment generation
    cust_sub_map = {sub["customer_id"]: sub for sub in subscriptions}

    # -------------------------------------------------------------------------
    # 3. GENERATE PAYMENTS
    # -------------------------------------------------------------------------
    payments = []
    revenue_cases = []
    
    # We will generate payments per customer to maintain realistic customer history
    payments_per_customer = NUM_PAYMENTS // NUM_CUSTOMERS
    extra_payments = NUM_PAYMENTS % NUM_CUSTOMERS

    payment_seq = 1
    for idx, cust in enumerate(customers):
        count = payments_per_customer + (1 if idx < extra_payments else 0)
        risk = cust["risk_segment"]
        cust_sub = cust_sub_map.get(cust["id"])

        # Determine success profile based on risk tier
        if risk == "LOW":
            base_success_rate = 0.92
            transient_failure_weight = 0.80  # Network/Timeout/Temp Bank Issue
        elif risk == "MEDIUM":
            base_success_rate = 0.75
            transient_failure_weight = 0.50
        else: # HIGH
            base_success_rate = 0.45
            transient_failure_weight = 0.20  # Insufficient funds / Bank declined

        cust_created = datetime.fromisoformat(cust["created_at"])

        for p_idx in range(count):
            payment_time = cust_created + timedelta(days=p_idx * 15 + random.randint(1, 5))
            if payment_time > now:
                payment_time = now - timedelta(hours=random.randint(1, 48))

            amount = float(cust_sub["amount"]) if cust_sub else random.choice([999.00, 2999.00, 4999.00])
            
            # Determine payment status
            is_success = random.random() < base_success_rate
            
            # Check for special checkout cases (abandoned checkouts / overdue invoices)
            is_checkout_abandoned = False
            if not is_success and random.random() < 0.10:
                is_checkout_abandoned = True

            if is_success:
                status = "SUCCESS"
                err_code = ""
                err_desc = ""
                attempts = 1
                method = random.choice(PAYMENT_METHODS)
            else:
                status = "FAILED"
                attempts = random.randint(1, 4) if risk != "LOW" else random.randint(1, 2)
                
                # Determine failure reason according to risk profile
                if random.random() < transient_failure_weight:
                    err_code = random.choice(["network_error", "timeout", "temporary_bank_issue"])
                    err_desc = f"Transient gateway issue: {err_code.replace('_', ' ').capitalize()}"
                else:
                    err_code = random.choice(["insufficient_funds", "bank_declined", "authentication_failed"])
                    err_desc = f"Transaction rejected: {err_code.replace('_', ' ').capitalize()}"

                if is_checkout_abandoned:
                    method = "CHECKOUT_ABANDONED"
                    err_code = "authentication_failed"
                    err_desc = "User closed payment window prior to OTP verification"
                else:
                    method = random.choice(PAYMENT_METHODS)

            payment_id = str(uuid4())
            pay_record = {
                "id": payment_id,
                "customer_id": cust["id"],
                "subscription_id": cust_sub["id"] if cust_sub else "",
                "razorpay_payment_id": f"pay_rzp_{payment_seq:08d}",
                "razorpay_invoice_id": f"inv_rzp_{payment_seq:08d}" if cust_sub else "",
                "amount": f"{amount:.2f}",
                "currency": "INR",
                "status": status,
                "error_code": err_code,
                "error_description": err_desc,
                "payment_method": method,
                "attempt_count": str(attempts),
                "created_at": payment_time.isoformat(),
                "updated_at": payment_time.isoformat()
            }
            payments.append(pay_record)

            # If payment failed, create a corresponding Revenue Recovery Case
            if status == "FAILED":
                # Recovery probability based on risk tier and error type
                if err_code in ["network_error", "timeout", "temporary_bank_issue"]:
                    rec_prob = 0.85 if risk == "LOW" else (0.65 if risk == "MEDIUM" else 0.40)
                else:
                    rec_prob = 0.65 if risk == "LOW" else (0.40 if risk == "MEDIUM" else 0.15)

                is_recovered = random.random() < rec_prob
                
                if is_recovered:
                    case_status = "RECOVERED"
                    recovered_amount = amount
                    health_score = random.uniform(70.0, 98.0) if risk == "LOW" else random.uniform(50.0, 80.0)
                    stage = "RECOVERED_VIA_RETRY" if err_code in ["network_error", "timeout"] else "RECOVERED_VIA_DUNNING"
                    resolved_at = (payment_time + timedelta(days=random.randint(1, 5))).isoformat()
                    next_due = ""
                else:
                    case_status = random.choice(["OPEN", "IN_RECOVERY", "WRITTEN_OFF"])
                    recovered_amount = 0.00
                    health_score = random.uniform(10.0, 45.0)
                    stage = "FINAL_NOTICE" if case_status == "IN_RECOVERY" else "WRITTEN_OFF"
                    resolved_at = (payment_time + timedelta(days=14)).isoformat() if case_status == "WRITTEN_OFF" else ""
                    next_due = (payment_time + timedelta(days=2)).isoformat() if case_status != "WRITTEN_OFF" else ""

                case_record = {
                    "id": str(uuid4()),
                    "payment_id": payment_id,
                    "customer_id": cust["id"],
                    "subscription_id": cust_sub["id"] if cust_sub else "",
                    "amount_at_risk": f"{amount:.2f}",
                    "recovered_amount": f"{recovered_amount:.2f}",
                    "status": case_status,
                    "recovery_health_score": f"{health_score:.2f}",
                    "current_stage": stage,
                    "next_action_due_at": next_due,
                    "resolved_at": resolved_at,
                    "created_at": payment_time.isoformat(),
                    "updated_at": payment_time.isoformat()
                }
                revenue_cases.append(case_record)

            payment_seq += 1

    # -------------------------------------------------------------------------
    # 4. WRITE CSV FILES TO DATA/RAW/
    # -------------------------------------------------------------------------
    write_csv(os.path.join(RAW_DATA_DIR, "customers.csv"), customers)
    write_csv(os.path.join(RAW_DATA_DIR, "subscriptions.csv"), subscriptions)
    write_csv(os.path.join(RAW_DATA_DIR, "payments.csv"), payments)
    write_csv(os.path.join(RAW_DATA_DIR, "revenue_cases.csv"), revenue_cases)

    print("\nGeneration Complete! Summary:")
    print(f" - Customers generated:       {len(customers):,}")
    print(f" - Subscriptions generated:   {len(subscriptions):,}")
    print(f" - Payments generated:        {len(payments):,}")
    print(f" - Revenue Cases generated:   {len(revenue_cases):,}")

def write_csv(filepath, data):
    if not data:
        return
    fieldnames = list(data[0].keys())
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f" Saved: {os.path.relpath(filepath)}")

if __name__ == "__main__":
    generate_dataset()
