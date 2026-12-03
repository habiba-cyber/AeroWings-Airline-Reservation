from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import (
    db, FlightInstance, FlightMaster, FlightRoute, Airport,
    Booking, Passenger, BookingPassenger, FlightReservation, SeatReservation,
    AircraftFleet, AircraftModel, FareType, FlightPricing, PaymentTransaction,
    PassengerMealOrder, PassengerExtraBaggage
)

admin_bp = Blueprint('admin', __name__)

# ----------------- 1. DASHBOARD OVERVIEW -----------------
@admin_bp.route('/admin')
def admin_dashboard():
    flights = FlightInstance.query.order_by(FlightInstance.id.desc()).all()
    bookings_count = Booking.query.count()
    passengers_count = Passenger.query.count()
    revenue = db.session.query(db.func.sum(Booking.total_fare)).scalar() or 0.0
    recent_bookings = Booking.query.order_by(Booking.id.desc()).limit(6).all()
    fleet = AircraftFleet.query.all()
    return render_template(
        'admin/dashboard.html',
        active_page='dashboard',
        flights=flights,
        bookings_count=bookings_count,
        passengers_count=passengers_count,
        revenue=revenue,
        recent_bookings=recent_bookings,
        fleet=fleet
    )

# ----------------- 2. FLIGHTS CRUD -----------------
@admin_bp.route('/admin/flights')
def admin_flights():
    flights = FlightInstance.query.order_by(FlightInstance.id.desc()).all()
    return render_template(
        'admin/flights.html',
        active_page='flights',
        flights=flights
    )

@admin_bp.route('/admin/flights/new', methods=['GET', 'POST'])
def admin_flight_create():
    airports = Airport.query.all()
    fleet = AircraftFleet.query.all()

    if request.method == 'POST':
        flight_number = request.form.get('flight_number', '').strip().upper()
        airline_name = request.form.get('airline_name', '').strip() or 'AeroWings International'
        origin_id = request.form.get('origin_id', type=int)
        destination_id = request.form.get('destination_id', type=int)
        flight_date_str = request.form.get('flight_date')
        departure_time = request.form.get('departure_time', '10:30 AM')
        arrival_time = request.form.get('arrival_time', '02:45 PM')
        aircraft_id = request.form.get('aircraft_id', type=int)
        base_price = request.form.get('base_price', type=float) or 280.0
        status = request.form.get('status', 'Scheduled')

        if origin_id == destination_id:
            flash("Origin and Destination airports cannot be identical!", "danger")
            return redirect(url_for('admin.admin_flight_create'))

        try:
            # 1. Find or create FlightRoute
            route = FlightRoute.query.filter_by(
                origin_airport_id=origin_id,
                destination_airport_id=destination_id
            ).first()
            if not route:
                route = FlightRoute(
                    origin_airport_id=origin_id,
                    destination_airport_id=destination_id,
                    distance_km=1800,
                    estimated_minutes=190
                )
                db.session.add(route)
                db.session.flush()

            # 2. Find or create FlightMaster
            flight_master = FlightMaster.query.filter_by(flight_number=flight_number).first()
            if not flight_master:
                flight_master = FlightMaster(
                    flight_number=flight_number,
                    route_id=route.id,
                    airline_name=airline_name
                )
                db.session.add(flight_master)
                db.session.flush()
            else:
                flight_master.route_id = route.id
                flight_master.airline_name = airline_name

            # 3. Create or update default pricing for Economy Saver
            fare_saver = FareType.query.filter_by(fare_name='Economy Saver').first()
            if fare_saver:
                pricing = FlightPricing.query.filter_by(
                    flight_master_id=flight_master.id,
                    fare_type_id=fare_saver.id
                ).first()
                if not pricing:
                    db.session.add(FlightPricing(
                        flight_master_id=flight_master.id,
                        fare_type_id=fare_saver.id,
                        base_price=base_price
                    ))
                else:
                    pricing.base_price = base_price

            # 4. Create FlightInstance
            flight_date = datetime.strptime(flight_date_str, '%Y-%m-%d').date()
            flight_instance = FlightInstance(
                flight_master_id=flight_master.id,
                flight_date=flight_date,
                aircraft_id=aircraft_id if aircraft_id else None,
                departure_time_str=departure_time,
                arrival_time_str=arrival_time,
                status=status
            )
            db.session.add(flight_instance)
            db.session.commit()

            flash(f"Flight {flight_number} successfully scheduled and active for bookings!", "success")
            return redirect(url_for('admin.admin_flights'))

        except Exception as e:
            db.session.rollback()
            flash(f"Error creating flight: {str(e)}", "danger")
            return redirect(url_for('admin.admin_flight_create'))

    return render_template(
        'admin/flight_form.html',
        active_page='new_flight',
        flight=None,
        airports=airports,
        fleet=fleet,
        base_price=280.0
    )

