from flask import Flask
from config import Config
from models import db
from blueprints import flights_bp, bookings_bp, checkin_bp, admin_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize SQLAlchemy ORM with Flask app
    db.init_app(app)

    # Register Modular Flask Blueprints
    app.register_blueprint(flights_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(checkin_bp)
    app.register_blueprint(admin_bp)

    return app

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
