from database import SessionLocal
from models import Customer

db = SessionLocal()

count = db.query(Customer).count()

print(f"Total Customers: {count}")

db.close()