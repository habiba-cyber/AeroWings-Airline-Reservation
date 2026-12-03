import random
import string
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import (
    db, FlightInstance, FlightPricing, AircraftSeatConfig,
    Booking, Passenger, BookingPassenger, FlightReservation, SeatReservation,
    InFlightMeal, PassengerMealOrder, BaggageTier, PassengerExtraBaggage,
    PaymentTransaction
)

bookings_bp = Blueprint('bookings', __name__)

def generate_pnr():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

def generate_ticket_no():
    return '214-' + ''.join(random.choices(string.digits, k=10))

# STEP 1: PASSENGER INFO & FARE SELECTION
@bookings_bp.route('/booking/passenger/<int:flight_id>', methods=['GET', 'POST'])
def passenger_form(flight_id):
    flight = FlightInstance.query.get_or_404(flight_id)
    fares = FlightPricing.query.filter_by(flight_master_id=flight.flight_master_id).all()

    if request.method == 'POST':
        session['booking_flight_id'] = flight_id
        session['fare_type_id'] = request.form.get('fare_type_id', type=int)
        session['passenger_info'] = {
            'first_name': request.form.get('first_name'),
            'last_name': request.form.get('last_name'),
            'dob': request.form.get('dob'),
            'gender': request.form.get('gender'),
            'nationality': request.form.get('nationality'),
            'passport_number': request.form.get('passport_number'),
            'contact_email': request.form.get('contact_email'),
            'contact_phone': request.form.get('contact_phone')
        }
        return redirect(url_for('bookings.select_seat', flight_id=flight_id))

    return render_template('bookings/passenger_form.html', flight=flight, fares=fares)

# STEP 2: INTERACTIVE CABIN SEAT SELECTION
@bookings_bp.route('/booking/seat/<int:flight_id>', methods=['GET', 'POST'])
def select_seat(flight_id):
    flight = FlightInstance.query.get_or_404(flight_id)
    seats = AircraftSeatConfig.query.filter_by(model_id=flight.aircraft.model_id).order_by(AircraftSeatConfig.row_num, AircraftSeatConfig.col_letter).all()
    
    # Check already reserved seats on this flight instance
    reserved = SeatReservation.query.filter_by(flight_instance_id=flight_id).all()
    reserved_seat_ids = [r.seat_config_id for r in reserved]

    if request.method == 'POST':
        seat_id = request.form.get('selected_seat_id', type=int)
        session['selected_seat_id'] = seat_id
        return redirect(url_for('bookings.add_ons', flight_id=flight_id))

    return render_template('bookings/select_seat.html', flight=flight, seats=seats, reserved_seat_ids=reserved_seat_ids)

# STEP 3: MEALS & EXTRA BAGGAGE
@bookings_bp.route('/booking/addons/<int:flight_id>', methods=['GET', 'POST'])
def add_ons(flight_id):
    flight = FlightInstance.query.get_or_404(flight_id)
    meals = InFlightMeal.query.all()
    baggage_tiers = BaggageTier.query.all()

    if request.method == 'POST':
        session['selected_meal_id'] = request.form.get('meal_id', type=int)
        session['selected_baggage_id'] = request.form.get('baggage_id', type=int)
        return redirect(url_for('bookings.checkout', flight_id=flight_id))

    return render_template('bookings/add_ons.html', flight=flight, meals=meals, baggage_tiers=baggage_tiers)

