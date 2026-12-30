
from services.database import FuelDatabase

db = FuelDatabase("fuelmate_test.db")

# Update settings
db.update_setting("current_km", 5550)
db.update_setting("petrol_price", 110)
db.update_setting("mileage", 40)

# Read settings
print("SETTINGS:")
print(db.get_settings())

# Add sample fuel history
result = {
    "litres": 2,
    "distance": 80,
    "next_refuel_km": 5630
}

db.add_history(
    current_km=5550,
    mode="litres",
    input_value=2,
    result=result
)

# Read history
print("\nFUEL HISTORY:")

for entry in db.get_history():
    print(entry)
