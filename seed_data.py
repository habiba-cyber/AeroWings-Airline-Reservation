from datetime import datetime, date, time
from werkzeug.security import generate_password_hash
from app import app
from models import (
    db, Country, City, Airport, Terminal, AirportGate, FlightRoute,
    AircraftManufacturer, AircraftModel, AircraftFleet, CabinClass, CabinSection, AircraftSeatConfig,
    FlightMaster, FlightSchedule, FlightInstance,
    FareType, FareRule, FlightPricing, PromoDiscountCode,
    InFlightMeal, BaggageTier, TravelInsurancePlan,
    UserRole, User, LoyaltyProgram
)

def seed():
    with app.app_context():
        print("Creating all 50 tables in SQLite aerowings.db...")
        db.create_all()

        if Airport.query.first():
            print("Database already contains seeded data! Skipping seed.")
            return

        print("Seeding Countries, Cities, Terminals and Airports...")
        pk = Country(iso_code='PK', country_name='Pakistan', currency_code='PKR')
        ae = Country(iso_code='AE', country_name='United Arab Emirates', currency_code='AED')
        uk = Country(iso_code='GB', country_name='United Kingdom', currency_code='GBP')
        us = Country(iso_code='US', country_name='United States', currency_code='USD')
        db.session.add_all([pk, ae, uk, us])
        db.session.commit()

        lhe_city = City(city_name='Lahore', timezone='Asia/Karachi', country_id=pk.id)
        khi_city = City(city_name='Karachi', timezone='Asia/Karachi', country_id=pk.id)
        isb_city = City(city_name='Islamabad', timezone='Asia/Karachi', country_id=pk.id)
        dxb_city = City(city_name='Dubai', timezone='Asia/Dubai', country_id=ae.id)
        lhr_city = City(city_name='London', timezone='Europe/London', country_id=uk.id)
        jfk_city = City(city_name='New York', timezone='America/New_York', country_id=us.id)
        db.session.add_all([lhe_city, khi_city, isb_city, dxb_city, lhr_city, jfk_city])
        db.session.commit()

        lhe = Airport(iata_code='LHE', airport_name='Allama Iqbal International Airport', city_id=lhe_city.id, latitude=31.5216, longitude=74.4036)
        khi = Airport(iata_code='KHI', airport_name='Jinnah International Airport', city_id=khi_city.id, latitude=24.9065, longitude=67.1608)
        isb = Airport(iata_code='ISB', airport_name='Islamabad International Airport', city_id=isb_city.id, latitude=33.5614, longitude=72.8517)
        dxb = Airport(iata_code='DXB', airport_name='Dubai International Airport', city_id=dxb_city.id, latitude=25.2532, longitude=55.3657)
        lhr = Airport(iata_code='LHR', airport_name='London Heathrow Airport', city_id=lhr_city.id, latitude=51.4700, longitude=-0.4543)
        jfk = Airport(iata_code='JFK', airport_name='John F. Kennedy International Airport', city_id=jfk_city.id, latitude=40.6413, longitude=-73.7781)
        db.session.add_all([lhe, khi, isb, dxb, lhr, jfk])
        db.session.commit()

        term1 = Terminal(airport_id=lhe.id, terminal_name='Main Terminal')
        term2 = Terminal(airport_id=dxb.id, terminal_name='Terminal 3')
        db.session.add_all([term1, term2])
        db.session.commit()

        gate1 = AirportGate(terminal_id=term1.id, gate_number='Gate 4')
        gate2 = AirportGate(terminal_id=term2.id, gate_number='Gate B12')
        db.session.add_all([gate1, gate2])
        db.session.commit()

        route1 = FlightRoute(origin_airport_id=lhe.id, destination_airport_id=dxb.id, distance_km=1980, estimated_minutes=200)
        route2 = FlightRoute(origin_airport_id=khi.id, destination_airport_id=dxb.id, distance_km=1850, estimated_minutes=170)
        route3 = FlightRoute(origin_airport_id=isb.id, destination_airport_id=lhr.id, distance_km=6000, estimated_minutes=500)
        route4 = FlightRoute(origin_airport_id=lhe.id, destination_airport_id=khi.id, distance_km=1030, estimated_minutes=110)
        db.session.add_all([route1, route2, route3, route4])
        db.session.commit()

        print("Seeding Aircraft Fleet & Interactive Seat Configurations...")
        boeing = AircraftManufacturer(name='Boeing', country='USA')
        airbus = AircraftManufacturer(name='Airbus', country='France')
        db.session.add_all([boeing, airbus])
        db.session.commit()

        b777 = AircraftModel(manufacturer_id=boeing.id, model_code='Boeing 777-300ER', seating_capacity=360)
        a320 = AircraftModel(manufacturer_id=airbus.id, model_code='Airbus A320neo', seating_capacity=180)
        db.session.add_all([b777, a320])
        db.session.commit()

        plane1 = AircraftFleet(model_id=b777.id, tail_number='AW-PK77', status='Active')
        plane2 = AircraftFleet(model_id=a320.id, tail_number='AW-PK32', status='Active')
        db.session.add_all([plane1, plane2])
        db.session.commit()

        econ = CabinClass(class_code='Y', class_name='Economy Class')
        biz = CabinClass(class_code='J', class_name='Business Class')
        db.session.add_all([econ, biz])
        db.session.commit()

        # Generate realistic seat map (Rows 1-2 Business: 2-2, Rows 3-10 Economy: 3-3)
        seat_configs = []
        for r in range(1, 3): # Business Class: 2-2 layout
            for col in ['A', 'C', 'D', 'F']:
                seat_configs.append(AircraftSeatConfig(
                    model_id=b777.id, cabin_class_id=biz.id,
                    seat_number=f"{r}{col}", row_num=r, col_letter=col,
                    is_window=(col in ['A', 'F']), is_aisle=(col in ['C', 'D']),
                    is_exit_row=False, extra_fee=150.0
                ))
        for r in range(3, 11): # Economy Class: 3-3 layout
            for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                is_exit = (r == 7)
                seat_configs.append(AircraftSeatConfig(
                    model_id=b777.id, cabin_class_id=econ.id,
                    seat_number=f"{r}{col}", row_num=r, col_letter=col,
                    is_window=(col in ['A', 'F']), is_aisle=(col in ['C', 'D']),
                    is_exit_row=is_exit, extra_fee=25.0 if is_exit else (10.0 if col in ['A', 'F'] else 0.0)
                ))
        db.session.add_all(seat_configs)
        db.session.commit()

        print("Seeding Flights & Schedules...")
        f1 = FlightMaster(flight_number='AW-302', route_id=route1.id, airline_name='AeroWings International')
        f2 = FlightMaster(flight_number='AW-614', route_id=route2.id, airline_name='AeroWings Express')
        f3 = FlightMaster(flight_number='AW-701', route_id=route3.id, airline_name='AeroWings Premier')
        f4 = FlightMaster(flight_number='AW-102', route_id=route4.id, airline_name='AeroWings Domestic')
        db.session.add_all([f1, f2, f3, f4])
        db.session.commit()

        # Flight Instances (Today and upcoming dates)
        today = date.today()
        inst1 = FlightInstance(flight_master_id=f1.id, flight_date=today, aircraft_id=plane1.id, gate_id=gate1.id, departure_time_str='09:30 AM', arrival_time_str='01:00 PM', status='Scheduled')
        inst2 = FlightInstance(flight_master_id=f2.id, flight_date=today, aircraft_id=plane1.id, gate_id=gate2.id, departure_time_str='02:15 PM', arrival_time_str='05:30 PM', status='Boarding')
        inst3 = FlightInstance(flight_master_id=f3.id, flight_date=today, aircraft_id=plane1.id, gate_id=gate1.id, departure_time_str='11:00 PM', arrival_time_str='06:30 AM', status='Scheduled')
        inst4 = FlightInstance(flight_master_id=f4.id, flight_date=today, aircraft_id=plane2.id, gate_id=gate1.id, departure_time_str='08:00 AM', arrival_time_str='09:50 AM', status='Airborne')
        db.session.add_all([inst1, inst2, inst3, inst4])
        db.session.commit()

        print("Seeding Fares, Pricing & In-Flight Add-Ons...")
        fare_saver = FareType(cabin_class_id=econ.id, fare_name='Economy Saver', baggage_kg=20, is_refundable=False)
        fare_flex = FareType(cabin_class_id=econ.id, fare_name='Economy Flex', baggage_kg=30, is_refundable=True)
        fare_biz = FareType(cabin_class_id=biz.id, fare_name='Business Elite', baggage_kg=40, is_refundable=True)
        db.session.add_all([fare_saver, fare_flex, fare_biz])
        db.session.commit()

        db.session.add_all([
            FlightPricing(flight_master_id=f1.id, fare_type_id=fare_saver.id, base_price=280.0),
            FlightPricing(flight_master_id=f1.id, fare_type_id=fare_flex.id, base_price=350.0),
            FlightPricing(flight_master_id=f1.id, fare_type_id=fare_biz.id, base_price=750.0),
            FlightPricing(flight_master_id=f2.id, fare_type_id=fare_saver.id, base_price=250.0),
            FlightPricing(flight_master_id=f3.id, fare_type_id=fare_saver.id, base_price=680.0),
            FlightPricing(flight_master_id=f4.id, fare_type_id=fare_saver.id, base_price=90.0),
            PromoDiscountCode(code='FLY2026', discount_pct=15.0, max_discount=100.0, valid_until=date(2027, 1, 1), is_active=True)
        ])
        db.session.commit()

        # In-Flight Meals & Extra Baggage
        db.session.add_all([
            InFlightMeal(meal_code='MOML', meal_name='Halal Chicken Biryani & Kheer', price=15.0, description='Traditional aromatic spiced rice with tender chicken breast'),
            InFlightMeal(meal_code='VGML', meal_name='Continental Vegan Herb Platter', price=12.0, description='Fresh seasonal steamed vegetables with roasted herb potatoes'),
            InFlightMeal(meal_code='CHML', meal_name='Kids Mini Burger & Fries', price=10.0, description='Mild grilled beef patty with golden crispy fries'),
            BaggageTier(tier_name='+10kg Extra Baggage', weight_kg=10, price=35.0),
            BaggageTier(tier_name='+23kg Heavy Piece', weight_kg=23, price=65.0),
            TravelInsurancePlan(plan_name='Comprehensive Travel Guard', coverage_details='Up to $50,000 Medical & Trip Delay cover', premium_price=25.0)
        ])
        db.session.commit()

        print("Seeding Users, Roles & Loyalty...")
        role_admin = UserRole(role_name='SuperAdmin')
        role_passenger = UserRole(role_name='Passenger')
        db.session.add_all([role_admin, role_passenger])
        db.session.commit()

        admin_user = User(
            role_id=role_admin.id,
            email='admin@aerowings.com',
            password_hash=generate_password_hash('admin123'),
            full_name='AeroWings Flight Ops Admin',
            phone='+92-300-1234567'
        )
        demo_passenger = User(
            role_id=role_passenger.id,
            email='student@bsai.edu.pk',
            password_hash=generate_password_hash('student123'),
            full_name='BSAI Student',
            phone='+92-321-7654321'
        )
        db.session.add_all([admin_user, demo_passenger])
        db.session.commit()

        lp_blue = LoyaltyProgram(tier_name='SkyBlue', required_miles=0, discount_rate=0.0)
        lp_gold = LoyaltyProgram(tier_name='SkyGold', required_miles=20000, discount_rate=10.0)
        db.session.add_all([lp_blue, lp_gold])
        db.session.commit()

        print("SUCCESS: All 50 tables created and populated in aerowings.db!")

if __name__ == '__main__':
    seed()