# STEP 4: PAYMENT SIMULATION & TICKET ISSUANCE
@bookings_bp.route('/booking/checkout/<int:flight_id>', methods=['GET', 'POST'])
def checkout(flight_id):
    flight = FlightInstance.query.get_or_404(flight_id)
    fare_pricing = FlightPricing.query.filter_by(flight_master_id=flight.flight_master_id, fare_type_id=session.get('fare_type_id')).first()
    base_price = fare_pricing.base_price if fare_pricing else 280.0
    
    seat = AircraftSeatConfig.query.get(session.get('selected_seat_id')) if session.get('selected_seat_id') else None
    meal = InFlightMeal.query.get(session.get('selected_meal_id')) if session.get('selected_meal_id') else None
    baggage = BaggageTier.query.get(session.get('selected_baggage_id')) if session.get('selected_baggage_id') else None

    seat_fee = seat.extra_fee if seat else 0.0
    meal_fee = meal.price if meal else 0.0
    baggage_fee = baggage.price if baggage else 0.0
    taxes = 45.0
    total_fare = base_price + seat_fee + meal_fee + baggage_fee + taxes

    if request.method == 'POST':
        p_info = session.get('passenger_info')
        if not p_info:
            flash("Session expired! Please restart your booking.", "danger")
            return redirect(url_for('flights.home'))

        # 1. Create Passenger record
        passenger = Passenger(
            first_name=p_info['first_name'],
            last_name=p_info['last_name'],
            date_of_birth=p_info['dob'],
            gender=p_info['gender'],
            nationality=p_info['nationality'],
            passport_number=p_info['passport_number']
        )
        db.session.add(passenger)
        db.session.flush()

        # 2. Create Master Booking with PNR
        pnr = generate_pnr()
        booking = Booking(
            pnr_code=pnr,
            contact_email=p_info['contact_email'],
            contact_phone=p_info['contact_phone'],
            total_fare=total_fare,
            booking_status='Confirmed'
        )
        db.session.add(booking)
        db.session.flush()

        # 3. Link Passenger to Booking
        bp = BookingPassenger(booking_id=booking.id, passenger_id=passenger.id, passenger_type='Adult')
        db.session.add(bp)

        # 4. Create Flight Reservation
        reservation = FlightReservation(
            booking_id=booking.id,
            passenger_id=passenger.id,
            flight_instance_id=flight.id,
            fare_type_id=session.get('fare_type_id', 1),
            ticket_number=generate_ticket_no()
        )
        db.session.add(reservation)
        db.session.flush()

        # 5. Seat Reservation
        if seat:
            sr = SeatReservation(
                flight_reservation_id=reservation.id,
                flight_instance_id=flight.id,
                passenger_id=passenger.id,
                seat_config_id=seat.id
            )
            db.session.add(sr)

        # 6. Add meal / baggage orders
        if meal:
            db.session.add(PassengerMealOrder(reservation_id=reservation.id, meal_id=meal.id, quantity=1))
        if baggage:
            db.session.add(PassengerExtraBaggage(reservation_id=reservation.id, baggage_tier_id=baggage.id))

        # 7. Payment Transaction
        payment = PaymentTransaction(
            booking_id=booking.id,
            transaction_ref='TXN-' + generate_pnr(),
            payment_method=request.form.get('payment_method', 'Credit Card'),
            amount=total_fare,
            status='Success'
        )
        db.session.add(payment)
        db.session.commit()

        flash(f"Booking Confirmed! Your PNR is {pnr}", "success")
        return redirect(url_for('bookings.confirmation', pnr=pnr))

    return render_template('bookings/checkout.html', flight=flight, base_price=base_price, seat=seat, meal=meal, baggage=baggage, taxes=taxes, total_fare=total_fare)

@bookings_bp.route('/booking/confirmation/<pnr>')
def confirmation(pnr):
    booking = Booking.query.filter_by(pnr_code=pnr.upper()).first_or_404()
    return render_template('bookings/confirmation.html', booking=booking)

# MANAGE BOOKING (PNR)
@bookings_bp.route('/booking/manage', methods=['GET', 'POST'])
def manage_booking():
    booking = None
    if request.method == 'POST':
        pnr = request.form.get('pnr', '').strip().upper()
        booking = Booking.query.filter_by(pnr_code=pnr).first()
        if not booking:
            flash(f"No booking found with PNR: {pnr}", "danger")
    return render_template('bookings/manage_booking.html', booking=booking)

@bookings_bp.route('/booking/cancel/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    booking.booking_status = 'Cancelled'
    db.session.commit()
    flash(f"Booking {booking.pnr_code} has been cancelled successfully.", "warning")
    return redirect(url_for('bookings.manage_booking'))
