"""
IBM watsonx.ai integration — Granite model for travel AI.
Handles all LLM calls: itinerary generation, chat, recommendations.
"""
import os
import json
import logging
from typing import Optional

logger = logging.getLogger(__name__)


def _get_client():
    """Lazily build a watsonx.ai ModelInference client.

    The installed ibm_watsonx_ai package uses a plain credentials dict
    ({"url": ..., "apikey": ...}) rather than a Credentials object.
    """
    try:
        from ibm_watsonx_ai.foundation_models import ModelInference

        api_key = os.environ.get("WATSONX_API_KEY", "")
        project_id = os.environ.get("WATSONX_PROJECT_ID", "")
        url = os.environ.get("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")

        if not api_key or not project_id:
            return None

        credentials = {"url": url, "apikey": api_key}
        model = ModelInference(
            model_id=os.environ.get("WATSONX_MODEL_ID", "ibm/granite-4-h-small"),
            credentials=credentials,
            project_id=project_id,
            params={
                "max_new_tokens": 2000,
                "temperature": 0.7,
                "top_p": 0.9,
                "repetition_penalty": 1.1,
            },
        )
        return model
    except Exception as exc:
        logger.warning("watsonx client init failed: %s", exc)
        return None


def _call_watsonx(prompt: str, max_tokens: int = 2000) -> Optional[str]:
    """Send prompt to Granite model and return response text."""
    model = _get_client()
    if model is None:
        return None
    try:
        response = model.generate_text(prompt=prompt)
        return response if isinstance(response, str) else str(response)
    except Exception as exc:
        logger.error("watsonx generate error: %s", exc)
        return None


# ──────────────────────────────────────────────────────────────────────────────
# Fallback data (used when watsonx is unavailable / not configured)
# ──────────────────────────────────────────────────────────────────────────────

_FALLBACK_TIPS: dict = {
    "default": [
        "Book your accommodation well in advance for the best rates.",
        "Always carry a copy of your passport and travel documents.",
        "Learn a few basic phrases in the local language.",
        "Buy travel insurance before your trip.",
        "Keep emergency contact numbers saved offline.",
        "Use a VPN when connecting to public Wi-Fi.",
        "Pack light — you'll thank yourself later.",
        "Exchange some local currency before arrival.",
        "Respect local customs and dress codes.",
        "Stay hydrated and be mindful of food safety.",
    ]
}


def _fallback_itinerary(trip: dict) -> str:
    dest = trip.get("destination", "your destination")
    days = trip.get("duration_days", 5)
    interests = trip.get("interests", ["sightseeing"])
    if isinstance(interests, list):
        interests_str = ", ".join(interests)
    else:
        interests_str = str(interests)

    lines = [
        f"# {days}-Day Itinerary for {dest}",
        "",
        "## Overview",
        f"A wonderful {days}-day adventure in {dest} tailored for travellers interested in: {interests_str}.",
        "",
    ]
    for day in range(1, days + 1):
        lines += [
            f"## Day {day}",
            f"**Morning:** Explore the city centre and grab a local breakfast.",
            f"**Afternoon:** Visit major attractions and landmarks.",
            f"**Evening:** Enjoy local cuisine at a recommended restaurant.",
            "",
        ]
    lines += [
        "## General Tips",
        "- Carry cash for small vendors.",
        "- Wear comfortable walking shoes.",
        "- Keep a portable charger handy.",
    ]
    return "\n".join(lines)


