import pandas as pd
import duckdb
from faker import Faker
import random
from datetime import datetime, timedelta
import os

fake = Faker()
Faker.seed(42)
random.seed(42)

# Create data directory
os.makedirs("data/raw", exist_ok=True)

print("Generating Users...")
num_users = 1000
users = []
for _ in range(num_users):
    users.append({
        "user_id": fake.uuid4(),
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "email": fake.email(),
        "country": fake.country(),
        "created_at": fake.date_time_between(start_date="-2y", end_date="now")
    })
users_df = pd.DataFrame(users)
users_df.to_csv("data/raw/users.csv", index=False)

print("Generating Products...")
categories = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books"]
num_products = 50
products = []
for _ in range(num_products):
    products.append({
        "product_id": fake.uuid4(),
        "name": fake.catch_phrase(),
        "category": random.choice(categories),
        "price": round(random.uniform(10.0, 500.0), 2),
        "cost": round(random.uniform(5.0, 200.0), 2)
    })
products_df = pd.DataFrame(products)
products_df.to_csv("data/raw/products.csv", index=False)

print("Generating Orders and Order Items...")
num_orders = 5000
orders = []
order_items = []

for _ in range(num_orders):
    order_id = fake.uuid4()
    user = random.choice(users)
    order_date = fake.date_time_between_dates(datetime_start=user["created_at"], datetime_end=datetime.now())
    
    status = random.choices(
        ["completed", "pending", "cancelled", "refunded"],
        weights=[0.8, 0.1, 0.05, 0.05]
    )[0]
    
    orders.append({
        "order_id": order_id,
        "user_id": user["user_id"],
        "status": status,
        "order_date": order_date
    })
    
    # 1 to 5 items per order
    num_items = random.randint(1, 5)
    selected_products = random.choices(products, k=num_items)
    
    for product in selected_products:
        quantity = random.randint(1, 3)
        order_items.append({
            "order_item_id": fake.uuid4(),
            "order_id": order_id,
            "product_id": product["product_id"],
            "quantity": quantity,
            "unit_price": product["price"] # Price at time of purchase
        })

orders_df = pd.DataFrame(orders)
order_items_df = pd.DataFrame(order_items)

orders_df.to_csv("data/raw/orders.csv", index=False)
order_items_df.to_csv("data/raw/order_items.csv", index=False)

print("Data generation complete. Saved to data/raw/")

print("Loading data into DuckDB...")
con = duckdb.connect("ecommerce.duckdb")

# Drop tables if they exist to avoid errors on re-runs
con.execute("DROP TABLE IF EXISTS users")
con.execute("DROP TABLE IF EXISTS products")
con.execute("DROP TABLE IF EXISTS orders")
con.execute("DROP TABLE IF EXISTS order_items")

# Load CSVs directly into DuckDB
con.execute("CREATE TABLE users AS SELECT * FROM read_csv_auto('data/raw/users.csv')")
con.execute("CREATE TABLE products AS SELECT * FROM read_csv_auto('data/raw/products.csv')")
con.execute("CREATE TABLE orders AS SELECT * FROM read_csv_auto('data/raw/orders.csv')")
con.execute("CREATE TABLE order_items AS SELECT * FROM read_csv_auto('data/raw/order_items.csv')")

print("Data loaded into ecommerce.duckdb successfully!")
con.close()
