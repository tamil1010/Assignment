"""Static dataset. SAMPLE DATA: replace with your own entries, same structure."""

district_data = {
    "kovai": {
        "hospitals": [
            {"name": "PSG Hospitals", "speciality": "Multi-speciality, cardiology, neurology", "location": "Peelamedu"},
            {"name": "Ganga Hospital", "speciality": "Orthopaedics, trauma, plastic surgery", "location": "Race Course"},
        ],
        "food": [
            {"name": "Annapoorna Gowrishankar", "speciality": "South Indian vegetarian", "location": "RS Puram"},
            {"name": "Hotel Junior Kuppanna", "speciality": "Non-vegetarian, Kongu cuisine", "location": "Gandhipuram"},
        ],
        "shopping": [
            {"name": "Brookefields Mall", "speciality": "Fashion, electronics, entertainment", "location": "Krishnarayapuram"},
            {"name": "Oppanakara Street", "speciality": "Textiles, household goods", "location": "Town Hall"},
        ],
    },
    "chennai": {
        "hospitals": [
            {"name": "Apollo Hospitals", "speciality": "Multi-speciality, cardiology, oncology", "location": "Greams Road"},
            {"name": "Sankara Nethralaya", "speciality": "Eye care, ophthalmology", "location": "Nungambakkam"},
        ],
        "food": [
            {"name": "Murugan Idli Shop", "speciality": "Idli, South Indian vegetarian", "location": "T. Nagar"},
            {"name": "Buhari Hotel", "speciality": "Biryani, non-vegetarian", "location": "Anna Salai"},
        ],
        "shopping": [
            {"name": "Ranganathan Street", "speciality": "Sarees, jewellery, textiles", "location": "T. Nagar"},
            {"name": "Express Avenue", "speciality": "Malls, fashion, electronics", "location": "Royapettah"},
        ],
    },
    "erode": {
        "hospitals": [
            {"name": "Erode Government Hospital", "speciality": "General medicine, emergency", "location": "Erode town"},
        ],
        "food": [
            {"name": "Sample Erode Restaurant", "speciality": "Kongu non-vegetarian", "location": "Erode town"},
        ],
        "shopping": [
            {"name": "Erode Textile Market", "speciality": "Textiles, handloom, bedsheets", "location": "Erode town"},
        ],
    },
    "salem": {
        "hospitals": [
            {"name": "Salem Government Hospital", "speciality": "General medicine, emergency", "location": "Salem town"},
        ],
        "food": [
            {"name": "Salem RR Biriyani", "speciality": "Biryani", "location": "Salem town"},
        ],
        "shopping": [
            {"name": "Salem Main Bazaar", "speciality": "Textiles, steel utensils", "location": "Salem town"},
        ],
    },
}

# Common alternative names -> canonical key
DISTRICT_ALIASES = {
    "coimbatore": "kovai",
    "madras": "chennai",
}

SUPPORTED_DISTRICTS = list(district_data.keys())


def normalize_district(name):
    """Return the canonical district key, or None if unsupported."""
    if not name or not isinstance(name, str):
        return None
    key = name.strip().lower()
    key = DISTRICT_ALIASES.get(key, key)
    return key if key in district_data else None
