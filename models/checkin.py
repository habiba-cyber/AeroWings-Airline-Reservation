from datetime import datetime
from . import db

class WebCheckin(db.Model):
    __tablename__ = 'web_checkins'
    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey('flight_reservations.id'), nullable=False)
    checkin_timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    ip_address = db.Column(db.String(50), default='127.0.0.1')
    reservation = db.relationship('FlightReservation')
    boarding_pass = db.relationship('BoardingPass', backref='checkin', uselist=False)

class BoardingPass(db.Model):
    __tablename__ = 'boarding_passes'
    id = db.Column(db.Integer, primary_key=True)
    checkin_id = db.Column(db.Integer, db.ForeignKey('web_checkins.id'), nullable=False)
    barcode_hash = db.Column(db.String(100), unique=True)
    boarding_group = db.Column(db.String(5), default='Zone A')
    sequence_number = db.Column(db.Integer, default=12)

class BaggageTag(db.Model):
    __tablename__ = 'baggage_tags'
    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey('flight_reservations.id'), nullable=False)
    tag_barcode_number = db.Column(db.String(30), unique=True)
    weight_kg = db.Column(db.Float, default=23.0)

class BaggageTrackingEvent(db.Model):
    __tablename__ = 'baggage_tracking_events'
    id = db.Column(db.Integer, primary_key=True)
    baggage_tag_id = db.Column(db.Integer, db.ForeignKey('baggage_tags.id'), nullable=False)
    airport_id = db.Column(db.Integer, db.ForeignKey('airports.id'), nullable=False)
    event_type = db.Column(db.String(50))
    event_timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class LostBaggageClaim(db.Model):
    __tablename__ = 'lost_baggage_claims'
    id = db.Column(db.Integer, primary_key=True)
    baggage_tag_id = db.Column(db.Integer, db.ForeignKey('baggage_tags.id'), nullable=False)
    passenger_id = db.Column(db.Integer, db.ForeignKey('passengers.id'), nullable=False)
    claim_status = db.Column(db.String(30), default='Searching')
    reported_date = db.Column(db.DateTime, default=datetime.utcnow)

class LostBaggageUpdate(db.Model):
    __tablename__ = 'lost_baggage_updates'
    id = db.Column(db.Integer, primary_key=True)
    claim_id = db.Column(db.Integer, db.ForeignKey('lost_baggage_claims.id'), nullable=False)
    update_notes = db.Column(db.String(255))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
