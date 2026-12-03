from flask import Blueprint, render_template, request
from models import Airport, FlightMaster, FlightInstance, FlightRoute

flights_bp = Blueprint('flights', __name__)

@flights_bp.route('/')
def home():
    airports = Airport.query.all()
    popular_flights = FlightInstance.query.limit(4).all()
    return render_template('index.html', airports=airports, popular_flights=popular_flights)

@flights_bp.route('/flights/search')
def search_flights():
    origin_id = request.args.get('origin', type=int)
    dest_id = request.args.get('destination', type=int)
    
    query = FlightInstance.query.join(FlightMaster).join(FlightRoute)
    if origin_id and dest_id:
        query = query.filter(FlightRoute.origin_airport_id == origin_id, FlightRoute.destination_airport_id == dest_id)
    
    flights = query.all()
    airports = Airport.query.all()
    return render_template('flights/search_results.html', flights=flights, airports=airports, origin_id=origin_id, dest_id=dest_id)
