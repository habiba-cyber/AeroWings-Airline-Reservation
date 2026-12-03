from datetime import datetime
from . import db

class FareType(db.Model):
    __tablename__ = 'fare_types'
    id = db.Column(db.Integer, primary_key=True)
    cabin_class_id = db.Column(db.Integer, db.ForeignKey('cabin_classes.id'), nullable=False)
    fare_name = db.Column(db.String(50), nullable=False) # Saver, Flex, Business
    baggage_kg = db.Column(db.Integer, default=20)
    is_refundable = db.Column(db.Boolean, default=False)
    cabin_class = db.relationship('CabinClass')

class FareRule(db.Model):
    __tablename__ = 'fare_rules'
    id = db.Column(db.Integer, primary_key=True)
    fare_type_id = db.Column(db.Integer, db.ForeignKey('fare_types.id'), nullable=False)
    cancellation_penalty_pct = db.Column(db.Float, default=25.0)
    date_change_fee = db.Column(db.Float, default=40.0)

class FlightPricing(db.Model):
    __tablename__ = 'flight_pricing'
    id = db.Column(db.Integer, primary_key=True)
    flight_master_id = db.Column(db.Integer, db.ForeignKey('flight_master.id'), nullable=False)
    fare_type_id = db.Column(db.Integer, db.ForeignKey('fare_types.id'), nullable=False)
    base_price = db.Column(db.Float, nullable=False)
    fare_type = db.relationship('FareType')

class SeasonalPricingRule(db.Model):
    __tablename__ = 'seasonal_pricing_rules'
    id = db.Column(db.Integer, primary_key=True)
    rule_name = db.Column(db.String(100), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    multiplier = db.Column(db.Float, default=1.25)

class PromoDiscountCode(db.Model):
    __tablename__ = 'promo_discount_codes'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    discount_pct = db.Column(db.Float, default=15.0)
    max_discount = db.Column(db.Float, default=150.0)
    valid_until = db.Column(db.Date)
    is_active = db.Column(db.Boolean, default=True)

class PromoCodeRedemption(db.Model):
    __tablename__ = 'promo_code_redemptions'
    id = db.Column(db.Integer, primary_key=True)
    promo_id = db.Column(db.Integer, db.ForeignKey('promo_discount_codes.id'), nullable=False)
    user_id = db.Column(db.Integer, nullable=True)
    booking_id = db.Column(db.Integer, nullable=False)
    redeemed_at = db.Column(db.DateTime, default=datetime.utcnow)
