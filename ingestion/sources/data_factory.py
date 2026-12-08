"""Deterministic, referentially consistent synthetic commerce dataset generator."""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import lru_cache

from faker import Faker

PRODUCT_CATALOG: dict[str, list[tuple[str, float, float]]] = {
    "Electronics": [
        ("Pro Noise-Canceling Headphones", 299.00, 135.00),
        ("4K UltraWide Creator Monitor", 499.00, 240.00),
        ("Mechanical Tactile Keyboard", 159.00, 62.00),
        ("Wireless Studio Earbuds", 189.00, 74.00),
        ("Smart Fitness Watch v4", 249.00, 105.00),
        ("USB-C Thunderbolt Dock", 219.00, 88.00),
        ("Portable SSD 2TB", 179.00, 79.00),
        ("Smart Home Hub Mini", 99.00, 38.00),
    ],
    "Apparel": [
        ("Merino Wool Crewneck", 118.00, 42.00),
        ("All-Weather Commuter Jacket", 225.00, 89.00),
        ("Organic Cotton Everyday Tee", 38.00, 11.00),
        ("Performance Running Shoes", 145.00, 54.00),
        ("Selvedge Denim Jeans", 132.00, 47.00),
        ("Thermal Fleece Pullover", 94.00, 33.00),
        ("Lightweight Travel Chino", 98.00, 35.00),
    ],
    "Home": [
        ("Precision Espresso Machine", 429.00, 195.00),
        ("Ergonomic Mesh Task Chair", 389.00, 175.00),
        ("Smart Air Purifier Pro", 259.00, 112.00),
        ("Ceramic Pour-Over Kettle", 89.00, 29.00),
        ("Standing Desk Converter", 279.00, 118.00),
        ("Cast Iron Dutch Oven", 165.00, 64.00),
        ("Architect LED Desk Lamp", 115.00, 41.00),
    ],
}

DISCOUNT_RATES: dict[str, float] = {
    "WELCOME10": 0.10,
    "SUMMER20": 0.20,
    "LOYAL15": 0.15,
    "BFCM25": 0.25,
}

CHANNELS = ["Organic Search", "Paid Social", "Email", "Direct", "Affiliate"]
CHANNEL_WEIGHTS = [0.30, 0.28, 0.18, 0.15, 0.09]
COUNTRIES = [
    "United States",
    "United Kingdom",
    "Canada",
    "Germany",
    "Australia",
    "Singapore",
    "Japan",
    "Netherlands",
]
PAYMENT_METHODS = ["card", "apple_pay", "shop_pay", "klarna"]
DEVICES = ["desktop", "mobile", "tablet"]


@dataclass(frozen=True)
class EcommerceDataset:
    """In-memory bundle of cross-referenced synthetic source payloads."""

    customers: list[dict]
    products: list[dict]
    orders: list[dict]
    payments: list[dict]
    events: list[dict]


def _iso(dt: datetime) -> str:
    return dt.astimezone(UTC).isoformat()


