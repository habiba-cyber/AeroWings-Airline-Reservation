from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Booking, WebCheckin, BoardingPass

checkin_bp = Blueprint('checkin', __name__)

@checkin_bp.route('/checkin', methods=['GET', 'POST'])
def checkin():
    if request.method == 'POST':
        pnr = request.form.get('pnr', '').strip().upper()
        booking = Booking.query.filter_by(pnr_code=pnr, booking_status='Confirmed').first()
        if not booking or not booking.reservations:
            flash("Invalid or unconfirmed PNR for check-in!", "danger")
            return redirect(url_for('checkin.checkin'))
        
        reservation = booking.reservations[0]
        # Check if already checked in
        existing_checkin = WebCheckin.query.filter_by(reservation_id=reservation.id).first()
        if not existing_checkin:
            wc = WebCheckin(reservation_id=reservation.id)
            db.session.add(wc)
            db.session.flush()
            bp = BoardingPass(checkin_id=wc.id, barcode_hash=f"BC-{booking.pnr_code}-{reservation.id}")
            db.session.add(bp)
            db.session.commit()
            flash("Check-in successful! Your digital boarding pass is ready.", "success")
        
        return redirect(url_for('checkin.boarding_pass', pnr=pnr))
    return render_template('checkin/checkin_form.html')

@checkin_bp.route('/checkin/boarding-pass/<pnr>')
def boarding_pass(pnr):
    booking = Booking.query.filter_by(pnr_code=pnr.upper()).first_or_404()
    reservation = booking.reservations[0] if booking.reservations else None
    checkin_rec = WebCheckin.query.filter_by(reservation_id=reservation.id).first() if reservation else None
    return render_template('checkin/boarding_pass.html', booking=booking, reservation=reservation, checkin=checkin_rec)
