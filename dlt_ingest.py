import dlt
import random
from faker import Faker
import datetime

fake = Faker()

# Some realistic product categories and names
CATEGORIES = {
    "Electronics": ["Smartphone", "Laptop", "Wireless Earbuds", "Smartwatch", "4K Monitor"],
    "Apparel": ["Cotton T-Shirt", "Jeans", "Running Shoes", "Winter Jacket", "Sneakers"],
    "Home": ["Coffee Maker", "Blender", "Vacuum Cleaner", "Desk Lamp", "Office Chair"]
}

@dlt.resource(write_disposition="replace")
def shopify_orders_api():
    """
    Simulates a highly complex, nested API response (like Shopify).
    dlt will automatically flatten the JSON and create relational tables!
    """
    # 5 pages of API results
    for page in range(5):
        batch = []
        for _ in range(100):  # 100 orders per page = 500 total orders
            order_total = 0
            line_items = []
            
            # 1 to 4 items per order
            for _ in range(random.randint(1, 4)):
                category = random.choice(list(CATEGORIES.keys()))
                product_name = random.choice(CATEGORIES[category])
                price = round(random.uniform(20.0, 500.0), 2)
                qty = random.randint(1, 3)
                order_total += (price * qty)
                
                line_items.append({
                    "product_id": fake.uuid4()[:8],
                    "product_name": product_name,
                    "category": category,
                    "unit_price": price,
                    "quantity": qty
                })

            batch.append({
                "order_id": fake.uuid4(),
                "customer_id": fake.uuid4()[:8],
                "created_at": fake.date_time_between(start_date='-1y', end_date='now').isoformat(),
                "total_amount": round(order_total, 2),
                "status": random.choices(["completed", "refunded", "cancelled"], weights=[0.85, 0.10, 0.05])[0],
                "discount_applied": random.choice([None, "WELCOME10", "SUMMER20", "BFCM50"]),
                "marketing_channel": random.choice(["Organic Search", "Paid Social", "Email", "Direct"]),
                
                # Nested Customer Demographics
                "customer": {
                    "age": random.randint(18, 65),
                    "gender": random.choice(["M", "F", "Prefer not to say"]),
                    "country": fake.country(),
                    "is_loyalty_member": random.choice([True, False])
                },
                
                # Nested Array of Items
                "line_items": line_items
            })
        yield batch

def main():
    print("🚀 Starting complex dlt ingestion...")
    
    # Configure the dlt pipeline
    pipeline = dlt.pipeline(
        pipeline_name="complex_ecommerce",
        destination=dlt.destinations.duckdb("ecommerce.duckdb"),
        dataset_name="raw_shopify"
    )
    
    # Run the pipeline
    load_info = pipeline.run(shopify_orders_api())
    
    print(f"✅ Ingestion Complete!")
    print("Notice how dlt automatically created 'raw_shopify_orders' AND 'raw_shopify_orders__line_items' tables!")
    print(load_info)

if __name__ == "__main__":
    main()
