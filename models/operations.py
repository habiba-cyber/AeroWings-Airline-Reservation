from datetime import datetime
from . import db

class FlightMaster(db.Model):
    __tablename__ = 'flight_master'
    id = db.Column(db.Integer, primary_key=True)
    flight_number = db.Column(db.String(10), unique=True, nullable=False)
    route_id = db.Column(db.Integer, db.ForeignKey('flight_routes.id'), nullable=False)
    airline_name = db.Column(db.String(100), default='AeroWings')
    route = db.relationship('FlightRoute')
    instances = db.relationship('FlightInstance', backref='flight_master', lazy=True)

class FlightSchedule(db.Model):
    __tablename__ = 'flight_schedules'
    id = db.Column(db.Integer, primary_key=True)
    flight_master_id = db.Column(db.Integer, db.ForeignKey('flight_master.id'), nullable=False)
    day_of_week = db.Column(db.Integer, nullable=False)
    departure_time = db.Column(db.Time, nullable=False)
    arrival_time = db.Column(db.Time, nullable=False)

class FlightInstance(db.Model):
    __tablename__ = 'flight_instances'
    id = db.Column(db.Integer, primary_key=True)
    flight_master_id = db.Column(db.Integer, db.ForeignKey('flight_master.id'), nullable=False)
    flight_date = db.Column(db.Date, nullable=False)
    aircraft_id = db.Column(db.Integer, db.ForeignKey('aircraft_fleet.id'), nullable=True)
    gate_id = db.Column(db.Integer, db.ForeignKey('airport_gates.id'), nullable=True)
    departure_time_str = db.Column(db.String(10), default='10:30 AM')
    arrival_time_str = db.Column(db.String(10), default='02:45 PM')
    status = db.Column(db.String(30), default='Scheduled')
    aircraft = db.relationship('AircraftFleet')
    gate = db.relationship('AirportGate')

class FlightLayoverSegment(db.Model):
    __tablename__ = 'flight_layover_segments'
    id = db.Column(db.Integer, primary_key=True)
    flight_instance_id = db.Column(db.Integer, db.ForeignKey('flight_instances.id'), nullable=False)
    layover_airport_id = db.Column(db.Integer, db.ForeignKey('airports.id'), nullable=False)
    arrival_time = db.Column(db.DateTime, nullable=False)
    departure_time = db.Column(db.DateTime, nullable=False)
    layover_duration_mins = db.Column(db.Integer, default=90)

class FlightStatusLog(db.Model):
    __tablename__ = 'flight_status_logs'
    id = db.Column(db.Integer, primary_key=True)
    flight_instance_id = db.Column(db.Integer, db.ForeignKey('flight_instances.id'), nullable=False)
    old_status = db.Column(db.String(30))
    new_status = db.Column(db.String(30))
    change_timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    remarks = db.Column(db.String(255))

class FlightDelayReason(db.Model):
    __tablename__ = 'flight_delay_reasons'
    id = db.Column(db.Integer, primary_key=True)
    reason_code = db.Column(db.String(20), unique=True)
    category = db.Column(db.String(50))
    description = db.Column(db.String(200))
