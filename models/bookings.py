from datetime import datetime
from . import db

class Booking(db.Model):
    __tablename__ = 'bookings'
    id = db.Column(db.Integer, primary_key=True)
    pnr_code = db.Column(db.String(6), unique=True, nullable=False) # e.g. AW9X1B
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    contact_email = db.Column(db.String(120), nullable=False)
    contact_phone = db.Column(db.String(30), nullable=False)
    total_fare = db.Column(db.Float, nullable=False)
    booking_status = db.Column(db.String(20), default='Confirmed')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reservations = db.relationship('FlightReservation', backref='booking', lazy=True)

class Passenger(db.Model):
    __tablename__ = 'passengers'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(60), nullable=False)
    last_name = db.Column(db.String(60), nullable=False)
    date_of_birth = db.Column(db.String(20), nullable=False)
    gender = db.Column(db.String(10))
    nationality = db.Column(db.String(50))
    passport_number = db.Column(db.String(30), nullable=False)
    passport_expiry = db.Column(db.String(20))

class BookingPassenger(db.Model):
    __tablename__ = 'booking_passengers'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    passenger_id = db.Column(db.Integer, db.ForeignKey('passengers.id'), nullable=False)
    passenger_type = db.Column(db.String(10), default='Adult')

class FlightReservation(db.Model):
    __tablename__ = 'flight_reservations'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    passenger_id = db.Column(db.Integer, db.ForeignKey('passengers.id'), nullable=False)
    flight_instance_id = db.Column(db.Integer, db.ForeignKey('flight_instances.id'), nullable=False)
    fare_type_id = db.Column(db.Integer, db.ForeignKey('fare_types.id'), nullable=False)
    ticket_number = db.Column(db.String(20), unique=True)
    passenger = db.relationship('Passenger')
    flight_instance = db.relationship('FlightInstance')
    fare_type = db.relationship('FareType')
    seat_reservation = db.relationship('SeatReservation', backref='reservation', uselist=False)

class SeatReservation(db.Model):
    __tablename__ = 'seat_reservations'
    id = db.Column(db.Integer, primary_key=True)
    flight_reservation_id = db.Column(db.Integer, db.ForeignKey('flight_reservations.id'), nullable=True)
    flight_instance_id = db.Column(db.Integer, db.ForeignKey('flight_instances.id'), nullable=False)
    passenger_id = db.Column(db.Integer, db.ForeignKey('passengers.id'), nullable=False)
    seat_config_id = db.Column(db.Integer, db.ForeignKey('aircraft_seat_configs.id'), nullable=False)
    reserved_at = db.Column(db.DateTime, default=datetime.utcnow)
    seat = db.relationship('AircraftSeatConfig')

class SpecialAssistanceRequest(db.Model):
    __tablename__ = 'special_assistance_requests'
    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey('flight_reservations.id'), nullable=False)
    request_type = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='Requested')

class BookingAuditLog(db.Model):
    __tablename__ = 'booking_audit_logs'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    action_taken = db.Column(db.String(100), nullable=False)
    action_by = db.Column(db.String(50), default='System')
    action_timestamp = db.Column(db.DateTime, default=datetime.utcnow)