def generate_itinerary(trip: dict) -> dict:
    """
    Generate a full travel itinerary using Granite.
    Returns a dict with keys: itinerary, attractions, restaurants, hotels,
    transport_tips, travel_tips, packing_list, safety_info, budget_breakdown.
    Falls back to structured placeholder data if watsonx is unavailable.
    """
    dest = trip.get("destination", "Unknown")
    origin = trip.get("origin", "Unknown")
    days = trip.get("duration_days", 5)
    budget = trip.get("budget", 1000)
    currency = trip.get("currency", "USD")
    travelers = trip.get("num_travelers", 1)
    transport = trip.get("transport_type", "any")
    accommodation = trip.get("accommodation_type", "hotel")
    interests = trip.get("interests", [])
    if isinstance(interests, list):
        interests_str = ", ".join(interests)
    else:
        interests_str = str(interests)

    prompt = f"""You are an expert travel planner AI assistant. Create a comprehensive travel plan.

Trip Details:
- From: {origin}
- To: {dest}
- Duration: {days} days
- Budget: {budget} {currency} (total for {travelers} traveler(s))
- Transport: {transport}
- Accommodation: {accommodation}
- Interests: {interests_str}

Please provide a detailed response in the following JSON format (return ONLY valid JSON, no extra text):
{{
  "itinerary": "Day-by-day detailed itinerary with morning/afternoon/evening activities",
  "attractions": "Top 10 must-visit attractions with brief descriptions",
  "restaurants": "Top 8 restaurant recommendations with cuisine type and price range",
  "hotels": "Top 5 hotel recommendations with amenities and approximate nightly rate",
  "transport_tips": "Local transportation guide including tips and estimated costs",
  "travel_tips": "10 essential travel tips specific to {dest}",
  "packing_list": "Comprehensive packing checklist for this trip",
  "safety_info": "Safety tips, emergency numbers, local customs, health advice",
  "budget_breakdown": {{
    "accommodation": 0,
    "food": 0,
    "transport": 0,
    "activities": 0,
    "miscellaneous": 0,
    "total": 0
  }}
}}"""

    raw = _call_watsonx(prompt, max_tokens=3000)

    if raw:
        # Try to parse JSON from response
        try:
            # Strip markdown code fences if present
            clean = raw.strip()
            if clean.startswith("```"):
                clean = clean.split("```")[1]
                if clean.startswith("json"):
                    clean = clean[4:]
            data = json.loads(clean.strip())
            return data
        except (json.JSONDecodeError, IndexError):
            # Partial or malformed — wrap raw text
            return {
                "itinerary": raw,
                "attractions": "",
                "restaurants": "",
                "hotels": "",
                "transport_tips": "",
                "travel_tips": "",
                "packing_list": "",
                "safety_info": "",
                "budget_breakdown": _estimate_budget(budget, days, travelers),
            }

    # ── Full fallback ──
    per_day = budget / max(days, 1) if budget else 150
    bd = _estimate_budget(budget, days, travelers)

    return {
        "itinerary": _fallback_itinerary(trip),
        "attractions": f"Top attractions in {dest}:\n1. City Centre & Old Town\n2. National Museum\n3. Central Park / Nature Reserve\n4. Local Market\n5. Viewpoint / Scenic Lookout\n6. Historical Monument\n7. Art Gallery\n8. Waterfront / Beach Area\n9. Botanical Garden\n10. Cultural Heritage Site",
        "restaurants": f"Recommended restaurants in {dest}:\n1. The Local Table — traditional cuisine, $$\n2. Spice Garden — Asian fusion, $\n3. Le Bistro — European, $$$\n4. Street Food Alley — local street food, $\n5. Harbour View — seafood, $$$\n6. The Rooftop — continental, $$\n7. Green Leaf — vegetarian, $\n8. Night Market — mixed cuisines, $",
        "hotels": f"Hotels in {dest}:\n1. Grand Central Hotel — 5★, luxury, ~$200/night\n2. City Comfort Inn — 3★, mid-range, ~$80/night\n3. Backpackers Hostel — budget, ~$25/night\n4. Boutique Heritage Stay — 4★, ~$120/night\n5. Resort & Spa — 5★, all-inclusive, ~$300/night",
        "transport_tips": f"Getting around {dest}:\n• Metro/Subway: Most efficient for city travel (~$1-3/trip)\n• Taxi/Rideshare: Convenient, negotiate or use meter\n• Bus: Cheapest option, extensive routes\n• Rental Car: Best for exploring outskirts\n• Walking: Old Town areas best explored on foot",
        "travel_tips": "\n".join(f"{i+1}. {tip}" for i, tip in enumerate(_FALLBACK_TIPS["default"])),
        "packing_list": _generate_packing_list(trip),
        "safety_info": f"Safety Information for {dest}:\n• Emergency: 112 (International)\n• Police: 100 / 911 (local)\n• Ambulance: 102\n• Tourist Helpline: Check local embassy\n• Keep copies of important documents\n• Avoid displaying expensive jewellery\n• Use ATMs in well-lit, busy areas\n• Register with your embassy if travelling long-term",
        "budget_breakdown": bd,
    }


def chat_with_ai(user_message: str, context: dict = None) -> str:
    """
    Respond to a travel-related chat message using Granite.
    Falls back to rule-based responses when watsonx is unavailable.
    """
    context = context or {}
    dest = context.get("destination", "your destination")

    prompt = f"""You are a friendly and knowledgeable AI travel assistant called TravelAI.
The user is planning a trip to {dest}.

User question: {user_message}

Provide a helpful, concise, and informative answer. Include specific recommendations where possible.
Keep your response friendly and under 300 words."""

    response = _call_watsonx(prompt, max_tokens=500)
    if response:
        return response.strip()

    # Fallback rule-based responses
    msg = user_message.lower()
    if any(w in msg for w in ["food", "eat", "restaurant", "cuisine", "dish"]):
        return (f"Great question! {dest} has an amazing food scene. I recommend trying local street food "
                f"markets for authentic flavours. Look for restaurants with good reviews on Google Maps. "
                f"Popular dishes usually include local specialties — ask your hotel concierge for their top picks!")
    elif any(w in msg for w in ["hotel", "stay", "accommodation", "hostel"]):
        return (f"For accommodation in {dest}, I suggest checking Booking.com or Airbnb for the best deals. "
                f"Consider staying near the city centre for easy access to attractions. "
                f"Book at least 2 weeks in advance during peak season!")
    elif any(w in msg for w in ["budget", "cost", "expensive", "cheap", "money"]):
        return (f"Budget travel in {dest} is very achievable! Use public transport instead of taxis, "
                f"eat at local markets, book accommodation in advance, and look for free attractions. "
                f"A typical mid-range budget is $80-150 USD per person per day including everything.")
    elif any(w in msg for w in ["weather", "climate", "temperature", "rain", "season"]):
        return (f"The best time to visit {dest} depends on what you enjoy. "
                f"Dry seasons typically offer the best sightseeing conditions. "
                f"Always check a local weather forecast 1 week before travel for accuracy!")
    elif any(w in msg for w in ["safe", "safety", "danger", "crime", "security"]):
        return (f"{dest} is generally safe for tourists. Keep your belongings secure, "
                f"avoid poorly lit areas at night, and stay aware of common tourist scams. "
                f"Register with your embassy for long stays and keep emergency numbers saved offline.")
    else:
        return (f"That's a great question about your trip to {dest}! "
                f"I recommend checking local tourism websites and travel blogs for the most up-to-date information. "
                f"Would you like specific recommendations for attractions, food, accommodation, or transport?")


