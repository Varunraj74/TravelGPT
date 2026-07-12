"""
Initialise the sample database with a demo user and sample trip.
Run once: python init_db.py
"""
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from app import app
from extensions import db
from models import User, Trip, Itinerary
import json


def seed():
    with app.app_context():
        db.create_all()

        # Skip if already seeded
        if User.query.filter_by(username="demo").first():
            print("Database already seeded. Skipping.")
            return

        # Demo user
        user = User(
            username="demo",
            email="demo@travelai.com",
            full_name="Demo Traveller",
        )
        user.set_password("demo1234")
        db.session.add(user)
        db.session.flush()

        # Sample trip 1 — Paris
        trip1 = Trip(
            user_id=user.id,
            trip_name="Paris Romantic Escape",
            origin="London",
            destination="Paris",
            start_date="2025-09-10",
            end_date="2025-09-15",
            num_travelers=2,
            budget=2500,
            currency="EUR",
            transport_type="train",
            accommodation_type="hotel",
            interests="historical, food, art",
            status="upcoming",
            is_favorite=True,
        )
        db.session.add(trip1)
        db.session.flush()

        itin1 = Itinerary(
            trip_id=trip1.id,
            full_itinerary="""## Day 1 — Arrival & Eiffel Tower
**Morning:** Arrive at Gare du Nord via Eurostar. Check in to your hotel near the Marais district.
**Afternoon:** Walk along the Seine to the Eiffel Tower. Book evening tickets for the summit.
**Evening:** Dinner at a traditional French brasserie near Champ de Mars.

## Day 2 — Louvre & Montmartre
**Morning:** Spend the morning at the Louvre Museum — allow at least 3 hours.
**Afternoon:** Explore the bohemian neighbourhood of Montmartre and Sacré-Cœur Basilica.
**Evening:** Wine tasting and cheese platter at a local cave à vin.

## Day 3 — Versailles Day Trip
**Morning:** Take the RER C to the Palace of Versailles. Arrive early to beat the crowds.
**Afternoon:** Explore the Hall of Mirrors and the spectacular palace gardens.
**Evening:** Return to Paris for dinner at a Michelin-starred restaurant.

## Day 4 — Culture & Shopping
**Morning:** Visit the Musée d'Orsay for Impressionist art.
**Afternoon:** Shop along the Champs-Élysées and visit the Arc de Triomphe.
**Evening:** Seine river cruise by night.

## Day 5 — Departure
**Morning:** Final croissant and café au lait. Visit the charming Saint-Germain-des-Prés.
**Afternoon:** Depart from Gare du Nord back to London.""",
            attractions="""1. Eiffel Tower — Iconic iron lattice tower, best visited at sunset or evening.
2. The Louvre Museum — World's largest art museum housing the Mona Lisa.
3. Notre-Dame Cathedral — Gothic masterpiece (reconstruction ongoing).
4. Sacré-Cœur Basilica — Stunning views over Paris from Montmartre.
5. Palace of Versailles — Royal palace and gardens, 30 min from Paris.
6. Musée d'Orsay — Best Impressionist collection in the world.
7. Arc de Triomphe — Climb to the top for panoramic views.
8. Seine River — Walk the riverbanks, a UNESCO World Heritage site.
9. Marais District — Historic neighbourhood with art galleries and cafés.
10. Pompidou Centre — Modern art museum with striking architecture.""",
            restaurants="""1. Le Jules Verne — Fine dining inside the Eiffel Tower, $$$$
2. Café de Flore — Iconic Saint-Germain literary café, $$
3. L'As du Fallafel — Best falafel in the Marais, $
4. Septime — Modern French bistronomy, Michelin-starred, $$$
5. Ladurée — Famous for macarons and afternoon tea, $$
6. Bouillon Racine — Art Nouveau brasserie, traditional French, $$
7. Pierre Hermé — Legendary pâtisserie, $
8. Frenchie — Innovative French cuisine, $$$""",
            hotels="""1. Hôtel Plaza Athénée — 5★ luxury on Avenue Montaigne, ~€800/night
2. Le Marais Boutique Hotel — 4★ boutique in historic Marais, ~€180/night
3. Generator Paris — Modern hostel near Canal Saint-Martin, ~€35/night
4. Hôtel des Grands Boulevards — 4★ elegant, Grands Boulevards, ~€220/night
5. Citadines Apart'hotel — Serviced apartments, central location, ~€120/night""",
            transport_tips="""• Metro: 16 lines, excellent coverage. Buy a carnet (10 tickets) for savings.
• RER: Regional trains — essential for Versailles (RER C) and CDG airport (RER B).
• Vélib' bikes: City bike share, great for short distances along the Seine.
• Walking: Central Paris is very walkable — most attractions are close together.
• Taxi/Uber: Available but expensive in traffic. Prefer metro for inner city.""",
            travel_tips="""1. Buy the Paris Museum Pass to skip queues at major attractions.
2. Book Eiffel Tower tickets online weeks in advance — they sell out fast.
3. Carry some cash — many small cafés and markets don't accept cards.
4. Learn basic French phrases — locals appreciate the effort.
5. Avoid tourist restaurants near major attractions — walk one street back for better value.
6. The Metro runs until ~1 AM on weekdays, later on weekends.
7. Versailles is best visited on Tuesday or Wednesday — closed on Mondays.
8. Paris tap water is safe to drink and free in restaurants.
9. Beware of pickpockets on the Metro and near Eiffel Tower.
10. Most museums are free on the first Sunday of the month.""",
            packing_list="""## Documents & Money
• Passport
• Travel insurance documents
• Euro cash (€200 minimum)
• Credit/debit card
• Hotel and Eurostar confirmations

## Clothing
• Comfortable walking shoes
• Smart-casual outfit for dinner
• Light jacket / trench coat
• Scarf (Parisian essential)

## Toiletries
• Travel-size toiletries
• Sunscreen

## Electronics
• Phone charger + adapter (Type E plug)
• Camera

## Miscellaneous
• Reusable water bottle
• Compact umbrella""",
            safety_info="""Emergency Numbers in France:
• Police: 17
• Ambulance (SAMU): 15
• Fire Brigade: 18
• European Emergency: 112

Safety Tips:
• Be vigilant of pickpockets on the Paris Metro, especially Line 1 and at tourist sites.
• Avoid unofficial taxi drivers at airports — use licensed G7 taxis or Uber.
• Keep copies of your passport stored separately from the original.
• The "friendship bracelet" scam near Sacré-Cœur — politely decline and walk away.
• Paris is generally very safe for tourists — basic street awareness is sufficient.""",
            weather_info=json.dumps({
                "source": "simulated",
                "destination": "Paris",
                "season": "Autumn",
                "avg_max_temp": 19,
                "avg_min_temp": 12,
                "daily": [
                    {"date": "2025-09-10", "max_temp": 20, "min_temp": 13, "description": "Partly Cloudy", "icon": "⛅", "precipitation": 2},
                    {"date": "2025-09-11", "max_temp": 22, "min_temp": 14, "description": "Mainly Clear", "icon": "🌤️", "precipitation": 0},
                    {"date": "2025-09-12", "max_temp": 18, "min_temp": 11, "description": "Light Rain", "icon": "🌧️", "precipitation": 6},
                    {"date": "2025-09-13", "max_temp": 19, "min_temp": 12, "description": "Partly Cloudy", "icon": "⛅", "precipitation": 1},
                    {"date": "2025-09-14", "max_temp": 21, "min_temp": 13, "description": "Clear Sky", "icon": "☀️", "precipitation": 0},
                ],
                "summary": "Expected 12°C – 21°C (Autumn)",
            }),
            budget_breakdown=json.dumps({
                "accommodation": 875,
                "food": 625,
                "transport": 500,
                "activities": 375,
                "miscellaneous": 125,
                "total": 2500,
            }),
        )
        db.session.add(itin1)

        # Sample trip 2 — Bali
        trip2 = Trip(
            user_id=user.id,
            trip_name="Bali Beach Holiday",
            origin="Sydney",
            destination="Bali",
            start_date="2025-12-20",
            end_date="2025-12-27",
            num_travelers=3,
            budget=3000,
            currency="USD",
            transport_type="flight",
            accommodation_type="resort",
            interests="beaches, adventure, wellness",
            status="upcoming",
        )
        db.session.add(trip2)
        db.session.flush()

        itin2 = Itinerary(
            trip_id=trip2.id,
            full_itinerary="""## Day 1 — Arrival & Seminyak
**Morning:** Arrive at Ngurah Rai Airport. Transfer to resort in Seminyak.
**Afternoon:** Relax at the resort pool and explore Seminyak beach at sunset.
**Evening:** Dinner at Ku De Ta, watching the famous Bali sunset.

## Day 2 — Ubud Cultural Day
**Morning:** Drive to Ubud — rice terraces at Tegallalang.
**Afternoon:** Visit Sacred Monkey Forest Sanctuary and Ubud Palace.
**Evening:** Dinner at Locavore — farm-to-table Balinese cuisine.

## Day 3 — Adventure Day
**Morning:** White-water rafting on Ayung River.
**Afternoon:** ATV ride through Bali jungle and rice fields.
**Evening:** Balinese spa and massage.

## Day 4 — Temple Hopping
**Morning:** Tanah Lot Temple at sunrise.
**Afternoon:** Uluwatu Temple and Kecak Fire Dance at sunset.
**Evening:** Seafood BBQ at Jimbaran Bay.

## Day 5-7 — Beach & Relax
**Day 5:** Nusa Penida island snorkelling day trip.
**Day 6:** Surfing lessons at Kuta Beach.
**Day 7:** Final morning spa, shopping in Seminyak boutiques, departure.""",
            budget_breakdown=json.dumps({
                "accommodation": 1050,
                "food": 750,
                "transport": 600,
                "activities": 450,
                "miscellaneous": 150,
                "total": 3000,
            }),
        )
        db.session.add(itin2)

        db.session.commit()
        print("Database seeded successfully!")
        print("   Demo login: username=demo, password=demo1234")


if __name__ == "__main__":
    seed()
