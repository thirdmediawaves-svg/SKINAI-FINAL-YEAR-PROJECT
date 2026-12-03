"""Starter ingredient knowledge base (KB).

Each ingredient records what it does, which concerns and skin types it suits, allergy tags,
which ingredients it should NOT be combined with in the same routine, and when to use it.
The administrator can add, edit or delete entries from the Admin panel (UC-09).

Concern keys:  acne, dryness, pigmentation, oiliness, sensitivity, general
Skin types:    oily, dry, normal, combination
Allergy tags:  fragrance, salicylates, benzoyl_peroxide, essential_oils, alcohol, sulfates, lanolin, nut_oils
"""

ALLERGY_OPTIONS = {
    "fragrance": "Fragrance / perfume",
    "salicylates": "Salicylates (aspirin allergy)",
    "benzoyl_peroxide": "Benzoyl peroxide",
    "essential_oils": "Essential oils (e.g. tea tree)",
    "alcohol": "Drying alcohol",
    "sulfates": "Sulfates (SLS)",
    "lanolin": "Lanolin (wool wax)",
    "nut_oils": "Nut-derived oils / butters",
}

ALL = ["oily", "dry", "normal", "combination"]

INGREDIENTS = [
    # ---------------- cleansers ----------------
    {"name": "Gentle hydrating cleanser (ceramides, glycerin)", "category": "cleanser",
     "function": "cleans without stripping the skin's natural oils",
     "concerns": ["dryness", "sensitivity", "general"], "skin_types": ["dry", "normal", "combination"],
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},
    {"name": "Salicylic acid cleanser (BHA 0.5-2%)", "category": "cleanser",
     "function": "cleans inside pores and reduces excess oil",
     "concerns": ["acne", "oiliness"], "skin_types": ["oily", "combination"],
     "allergy_tags": ["salicylates"], "conflicts": ["Retinol 0.25% serum"], "time_of_day": "AM/PM", "strength": "active"},
    {"name": "Foaming gel cleanser (SLS)", "category": "cleanser",
     "function": "removes oil and sweat with a rich foam",
     "concerns": ["oiliness"], "skin_types": ["oily"],
     "allergy_tags": ["sulfates"], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},

    # ---------------- treatments / serums ----------------
    {"name": "Niacinamide 5% serum", "category": "treatment",
     "function": "controls oil, calms redness and fades marks",
     "concerns": ["acne", "oiliness", "pigmentation"], "skin_types": ALL,
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},
    {"name": "Salicylic acid 2% serum (BHA)", "category": "treatment",
     "function": "exfoliates inside pores to clear blackheads and pimples",
     "concerns": ["acne", "oiliness"], "skin_types": ["oily", "combination", "normal"],
     "allergy_tags": ["salicylates"], "conflicts": ["Retinol 0.25% serum", "Glycolic acid 7% toner (AHA)"],
     "time_of_day": "PM", "strength": "active"},
    {"name": "Benzoyl peroxide 2.5% gel", "category": "treatment",
     "function": "kills acne-causing bacteria",
     "concerns": ["acne"], "skin_types": ["oily", "combination", "normal"],
     "allergy_tags": ["benzoyl_peroxide"], "conflicts": ["Retinol 0.25% serum", "Vitamin C 10% serum"],
     "time_of_day": "PM", "strength": "active"},
    {"name": "Azelaic acid 10% cream", "category": "treatment",
     "function": "reduces pimples, redness and dark marks",
     "concerns": ["acne", "pigmentation", "sensitivity"], "skin_types": ALL,
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},
    {"name": "Retinol 0.25% serum", "category": "treatment",
     "function": "speeds up skin renewal, unclogs pores and fades marks",
     "concerns": ["acne", "pigmentation", "general"], "skin_types": ["oily", "normal", "combination"],
     "allergy_tags": [], "conflicts": ["Salicylic acid 2% serum (BHA)", "Glycolic acid 7% toner (AHA)",
                                       "Benzoyl peroxide 2.5% gel", "Vitamin C 10% serum"],
     "time_of_day": "PM", "strength": "active"},
    {"name": "Vitamin C 10% serum", "category": "treatment",
     "function": "brightens skin and protects against sun damage",
     "concerns": ["pigmentation", "general"], "skin_types": ALL,
     "allergy_tags": [], "conflicts": ["Retinol 0.25% serum", "Benzoyl peroxide 2.5% gel"],
     "time_of_day": "AM", "strength": "active"},
    {"name": "Alpha arbutin 2% serum", "category": "treatment",
     "function": "gently fades dark spots",
     "concerns": ["pigmentation"], "skin_types": ALL,
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},
    {"name": "Tranexamic acid 3% serum", "category": "treatment",
     "function": "reduces stubborn dark patches",
     "concerns": ["pigmentation"], "skin_types": ALL,
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},
    {"name": "Glycolic acid 7% toner (AHA)", "category": "treatment",
     "function": "removes dead skin for a brighter, smoother surface",
     "concerns": ["pigmentation", "general"], "skin_types": ["normal", "oily", "combination"],
     "allergy_tags": [], "conflicts": ["Retinol 0.25% serum", "Salicylic acid 2% serum (BHA)"],
     "time_of_day": "PM", "strength": "active"},
    {"name": "Hyaluronic acid serum", "category": "treatment",
     "function": "pulls water into the skin for hydration",
     "concerns": ["dryness", "general"], "skin_types": ALL,
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},
    {"name": "Centella asiatica (cica) serum", "category": "treatment",
     "function": "soothes irritation and supports healing",
     "concerns": ["sensitivity", "acne"], "skin_types": ALL,
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},
    {"name": "Tea tree oil spot treatment", "category": "treatment",
     "function": "natural antibacterial spot treatment for pimples",
     "concerns": ["acne"], "skin_types": ["oily", "combination"],
     "allergy_tags": ["essential_oils", "fragrance"], "conflicts": [], "time_of_day": "PM", "strength": "gentle"},
    {"name": "Witch hazel toner with alcohol", "category": "treatment",
     "function": "tightens pores and removes oil",
     "concerns": ["oiliness"], "skin_types": ["oily"],
     "allergy_tags": ["alcohol"], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},
    {"name": "Rose water toner (fragranced)", "category": "treatment",
     "function": "refreshes and lightly hydrates",
     "concerns": ["dryness", "general"], "skin_types": ALL,
     "allergy_tags": ["fragrance"], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},

    # ---------------- moisturizers ----------------
    {"name": "Ceramide barrier moisturizer", "category": "moisturizer",
     "function": "repairs the skin barrier and locks in moisture",
     "concerns": ["dryness", "sensitivity", "general"], "skin_types": ["dry", "normal", "combination"],
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},
    {"name": "Oil-free gel moisturizer", "category": "moisturizer",
     "function": "light hydration that does not clog pores",
     "concerns": ["oiliness", "acne", "general"], "skin_types": ["oily", "combination"],
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},
    {"name": "Shea butter rich cream", "category": "moisturizer",
     "function": "deeply nourishes very dry skin",
     "concerns": ["dryness"], "skin_types": ["dry"],
     "allergy_tags": ["nut_oils"], "conflicts": [], "time_of_day": "PM", "strength": "gentle"},
    {"name": "Lanolin repair balm", "category": "moisturizer",
     "function": "seals moisture into cracked, dry patches",
     "concerns": ["dryness"], "skin_types": ["dry"],
     "allergy_tags": ["lanolin"], "conflicts": [], "time_of_day": "PM", "strength": "gentle"},
    {"name": "Panthenol (vitamin B5) soothing cream", "category": "moisturizer",
     "function": "calms and hydrates sensitive skin",
     "concerns": ["sensitivity", "dryness"], "skin_types": ALL,
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM/PM", "strength": "gentle"},

    # ---------------- sunscreens ----------------
    {"name": "Mineral sunscreen SPF 30+ (zinc oxide)", "category": "sunscreen",
     "function": "physically blocks UV rays; best for sensitive skin",
     "concerns": ["sensitivity", "pigmentation", "general"], "skin_types": ALL,
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM", "strength": "gentle"},
    {"name": "Lightweight gel sunscreen SPF 50", "category": "sunscreen",
     "function": "high UV protection with a non-greasy finish",
     "concerns": ["oiliness", "pigmentation", "general"], "skin_types": ["oily", "combination", "normal"],
     "allergy_tags": [], "conflicts": [], "time_of_day": "AM", "strength": "gentle"},
]


# Sample questionnaire profiles used by the engine self-test on the admin "Model report" page and by
# the automated tests. They cover every skin type, every concern level and every allergy tag.
def _profile(skin_feel, breakouts, dry_patches, dark_spots, allergies=(), sensitive=False, pregnant=False,
             budget="medium", climate="hot_humid"):
    return {"answers": {"skin_feel": skin_feel, "breakouts": breakouts, "dry_patches": dry_patches,
                        "dark_spots": dark_spots, "sensitive": sensitive, "allergies": list(allergies),
                        "pregnant": pregnant, "climate": climate, "sun_exposure": "medium", "budget": budget}}


SAMPLE_PROFILES = [
    _profile("oily_all_over", "often", "never", "some"),
    _profile("oily_all_over", "often", "never", "none", allergies=["salicylates", "benzoyl_peroxide"]),
    _profile("oily_tzone", "sometimes", "sometimes", "some", allergies=["fragrance"]),
    _profile("oily_tzone", "never", "never", "many", sensitive=True),
    _profile("tight_dry", "never", "often", "none"),
    _profile("tight_dry", "sometimes", "often", "some", allergies=["lanolin", "nut_oils"], sensitive=True),
    _profile("tight_dry", "never", "often", "many", pregnant=True),
    _profile("comfortable", "never", "never", "none"),
    _profile("comfortable", "sometimes", "sometimes", "some", budget="low"),
    _profile("comfortable", "often", "never", "many", allergies=["essential_oils", "alcohol", "sulfates"]),
    _profile("oily_all_over", "often", "sometimes", "many", pregnant=True, allergies=list(ALLERGY_OPTIONS)),
    _profile("oily_tzone", "often", "never", "none", budget="high", climate="cold"),
]
