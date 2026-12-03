from . import db

class InFlightMeal(db.Model):
    __tablename__ = 'in_flight_meals'
    id = db.Column(db.Integer, primary_key=True)
    meal_code = db.Column(db.String(10), unique=True)
    meal_name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, default=15.0)
    description = db.Column(db.String(200))

class PassengerMealOrder(db.Model):
    __tablename__ = 'passenger_meal_orders'
    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey('flight_reservations.id'), nullable=False)
    meal_id = db.Column(db.Integer, db.ForeignKey('in_flight_meals.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    meal = db.relationship('InFlightMeal')

class BaggageTier(db.Model):
    __tablename__ = 'baggage_tiers'
    id = db.Column(db.Integer, primary_key=True)
    tier_name = db.Column(db.String(50), nullable=False)
    weight_kg = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)

class PassengerExtraBaggage(db.Model):
    __tablename__ = 'passenger_extra_baggage'
    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey('flight_reservations.id'), nullable=False)
    baggage_tier_id = db.Column(db.Integer, db.ForeignKey('baggage_tiers.id'), nullable=False)
    tier = db.relationship('BaggageTier')

class TravelInsurancePlan(db.Model):
    __tablename__ = 'travel_insurance_plans'
    id = db.Column(db.Integer, primary_key=True)
    plan_name = db.Column(db.String(100), nullable=False)
    coverage_details = db.Column(db.String(255))
    premium_price = db.Column(db.Float, default=30.0)

class BookingInsurancePurchase(db.Model):
    __tablename__ = 'booking_insurance_purchases'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey('travel_insurance_plans.id'), nullable=False)
    policy_number = db.Column(db.String(50), unique=True)
