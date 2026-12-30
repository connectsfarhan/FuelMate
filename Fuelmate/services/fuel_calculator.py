
class FuelCalculator:

    def __init__(self, petrol_price=110, mileage=40):
        self.petrol_price = petrol_price
        self.mileage = mileage

    def calculate(self, current_km, mode, value):

        if current_km < 0 or value <= 0:
            raise ValueError("Invalid input values")

        if self.petrol_price <= 0 or self.mileage <= 0:
            raise ValueError("Price and mileage must be positive")

        if mode == "litres":
            litres = value

        elif mode == "price":
            litres = value / self.petrol_price

        elif mode == "km":
            litres = value / self.mileage

        else:
            raise ValueError("Invalid calculation mode")

        distance = litres * self.mileage

        return {
            "litres": round(litres, 2),
            "distance": round(distance, 2),
            "next_refuel_km": round(current_km + distance, 2)
        }
