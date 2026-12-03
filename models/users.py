from datetime import datetime
from . import db

class UserRole(db.Model):
    __tablename__ = 'user_roles'
    id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(50), unique=True, nullable=False)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey('user_roles.id'), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    role = db.relationship('UserRole')

class LoyaltyProgram(db.Model):
    __tablename__ = 'loyalty_programs'
    id = db.Column(db.Integer, primary_key=True)
    tier_name = db.Column(db.String(30), nullable=False)
    required_miles = db.Column(db.Integer, default=0)
    discount_rate = db.Column(db.Float, default=0.0)

class FrequentFlyerMember(db.Model):
    __tablename__ = 'frequent_flyer_members'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    membership_no = db.Column(db.String(30), unique=True, nullable=False)
    tier_id = db.Column(db.Integer, db.ForeignKey('loyalty_programs.id'), nullable=False)
    accumulated_miles = db.Column(db.Integer, default=500)
    tier = db.relationship('LoyaltyProgram')

class PaymentTransaction(db.Model):
    __tablename__ = 'payment_transactions'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    transaction_ref = db.Column(db.String(50), unique=True)
    payment_method = db.Column(db.String(50), default='Credit Card')
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Success')
    paid_at = db.Column(db.DateTime, default=datetime.utcnow)

class RefundTransaction(db.Model):
    __tablename__ = 'refund_transactions'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    refund_amount = db.Column(db.Float, nullable=False)
    penalty_deducted = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='Processed')

class UserActivityLog(db.Model):
    __tablename__ = 'user_activity_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    activity_description = db.Column(db.String(255), nullable=False)
    ip_address = db.Column(db.String(50), default='127.0.0.1')
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
