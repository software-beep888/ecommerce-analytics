import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

np.random.seed(42)
num_customers = 2000
num_products = 50
num_orders = 20000
start_date = datetime(2021, 1, 1)
end_date = datetime(2023, 12, 31)

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Customers
customers = pd.DataFrame({
    'customer_id': range(1, num_customers+1),
    'country': np.random.choice(['UK', 'Germany', 'France', 'USA', 'Canada'], num_customers),
    'signup_date': [start_date + timedelta(days=np.random.randint(0, (end_date-start_date).days)) for _ in range(num_customers)]
})
customers['churn_date'] = np.where(np.random.rand(num_customers) < 0.3,
                                   customers['signup_date'] +
                                   timedelta(days=np.random.randint(30, 365)),
                                   pd.NaT)

# Products with product_name
products = pd.DataFrame({
    'product_id': range(1, num_products+1),
    'product_name': [f'Product_{i}' for i in range(1, num_products+1)],
    'category': np.random.choice(['Electronics', 'Clothing', 'Books', 'Home', 'Sports'], num_products),
    'price': np.round(np.random.uniform(5, 200, num_products), 2)
})

# Create a lookup dictionary for signup dates (faster access)
signup_dict = customers.set_index('customer_id')['signup_date'].to_dict()

# Orders – generate order_date AFTER signup_date
orders = []
for i in range(1, num_orders+1):
    cust = np.random.randint(1, num_customers+1)
    signup = signup_dict[cust]
    # Maximum days from signup to end_date
    max_days = (end_date - signup).days
    # Ensure at least 0 (signup could be on last day)
    if max_days < 0:
        max_days = 0
    # Generate random offset from signup (0 to max_days inclusive)
    days_offset = np.random.randint(0, max_days + 1)
    order_date = signup + timedelta(days=days_offset)

    prod = np.random.randint(1, num_products+1)
    qty = np.random.randint(1, 6)
    price = products.loc[products['product_id'] == prod, 'price'].values[0]
    orders.append([i, cust, order_date, prod, qty, price, qty*price])

orders_df = pd.DataFrame(orders, columns=[
    'order_id', 'customer_id', 'order_date', 'product_id', 'quantity', 'unit_price', 'total_amount'
])

# Save
customers.to_csv('data/customers.csv', index=False)
products.to_csv('data/products.csv', index=False)
orders_df.to_csv('data/orders.csv', index=False)
print("Synthetic data generated in data/ folder.")