@admin_bp.route('/admin/flights/edit/<int:flight_id>', methods=['GET', 'POST'])
def admin_flight_edit(flight_id):
    flight = FlightInstance.query.get_or_404(flight_id)
    airports = Airport.query.all()
    fleet = AircraftFleet.query.all()
    pricing = FlightPricing.query.filter_by(flight_master_id=flight.flight_master_id).first()
    current_price = pricing.base_price if pricing else 280.0

    if request.method == 'POST':
        flight_number = request.form.get('flight_number', '').strip().upper()
        airline_name = request.form.get('airline_name', '').strip() or 'AeroWings'
        origin_id = request.form.get('origin_id', type=int)
        destination_id = request.form.get('destination_id', type=int)
        flight_date_str = request.form.get('flight_date')
        departure_time = request.form.get('departure_time')
        arrival_time = request.form.get('arrival_time')
        aircraft_id = request.form.get('aircraft_id', type=int)
        base_price = request.form.get('base_price', type=float) or 280.0
        status = request.form.get('status', 'Scheduled')

        if origin_id == destination_id:
            flash("Origin and Destination cannot be the same!", "danger")
            return redirect(url_for('admin.admin_flight_edit', flight_id=flight.id))

        try:
            # Update route
            route = FlightRoute.query.filter_by(
                origin_airport_id=origin_id,
                destination_airport_id=destination_id
            ).first()
            if not route:
                route = FlightRoute(
                    origin_airport_id=origin_id,
                    destination_airport_id=destination_id,
                    distance_km=1800,
                    estimated_minutes=190
                )
                db.session.add(route)
                db.session.flush()

            # Update FlightMaster
            flight.flight_master.flight_number = flight_number
            flight.flight_master.airline_name = airline_name
            flight.flight_master.route_id = route.id

            # Update FlightInstance
            flight.flight_date = datetime.strptime(flight_date_str, '%Y-%m-%d').date()
            flight.departure_time_str = departure_time
            flight.arrival_time_str = arrival_time
            flight.aircraft_id = aircraft_id if aircraft_id else None
            flight.status = status

            # Update Pricing
            if pricing:
                pricing.base_price = base_price

            db.session.commit()
            flash(f"Flight {flight_number} details successfully updated!", "success")
            return redirect(url_for('admin.admin_flights'))

        except Exception as e:
            db.session.rollback()
            flash(f"Error updating flight: {str(e)}", "danger")

    return render_template(
        'admin/flight_form.html',
        active_page='flights',
        flight=flight,
        airports=airports,
        fleet=fleet,
        base_price=current_price
    )

@admin_bp.route('/admin/flights/delete/<int:flight_id>', methods=['POST'])
def admin_flight_delete(flight_id):
    flight = FlightInstance.query.get_or_404(flight_id)
    flight_num = flight.flight_master.flight_number
    try:
        # Delete associated reservations and seat reservations cleanly
        SeatReservation.query.filter_by(flight_instance_id=flight.id).delete()
        FlightReservation.query.filter_by(flight_instance_id=flight.id).delete()
        db.session.delete(flight)
        db.session.commit()
        flash(f"Flight {flight_num} has been deleted successfully from database.", "warning")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete flight: {str(e)}", "danger")
    return redirect(url_for('admin.admin_flights'))

@admin_bp.route('/admin/flight/status/<int:flight_id>', methods=['POST'])
def update_flight_status(flight_id):
    flight = FlightInstance.query.get_or_404(flight_id)
    flight.status = request.form.get('status')
    db.session.commit()
    flash(f"Flight {flight.flight_master.flight_number} status updated to {flight.status}!", "success")
    # Redirect back to referring page if available
    ref = request.referrer
    if ref and ('/admin/flights' in ref):
        return redirect(url_for('admin.admin_flights'))
    return redirect(url_for('admin.admin_dashboard'))

# ----------------- 3. BOOKINGS MANAGEMENT -----------------
@admin_bp.route('/admin/bookings')
def admin_bookings():
    bookings = Booking.query.order_by(Booking.id.desc()).all()
    confirmed_count = sum(1 for b in bookings if b.booking_status == 'Confirmed')
    cancelled_count = sum(1 for b in bookings if b.booking_status != 'Confirmed')
    revenue = db.session.query(db.func.sum(Booking.total_fare)).scalar() or 0.0
    return render_template(
        'admin/bookings.html',
        active_page='bookings',
        bookings=bookings,
        confirmed_count=confirmed_count,
        cancelled_count=cancelled_count,
        revenue=revenue
    )

