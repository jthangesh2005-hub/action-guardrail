from faker import Faker
from database import Base, engine, SessionLocal
from models import Customer

Base.metadata.create_all(bind=engine)

fake = Faker()
db = SessionLocal()

if db.query(Customer).count() == 0:

    customers = []

    for _ in range(1000):
        customers.append(
            Customer(
                name=fake.name(),
                email=fake.unique.email()
            )
        )

    db.bulk_save_objects(customers)
    db.commit()

    print("Inserted 1000 customers.")

else:
    print("Customers already exist.")

db.close()