def generate_travel_tips(destination: str) -> list:
    """Generate AI travel tips for a destination."""
    prompt = f"""List 8 essential travel tips for visiting {destination}. 
Be specific and practical. Return as a numbered list."""
    response = _call_watsonx(prompt, max_tokens=600)
    if response:
        tips = [line.strip() for line in response.split("\n") if line.strip() and line.strip()[0].isdigit()]
        if tips:
            return tips
    return _FALLBACK_TIPS["default"][:8]


def generate_packing_list_ai(trip: dict) -> list:
    """AI-powered packing list generator."""
    dest = trip.get("destination", "destination")
    days = trip.get("duration_days", 5)
    interests = trip.get("interests", [])
    if isinstance(interests, list):
        interests_str = ", ".join(interests)
    else:
        interests_str = str(interests)

    prompt = f"""Create a comprehensive packing list for a {days}-day trip to {dest}.
Traveller interests: {interests_str}.
Organise by category (Clothing, Toiletries, Documents, Electronics, Health, Miscellaneous).
Return as plain text with categories as headers."""
    response = _call_watsonx(prompt, max_tokens=800)
    if response:
        items = [line.strip("•-* ").strip() for line in response.split("\n") if line.strip()]
        return [i for i in items if i]
    return _generate_packing_list(trip).split("\n")


# ──────────────────────────────────────────────────────────────────────────────
# Helper utilities
# ──────────────────────────────────────────────────────────────────────────────

def _estimate_budget(total: float, days: int, travelers: int) -> dict:
    """Distribute a total budget across expense categories."""
    if not total:
        total = days * 150 * travelers
    return {
        "accommodation": round(total * 0.35, 2),
        "food": round(total * 0.25, 2),
        "transport": round(total * 0.20, 2),
        "activities": round(total * 0.15, 2),
        "miscellaneous": round(total * 0.05, 2),
        "total": round(total, 2),
    }


def _generate_packing_list(trip: dict) -> str:
    interests = trip.get("interests", [])
    if isinstance(interests, list):
        interests_lower = [i.lower() for i in interests]
    else:
        interests_lower = trip.get("interests", "").lower().split(",")

    items = [
        "## Documents & Money",
        "• Passport / ID",
        "• Visa (if required)",
        "• Travel insurance documents",
        "• Credit/debit cards",
        "• Emergency cash",
        "• Hotel/flight confirmations",
        "",
        "## Clothing",
        "• Comfortable walking shoes",
        "• Weather-appropriate clothing",
        "• Light jacket / raincoat",
        "• Sleepwear",
        "• Undergarments (1 per day)",
        "• Socks",
        "• Formal outfit (1)",
        "",
        "## Toiletries",
        "• Toothbrush & toothpaste",
        "• Shampoo & conditioner",
        "• Sunscreen SPF 30+",
        "• Deodorant",
        "• Moisturiser",
        "• Razor & shaving cream",
        "",
        "## Electronics",
        "• Smartphone & charger",
        "• Power bank",
        "• Universal adapter",
        "• Camera",
        "• Earphones / headphones",
        "• Laptop (if needed)",
        "",
        "## Health & Safety",
        "• Prescription medications",
        "• First aid kit",
        "• Pain relievers",
        "• Hand sanitiser",
        "• Face masks",
        "• Insect repellent",
        "",
        "## Miscellaneous",
        "• Travel pillow",
        "• Reusable water bottle",
        "• Snacks for journey",
        "• Guidebook / maps",
        "• Luggage lock",
        "• Plastic bags",
    ]

    if "beach" in interests_lower or "beaches" in interests_lower:
        items += ["", "## Beach Extras", "• Swimwear (2-3)", "• Beach towel", "• Flip flops", "• Snorkelling gear"]
    if "adventure" in interests_lower or "hiking" in interests_lower:
        items += ["", "## Adventure Extras", "• Hiking boots", "• Trekking poles", "• Waterproof bag", "• Headlamp"]
    if "wildlife" in interests_lower:
        items += ["", "## Wildlife Extras", "• Binoculars", "• Long-sleeved shirts", "• Neutral clothing", "• Safari hat"]

    return "\n".join(items)
