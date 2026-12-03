from . import db

class AircraftManufacturer(db.Model):
    __tablename__ = 'aircraft_manufacturers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    country = db.Column(db.String(50))

class AircraftModel(db.Model):
    __tablename__ = 'aircraft_models'
    id = db.Column(db.Integer, primary_key=True)
    manufacturer_id = db.Column(db.Integer, db.ForeignKey('aircraft_manufacturers.id'), nullable=False)
    model_code = db.Column(db.String(50), nullable=False) # e.g. Boeing 777-300ER
    seating_capacity = db.Column(db.Integer, default=300)

class AircraftFleet(db.Model):
    __tablename__ = 'aircraft_fleet'
    id = db.Column(db.Integer, primary_key=True)
    model_id = db.Column(db.Integer, db.ForeignKey('aircraft_models.id'), nullable=False)
    tail_number = db.Column(db.String(20), unique=True, nullable=False)
    status = db.Column(db.String(20), default='Active')
    model = db.relationship('AircraftModel')

class CabinClass(db.Model):
    __tablename__ = 'cabin_classes'
    id = db.Column(db.Integer, primary_key=True)
    class_code = db.Column(db.String(5), unique=True, nullable=False) # Y, J, F
    class_name = db.Column(db.String(50), nullable=False)

class CabinSection(db.Model):
    __tablename__ = 'cabin_sections'
    id = db.Column(db.Integer, primary_key=True)
    model_id = db.Column(db.Integer, db.ForeignKey('aircraft_models.id'), nullable=False)
    cabin_class_id = db.Column(db.Integer, db.ForeignKey('cabin_classes.id'), nullable=False)
    deck_level = db.Column(db.String(20), default='Main')

class AircraftSeatConfig(db.Model):
    __tablename__ = 'aircraft_seat_configs'
    id = db.Column(db.Integer, primary_key=True)
    model_id = db.Column(db.Integer, db.ForeignKey('aircraft_models.id'), nullable=False)
    cabin_class_id = db.Column(db.Integer, db.ForeignKey('cabin_classes.id'), nullable=False)
    seat_number = db.Column(db.String(5), nullable=False)
    row_num = db.Column(db.Integer, nullable=False)
    col_letter = db.Column(db.String(1), nullable=False)
    is_window = db.Column(db.Boolean, default=False)
    is_aisle = db.Column(db.Boolean, default=False)
    is_exit_row = db.Column(db.Boolean, default=False)
    extra_fee = db.Column(db.Float, default=0.0)
    cabin_class = db.relationship('CabinClass')