@admin_bp.route('/admin/bookings/status/<int:booking_id>', methods=['POST'])
def admin_booking_status(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.booking_status == 'Confirmed':
        booking.booking_status = 'Cancelled'
        flash(f"Booking {booking.pnr_code} status set to Cancelled.", "warning")
    else:
        booking.booking_status = 'Confirmed'
        flash(f"Booking {booking.pnr_code} restored to Confirmed.", "success")
    db.session.commit()
    return redirect(url_for('admin.admin_bookings'))

@admin_bp.route('/admin/bookings/delete/<int:booking_id>', methods=['POST'])
def admin_booking_delete(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    pnr = booking.pnr_code
    try:
        # Cleanly remove child relations
        reservations = FlightReservation.query.filter_by(booking_id=booking.id).all()
        for r in reservations:
            SeatReservation.query.filter_by(flight_reservation_id=r.id).delete()
            PassengerMealOrder.query.filter_by(reservation_id=r.id).delete()
            PassengerExtraBaggage.query.filter_by(reservation_id=r.id).delete()
            db.session.delete(r)

        BookingPassenger.query.filter_by(booking_id=booking.id).delete()
        PaymentTransaction.query.filter_by(booking_id=booking.id).delete()
        db.session.delete(booking)
        db.session.commit()
        flash(f"Booking {pnr} permanently deleted from records.", "warning")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete booking: {str(e)}", "danger")
    return redirect(url_for('admin.admin_bookings'))

# ----------------- 4. PASSENGERS DIRECTORY -----------------
@admin_bp.route('/admin/passengers')
def admin_passengers():
    passengers = Passenger.query.order_by(Passenger.id.desc()).all()
    return render_template(
        'admin/passengers.html',
        active_page='passengers',
        passengers=passengers
    )

@admin_bp.route('/admin/passengers/delete/<int:passenger_id>', methods=['POST'])
def admin_passenger_delete(passenger_id):
    passenger = Passenger.query.get_or_404(passenger_id)
    name = f"{passenger.first_name} {passenger.last_name}"
    try:
        BookingPassenger.query.filter_by(passenger_id=passenger.id).delete()
        SeatReservation.query.filter_by(passenger_id=passenger.id).delete()
        FlightReservation.query.filter_by(passenger_id=passenger.id).delete()
        db.session.delete(passenger)
        db.session.commit()
        flash(f"Passenger {name} deleted from database.", "warning")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete passenger: {str(e)}", "danger")
    return redirect(url_for('admin.admin_passengers'))

# ----------------- 5. AIRCRAFT FLEET MANAGEMENT -----------------
@admin_bp.route('/admin/fleet')
def admin_fleet():
    fleet = AircraftFleet.query.all()
    models = AircraftModel.query.all()
    return render_template(
        'admin/fleet.html',
        active_page='fleet',
        fleet=fleet,
        models=models
    )

@admin_bp.route('/admin/fleet/new', methods=['POST'])
def admin_fleet_create():
    tail_number = request.form.get('tail_number', '').strip().upper()
    model_id = request.form.get('model_id', type=int)
    status = request.form.get('status', 'Active')

    if not tail_number or not model_id:
        flash("Tail number and aircraft model are required!", "danger")
        return redirect(url_for('admin.admin_fleet'))

    existing = AircraftFleet.query.filter_by(tail_number=tail_number).first()
    if existing:
        flash(f"Aircraft with tail number {tail_number} already exists in fleet!", "danger")
        return redirect(url_for('admin.admin_fleet'))

    new_plane = AircraftFleet(tail_number=tail_number, model_id=model_id, status=status)
    db.session.add(new_plane)
    db.session.commit()
    flash(f"Aircraft {tail_number} added to fleet inventory!", "success")
    return redirect(url_for('admin.admin_fleet'))

@admin_bp.route('/admin/fleet/status/<int:fleet_id>', methods=['POST'])
def admin_fleet_status(fleet_id):
    plane = AircraftFleet.query.get_or_404(fleet_id)
    plane.status = 'Maintenance' if plane.status == 'Active' else 'Active'
    db.session.commit()
    flash(f"Aircraft {plane.tail_number} status updated to {plane.status}!", "info")
    return redirect(url_for('admin.admin_fleet'))
