
from services.fuel_calculator import FuelCalculator

calculator = FuelCalculator(
    petrol_price=110,
    mileage=40
)

current_km = 5550

# Test 1: Add 2 litres
print("LITRE TEST:")
print(calculator.calculate(current_km, "litres", 2))

# Test 2: Add ₹55 petrol
print("\nPRICE TEST:")
print(calculator.calculate(current_km, "price", 55))

# Test 3: Add 30 KM
print("\nKM TEST:")
print(calculator.calculate(current_km, "km", 30))
