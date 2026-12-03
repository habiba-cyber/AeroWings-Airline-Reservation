from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import all models to register with SQLAlchemy metadata
from .geo import Country, City, Airport, Terminal, AirportGate, FlightRoute
from .fleet import AircraftManufacturer, AircraftModel, AircraftFleet, CabinClass, CabinSection, AircraftSeatConfig
from .operations import FlightMaster, FlightSchedule, FlightInstance, FlightLayoverSegment, FlightStatusLog, FlightDelayReason
from .pricing import FareType, FareRule, FlightPricing, SeasonalPricingRule, PromoDiscountCode, PromoCodeRedemption
from .bookings import Booking, Passenger, BookingPassenger, FlightReservation, SeatReservation, SpecialAssistanceRequest, BookingAuditLog
from .ancillaries import InFlightMeal, PassengerMealOrder, BaggageTier, PassengerExtraBaggage, TravelInsurancePlan, BookingInsurancePurchase
from .checkin import WebCheckin, BoardingPass, BaggageTag, BaggageTrackingEvent, LostBaggageClaim, LostBaggageUpdate
from .users import UserRole, User, LoyaltyProgram, FrequentFlyerMember, PaymentTransaction, RefundTransaction, UserActivityLog