@lru_cache(maxsize=4)
def generate_ecommerce_dataset(
    seed: int = 42,
    num_customers: int = 600,
    num_orders: int = 1200,
    simulate_price_update: bool = False,
) -> EcommerceDataset:
    """Generate consistent Shopify, Stripe, and Clickstream datasets."""
    rng = random.Random(seed)
    fake = Faker()
    fake.seed_instance(seed)

    now = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    year_ago = now - timedelta(days=360)

    # 1. Products (stable SKUs across runs so SCD2 snapshots track price/cost updates)
    products: list[dict] = []
    sku_counter = 100
    for category, items in PRODUCT_CATALOG.items():
        for name, base_price, base_cost in items:
            sku_counter += 1
            price = base_price
            cost = base_cost
            updated_at = now - timedelta(hours=2)
            if simulate_price_update and sku_counter % 3 == 0:
                price = round(base_price * 1.05, 2)
                cost = round(base_cost * 1.03, 2)
                updated_at = now
            products.append(
                {
                    "product_id": f"prod_{sku_counter}",
                    "sku": f"SKU-{sku_counter}",
                    "product_name": name,
                    "category": category,
                    "price": price,
                    "cost": cost,
                    "updated_at": _iso(updated_at),
                }
            )

    # 2. Customers
    customers: list[dict] = []
    for idx in range(1, num_customers + 1):
        created_at = year_ago + timedelta(days=rng.randint(0, 360), hours=rng.randint(0, 23))
        if created_at > now:
            created_at = now - timedelta(hours=rng.randint(1, 12))
        is_loyalty = rng.random() < 0.38
        tier = (
            rng.choices(["bronze", "silver", "gold"], weights=[0.5, 0.35, 0.15])[0]
            if is_loyalty
            else "standard"
        )
        updated_at = min(now, created_at + timedelta(days=rng.randint(0, 14)))
        customers.append(
            {
                "customer_id": f"cust_{idx:05d}",
                "first_name": fake.first_name(),
                "last_name": fake.last_name(),
                "email": f"customer{idx}@example-store.test",
                "country": rng.choice(COUNTRIES),
                "age": rng.randint(19, 64),
                "gender": rng.choice(["F", "M", "Non-binary", "Prefer not to say"]),
                "is_loyalty_member": is_loyalty,
                "loyalty_tier": tier,
                "created_at": _iso(created_at),
                "updated_at": _iso(updated_at),
            }
        )

    # 3. Orders (with nested line items) + Stripe Payments + Clickstream Sessions
    orders: list[dict] = []
    payments: list[dict] = []
    events: list[dict] = []

    for order_idx in range(1, num_orders + 1):
        customer = rng.choice(customers)
        cust_created = datetime.fromisoformat(customer["created_at"])

        # Ensure dense recent months so MoM metrics are always well-populated
        if order_idx <= int(num_orders * 0.22):
            days_back = rng.randint(0, 27)
        elif order_idx <= int(num_orders * 0.42):
            days_back = rng.randint(28, 58)
        else:
            max_span = max(60, (now - cust_created).days)
            days_back = rng.randint(59, min(355, max_span))

        order_dt = max(cust_created, now - timedelta(days=days_back, hours=rng.randint(0, 23)))
        channel = rng.choices(CHANNELS, weights=CHANNEL_WEIGHTS)[0]
        device = rng.choices(DEVICES, weights=[0.48, 0.44, 0.08])[0]
        status = rng.choices(
            ["completed", "refunded", "cancelled", "pending"],
            weights=[0.82, 0.08, 0.05, 0.05],
        )[0]

        chosen_products = rng.sample(products, k=rng.randint(1, 3))
        line_items: list[dict] = []
        subtotal = 0.0
        for item_idx, prod in enumerate(chosen_products, start=1):
            qty = rng.randint(1, 3)
            line_sub = round(prod["price"] * qty, 2)
            subtotal += line_sub
            line_items.append(
                {
                    "line_item_id": f"li_{order_idx:06d}_{item_idx}",
                    "product_id": prod["product_id"],
                    "product_name": prod["product_name"],
                    "category": prod["category"],
                    "unit_price": prod["price"],
                    "quantity": qty,
                }
            )

        subtotal = round(subtotal, 2)
        discount_code = rng.choices(
            [None, "WELCOME10", "SUMMER20", "LOYAL15", "BFCM25"],
            weights=[0.65, 0.12, 0.10, 0.08, 0.05],
        )[0]
        discount_rate = DISCOUNT_RATES.get(discount_code or "", 0.0)
        discount_amount = round(subtotal * discount_rate, 2)
        total_amount = round(max(0.0, subtotal - discount_amount), 2)

        order_id = f"ord_{order_idx:06d}"
        updated_dt = min(now, order_dt + timedelta(hours=rng.randint(1, 48)))

        orders.append(
            {
                "order_id": order_id,
                "customer_id": customer["customer_id"],
                "created_at": _iso(order_dt),
                "updated_at": _iso(updated_dt),
                "status": status,
                "discount_code": discount_code,
                "discount_amount": discount_amount,
                "subtotal_amount": subtotal,
                "total_amount": total_amount,
                "marketing_channel": channel,
                "line_items": line_items,
            }
        )

        # Stripe Payment tied to Order
        gross_cents = int(round(total_amount * 100))
        if status == "cancelled":
            pay_status = "failed"
            fee_cents = 0
            refunded_cents = 0
        elif status == "refunded":
            pay_status = "refunded"
            fee_cents = int(round(gross_cents * 0.029)) + 30
            refunded_cents = gross_cents
        else:
            pay_status = "succeeded"
            fee_cents = int(round(gross_cents * 0.029)) + 30
            refunded_cents = 0

        payments.append(
            {
                "payment_id": f"pay_{order_idx:06d}",
                "order_id": order_id,
                "payment_method": rng.choice(PAYMENT_METHODS),
                "gross_amount_cents": gross_cents,
                "fee_cents": fee_cents,
                "refunded_amount_cents": refunded_cents,
                "currency": "USD",
                "status": pay_status,
                "created_at": _iso(order_dt + timedelta(minutes=2)),
                "updated_at": _iso(updated_dt),
            }
        )

        # Converting Clickstream Session
        session_id = f"sess_conv_{order_idx:06d}"
        funnel_steps = ["page_view", "product_view", "add_to_cart", "checkout_started", "order_completed"]
        for step_idx, event_name in enumerate(funnel_steps):
            events.append(
                {
                    "event_id": f"evt_{order_idx:06d}_{step_idx + 1}",
                    "session_id": session_id,
                    "customer_id": customer["customer_id"],
                    "order_id": order_id if event_name == "order_completed" else None,
                    "event_name": event_name,
                    "marketing_channel": channel,
                    "device_type": device,
                    "event_timestamp": _iso(order_dt - timedelta(minutes=15 - step_idx * 3)),
                }
            )

    # 4. Non-converting browse/abandonment sessions for realistic funnel conversion rates
    num_non_converting = int(num_orders * 1.5)
    for sess_idx in range(1, num_non_converting + 1):
        session_id = f"sess_browse_{sess_idx:06d}"
        channel = rng.choices(CHANNELS, weights=CHANNEL_WEIGHTS)[0]
        device = rng.choices(DEVICES, weights=[0.42, 0.50, 0.08])[0]
        base_dt = now - timedelta(days=rng.randint(0, 350), hours=rng.randint(0, 23))
        depth = rng.choices([1, 2, 3, 4], weights=[0.40, 0.30, 0.20, 0.10])[0]
        steps = ["page_view", "product_view", "add_to_cart", "checkout_started"][:depth]
        cust_id = rng.choice(customers)["customer_id"] if rng.random() < 0.35 else None
        for step_idx, event_name in enumerate(steps):
            events.append(
                {
                    "event_id": f"evt_b_{sess_idx:06d}_{step_idx + 1}",
                    "session_id": session_id,
                    "customer_id": cust_id,
                    "order_id": None,
                    "event_name": event_name,
                    "marketing_channel": channel,
                    "device_type": device,
                    "event_timestamp": _iso(base_dt + timedelta(minutes=step_idx * 2)),
                }
            )

    return EcommerceDataset(
        customers=customers,
        products=products,
        orders=orders,
        payments=payments,
        events=events,
    )
