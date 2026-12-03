from . import db

class Country(db.Model):
    __tablename__ = 'countries'
    id = db.Column(db.Integer, primary_key=True)
    iso_code = db.Column(db.String(3), unique=True, nullable=False)
    country_name = db.Column(db.String(100), nullable=False)
    currency_code = db.Column(db.String(5), default='USD')
    cities = db.relationship('City', backref='country', lazy=True)

class City(db.Model):
    __tablename__ = 'cities'
    id = db.Column(db.Integer, primary_key=True)
    city_name = db.Column(db.String(100), nullable=False)
    timezone = db.Column(db.String(50), default='UTC')
    country_id = db.Column(db.Integer, db.ForeignKey('countries.id'), nullable=False)
    airports = db.relationship('Airport', backref='city', lazy=True)

class Airport(db.Model):
    __tablename__ = 'airports'
    id = db.Column(db.Integer, primary_key=True)
    iata_code = db.Column(db.String(3), unique=True, nullable=False)
    airport_name = db.Column(db.String(150), nullable=False)
    city_id = db.Column(db.Integer, db.ForeignKey('cities.id'), nullable=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    terminals = db.relationship('Terminal', backref='airport', lazy=True)

class Terminal(db.Model):
    __tablename__ = 'terminals'
    id = db.Column(db.Integer, primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey('airports.id'), nullable=False)
    terminal_name = db.Column(db.String(50), nullable=False)
    gates = db.relationship('AirportGate', backref='terminal', lazy=True)

class AirportGate(db.Model):
    __tablename__ = 'airport_gates'
    id = db.Column(db.Integer, primary_key=True)
    terminal_id = db.Column(db.Integer, db.ForeignKey('terminals.id'), nullable=False)
    gate_number = db.Column(db.String(10), nullable=False)

class FlightRoute(db.Model):
    __tablename__ = 'flight_routes'
    id = db.Column(db.Integer, primary_key=True)
    origin_airport_id = db.Column(db.Integer, db.ForeignKey('airports.id'), nullable=False)
    destination_airport_id = db.Column(db.Integer, db.ForeignKey('airports.id'), nullable=False)
    distance_km = db.Column(db.Integer, default=1200)
    estimated_minutes = db.Column(db.Integer, default=150)
    origin = db.relationship('Airport', foreign_keys=[origin_airport_id])
    destination = db.relationship('Airport', foreign_keys=[destination_airport_id])
