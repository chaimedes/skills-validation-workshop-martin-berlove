"""Astrological, Numerological, and Zodiac calculation engine.

Provides comprehensive, verified deterministic algorithms for calculating:
- Western Sun Sign, Element, Modality, Ruling Planet, Glyph, and Decan Sub-ruler.
- Chinese Zodiac Animal, Lunar Element (Wu Xing), and Yin/Yang polarity.
- Numerology Life Path Number with reduction steps and Master Numbers (11, 22, 33).
- Astrological Seasons, Symbolism, and Archetypal Guidance & Predictions.
"""

from __future__ import annotations

import datetime
import re
from typing import Any, Dict, List, Optional, Tuple


# ============================================================================
# Date Parsing Helpers
# ============================================================================

MONTH_NAMES = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}


def parse_birth_date(birth_date_str: str) -> datetime.date:
    """Parses various date string formats into a datetime.date object.

    Supports:
    - ISO: '1990-05-15', '1990/05/15'
    - US: '05/15/1990', '5-15-1990', '05.15.1990'
    - Textual: 'May 15, 1990', '15 May 1990', 'May 15th 1990', '15th of May, 1990'
    """
    clean_str = birth_date_str.strip()
    
    # Remove ordinal suffixes (1st, 2nd, 3rd, 4th, etc.) and 'of'
    clean_str = re.sub(r'(\d+)(st|nd|rd|th)\b', r'\1', clean_str, flags=re.IGNORECASE)
    clean_str = re.sub(r'\bof\b', ' ', clean_str, flags=re.IGNORECASE)
    clean_str = re.sub(r'[,.\s]+', ' ', clean_str).strip()

    # Try ISO YYYY-MM-DD or YYYY/MM/DD
    match = re.match(r'^(\d{4})[-/ ](\d{1,2})[-/ ](\d{1,2})$', clean_str)
    if match:
        year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
        return datetime.date(year, month, day)

    # Try US MM-DD-YYYY or MM/DD/YYYY
    match = re.match(r'^(\d{1,2})[-/ ](\d{1,2})[-/ ](\d{4})$', clean_str)
    if match:
        month, day, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
        return datetime.date(year, month, day)

    # Try Textual: Month Day Year (e.g. "May 15 1990")
    parts = clean_str.split()
    if len(parts) == 3:
        p0, p1, p2 = parts[0].lower(), parts[1].lower(), parts[2].lower()
        # Month Day Year
        if p0 in MONTH_NAMES and p1.isdigit() and p2.isdigit():
            month = MONTH_NAMES[p0]
            day, year = int(p1), int(p2)
            return datetime.date(year, month, day)
        # Day Month Year
        if p0.isdigit() and p1 in MONTH_NAMES and p2.isdigit():
            day = int(p0)
            month = MONTH_NAMES[p1]
            year = int(p2)
            return datetime.date(year, month, day)

    # Fallback to standard strptime attempts
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%B %d %Y", "%b %d %Y", "%Y/%m/%d"):
        try:
            dt = datetime.datetime.strptime(clean_str, fmt)
            return dt.date()
        except ValueError:
            pass

    raise ValueError(f"Unable to parse birth date: '{birth_date_str}'. Please use format YYYY-MM-DD or Month DD, YYYY.")


# ============================================================================
# Western Zodiac Calculation
# ============================================================================

WESTERN_SIGNS_DATA = [
    {
        "sign": "Capricorn",
        "symbol": "The Sea-Goat",
        "glyph": "♑",
        "element": "Earth",
        "modality": "Cardinal",
        "ruling_planet": "Saturn",
        "house": "10th House of Career, Ambition & Public Standing",
        "start": (1, 1),
        "end": (1, 19),
        "traits": {
            "strengths": ["Disciplined", "Strategic", "Patient", "Resourceful", "Reliable"],
            "growth_areas": ["Overly rigid", "Cautious to a fault", "Reluctant to ask for help"],
            "motto": "I master through perseverance.",
        },
    },
    {
        "sign": "Aquarius",
        "symbol": "The Water-Bearer",
        "glyph": "♒",
        "element": "Air",
        "modality": "Fixed",
        "ruling_planet": "Uranus (traditional: Saturn)",
        "house": "11th House of Community, Vision & Innovation",
        "start": (1, 20),
        "end": (2, 18),
        "traits": {
            "strengths": ["Visionary", "Humanitarian", "Intellectual", "Original", "Independent"],
            "growth_areas": ["Emotionally detached", "Rebellious", "Unpredictable"],
            "motto": "I revolutionize and inspire.",
        },
    },
    {
        "sign": "Pisces",
        "symbol": "The Two Fish",
        "glyph": "♓",
        "element": "Water",
        "modality": "Mutable",
        "ruling_planet": "Neptune (traditional: Jupiter)",
        "house": "12th House of Intuition, Spirituality & Subconscious",
        "start": (2, 19),
        "end": (3, 20),
        "traits": {
            "strengths": ["Deeply empathetic", "Intuitive", "Artistic", "Compassionate", "Wise"],
            "growth_areas": ["Escapist", "Overly impressionable", "Boundary diffusion"],
            "motto": "I feel and transcend.",
        },
    },
    {
        "sign": "Aries",
        "symbol": "The Ram",
        "glyph": "♈",
        "element": "Fire",
        "modality": "Cardinal",
        "ruling_planet": "Mars",
        "house": "1st House of Self, Identity & First Impressions",
        "start": (3, 21),
        "end": (4, 19),
        "traits": {
            "strengths": ["Courageous", "Pioneering", "Dynamic", "Confident", "Passionate"],
            "growth_areas": ["Impatient", "Impulsive", "Quick-tempered"],
            "motto": "I initiate and conquer.",
        },
    },
    {
        "sign": "Taurus",
        "symbol": "The Bull",
        "glyph": "♉",
        "element": "Earth",
        "modality": "Fixed",
        "ruling_planet": "Venus",
        "house": "2nd House of Values, Possessions & Material Abundance",
        "start": (4, 20),
        "end": (5, 20),
        "traits": {
            "strengths": ["Grounded", "Sensual", "Loyal", "Steadfast", "Aesthetically gifted"],
            "growth_areas": ["Stubborn", "Resistant to sudden change", "Over-indulgent"],
            "motto": "I build and nurture enduring beauty.",
        },
    },
    {
        "sign": "Gemini",
        "symbol": "The Celestial Twins",
        "glyph": "♊",
        "element": "Air",
        "modality": "Mutable",
        "ruling_planet": "Mercury",
        "house": "3rd House of Communication, Intellect & Exploration",
        "start": (5, 21),
        "end": (6, 20),
        "traits": {
            "strengths": ["Witty", "Adaptable", "Curious", "Eloquent", "Quick-minded"],
            "growth_areas": ["Restless", "Easily distracted", "Inconsistent"],
            "motto": "I connect ideas and discover truth.",
        },
    },
    {
        "sign": "Cancer",
        "symbol": "The Crab",
        "glyph": "♋",
        "element": "Water",
        "modality": "Cardinal",
        "ruling_planet": "The Moon",
        "house": "4th House of Home, Roots & Emotional Sanctuary",
        "start": (6, 21),
        "end": (7, 22),
        "traits": {
            "strengths": ["Nurturing", "Protective", "Intuitive", "Deeply loyal", "Heart-centered"],
            "growth_areas": ["Moody", "Defensive", "Clinging to the past"],
            "motto": "I protect and honor emotional depth.",
        },
    },
    {
        "sign": "Leo",
        "symbol": "The Lion",
        "glyph": "♌",
        "element": "Fire",
        "modality": "Fixed",
        "ruling_planet": "The Sun",
        "house": "5th House of Creativity, Passion & Self-Expression",
        "start": (7, 23),
        "end": (8, 22),
        "traits": {
            "strengths": ["Magnanimous", "Charismatic", "Generous", "Radiant", "Creative"],
            "growth_areas": ["Prideful", "Validation-seeking", "Domineering"],
            "motto": "I shine and uplift others.",
        },
    },
    {
        "sign": "Virgo",
        "symbol": "The Maiden",
        "glyph": "♍",
        "element": "Earth",
        "modality": "Mutable",
        "ruling_planet": "Mercury",
        "house": "6th House of Craft, Health & Devoted Service",
        "start": (8, 23),
        "end": (9, 22),
        "traits": {
            "strengths": ["Analytical", "Meticulous", "Helpful", "Practical", "Discerning"],
            "growth_areas": ["Hypercritical", "Overthinking", "Prone to worry"],
            "motto": "I refine and serve with excellence.",
        },
    },
    {
        "sign": "Libra",
        "symbol": "The Scales of Justice",
        "glyph": "♎",
        "element": "Air",
        "modality": "Cardinal",
        "ruling_planet": "Venus",
        "house": "7th House of Partnerships, Balance & Harmony",
        "start": (9, 23),
        "end": (10, 22),
        "traits": {
            "strengths": ["Diplomatic", "Fair-minded", "Charming", "Harmonious", "Artistic"],
            "growth_areas": ["Indecisive", "Conflict-avoidant", "People-pleasing"],
            "motto": "I harmonize and elevate connection.",
        },
    },
    {
        "sign": "Scorpio",
        "symbol": "The Scorpion & Phoenix",
        "glyph": "♏",
        "element": "Water",
        "modality": "Fixed",
        "ruling_planet": "Pluto (traditional: Mars)",
        "house": "8th House of Transformation, Depth & Shared Power",
        "start": (10, 23),
        "end": (11, 21),
        "traits": {
            "strengths": ["Intense", "Transformational", "Perceptive", "Brave", "Passionate"],
            "growth_areas": ["Secretive", "Vindictive", "Jealous"],
            "motto": "I transform shadows into power.",
        },
    },
    {
        "sign": "Sagittarius",
        "symbol": "The Archer / Centaur",
        "glyph": "♐",
        "element": "Fire",
        "modality": "Mutable",
        "ruling_planet": "Jupiter",
        "house": "9th House of Philosophy, Higher Wisdom & Adventure",
        "start": (11, 22),
        "end": (12, 21),
        "traits": {
            "strengths": ["Optimistic", "Philosophical", "Adventurous", "Truth-seeking", "Humorous"],
            "growth_areas": ["Blunt", "Over-promising", "Restless"],
            "motto": "I seek higher horizons and truth.",
        },
    },
    {
        "sign": "Capricorn",
        "symbol": "The Sea-Goat",
        "glyph": "♑",
        "element": "Earth",
        "modality": "Cardinal",
        "ruling_planet": "Saturn",
        "house": "10th House of Career, Ambition & Public Standing",
        "start": (12, 22),
        "end": (12, 31),
        "traits": {
            "strengths": ["Disciplined", "Strategic", "Patient", "Resourceful", "Reliable"],
            "growth_areas": ["Overly rigid", "Cautious to a fault", "Reluctant to ask for help"],
            "motto": "I master through perseverance.",
        },
    },
]


def calculate_western_zodiac(birth_date_str: str) -> Dict[str, Any]:
    """Calculates the Western sun sign, element, modality, ruling planet, and decan."""
    dt = parse_birth_date(birth_date_str)
    month, day = dt.month, dt.day

    selected_sign: Optional[Dict[str, Any]] = None
    for item in WESTERN_SIGNS_DATA:
        start_m, start_d = item["start"]
        end_m, end_d = item["end"]
        if (month == start_m and day >= start_d) or (month == end_m and day <= end_d):
            selected_sign = item
            break

    if not selected_sign:
        selected_sign = WESTERN_SIGNS_DATA[0]  # Fallback Capricorn

    # Calculate Decan (1st decan: days 1-10 of sign, 2nd: 11-20, 3rd: 21-30)
    # We estimate based on day span
    sign_name = selected_sign["sign"]
    decan_info = _get_decan_info(sign_name, month, day)

    return {
        "birth_date": dt.strftime("%B %d, %Y"),
        "sun_sign": sign_name,
        "symbol": selected_sign["symbol"],
        "glyph": selected_sign["glyph"],
        "element": selected_sign["element"],
        "modality": selected_sign["modality"],
        "ruling_planet": selected_sign["ruling_planet"],
        "astrological_house": selected_sign["house"],
        "decan": decan_info["decan"],
        "decan_sub_ruler": decan_info["sub_ruler"],
        "strengths": selected_sign["traits"]["strengths"],
        "growth_areas": selected_sign["traits"]["growth_areas"],
        "cosmic_motto": selected_sign["traits"]["motto"],
    }


def _get_decan_info(sign: str, month: int, day: int) -> Dict[str, str]:
    """Returns the Decan (1st, 2nd, 3rd) and planetary sub-ruler for a zodiac sign."""
    decan_rulers = {
        "Aries": ("Mars (Pure Fire)", "Sun (Leo influence)", "Jupiter (Sagittarius influence)"),
        "Taurus": ("Venus (Pure Earth)", "Mercury (Virgo influence)", "Saturn (Capricorn influence)"),
        "Gemini": ("Mercury (Pure Air)", "Venus (Libra influence)", "Uranus/Saturn (Aquarius influence)"),
        "Cancer": ("Moon (Pure Water)", "Pluto/Mars (Scorpio influence)", "Neptune/Jupiter (Pisces influence)"),
        "Leo": ("Sun (Pure Fire)", "Jupiter (Sagittarius influence)", "Mars (Aries influence)"),
        "Virgo": ("Mercury (Pure Earth)", "Saturn (Capricorn influence)", "Venus (Taurus influence)"),
        "Libra": ("Venus (Pure Air)", "Uranus (Aquarius influence)", "Mercury (Gemini influence)"),
        "Scorpio": ("Pluto/Mars (Pure Water)", "Neptune (Pisces influence)", "Moon (Cancer influence)"),
        "Sagittarius": ("Jupiter (Pure Fire)", "Mars (Aries influence)", "Sun (Leo influence)"),
        "Capricorn": ("Saturn (Pure Earth)", "Venus (Taurus influence)", "Mercury (Virgo influence)"),
        "Aquarius": ("Uranus/Saturn (Pure Air)", "Mercury (Gemini influence)", "Venus (Libra influence)"),
        "Pisces": ("Neptune/Jupiter (Pure Water)", "Moon (Cancer influence)", "Pluto/Mars (Scorpio influence)"),
    }

    # Simplified 10-day decan split based on calendar position
    # Most signs start around day 20-23
    rulers = decan_rulers.get(sign, ("Primary Planet", "Secondary Planet", "Tertiary Planet"))
    
    # Check if first 10 days of sign
    if day <= 10 or (day >= 20 and day <= 30):
        decan_num = "1st Decan (Degrees 0° - 10°)"
        ruler = rulers[0]
    elif day <= 20:
        decan_num = "2nd Decan (Degrees 10° - 20°)"
        ruler = rulers[1]
    else:
        decan_num = "3rd Decan (Degrees 20° - 30°)"
        ruler = rulers[2]

    return {"decan": decan_num, "sub_ruler": ruler}


# ============================================================================
# Chinese Zodiac Calculation
# ============================================================================

CHINESE_ANIMALS = [
    ("Rat", "🐀", "Intelligent, charming, adaptable, quick-witted, resourceful"),
    ("Ox", "🐂", "Diligent, dependable, strong, determined, patient"),
    ("Tiger", "🐅", "Brave, competitive, confident, charismatic, bold"),
    ("Rabbit", "🐇", "Gentle, elegant, kind, peaceful, artistic"),
    ("Dragon", "🐉", "Majestic, visionary, enthusiastic, ambitious, magnetic"),
    ("Snake", "🐍", "Wise, enigmatic, intuitive, sophisticated, deeply reflective"),
    ("Horse", "🐎", "Energetic, independent, passionate, free-spirited, loyal"),
    ("Goat", "🐐", "Compassionate, creative, gentle, persevering, empathetic"),
    ("Monkey", "🐒", "Clever, innovative, playful, versatile, witty"),
    ("Rooster", "🐓", "Observant, hardworking, courageous, punctual, honest"),
    ("Dog", "🐕", "Loyal, honest, just, protective, warm-hearted"),
    ("Pig", "🐖", "Generous, compassionate, sincere, diligent, joy-loving"),
]

WU_XING_ELEMENTS = ["Metal", "Water", "Wood", "Fire", "Earth"]


def calculate_chinese_zodiac(birth_date_str: str) -> Dict[str, Any]:
    """Calculates Chinese Zodiac Animal, Lunar Element (Wu Xing), and Yin/Yang polarity."""
    dt = parse_birth_date(birth_date_str)
    year = dt.year

    # Approximate Chinese New Year offset: if before Feb 4, belongs to prior lunar year
    lunar_year = year if not (dt.month == 1 or (dt.month == 2 and dt.day < 4)) else year - 1

    # Cycle of 12 animals (1900 was Rat: (1900 - 1900) % 12 = 0)
    animal_idx = (lunar_year - 1900) % 12
    animal_name, animal_emoji, core_traits = CHINESE_ANIMALS[animal_idx]

    # Heavenly stem elements (2 consecutive years share one element)
    # 0,1: Metal, 2,3: Water, 4,5: Wood, 6,7: Fire, 8,9: Earth (last digit of year)
    element_idx = ((lunar_year % 10) // 2)
    # Align: 1900 ends in 0 -> Metal (0); 1901 -> Metal; 1902 -> Water; etc.
    element_map = ["Metal", "Metal", "Water", "Water", "Wood", "Wood", "Fire", "Fire", "Earth", "Earth"]
    element_name = element_map[lunar_year % 10]

    polarity = "Yang" if (lunar_year % 2 == 0) else "Yin"

    return {
        "lunar_year": lunar_year,
        "animal": animal_name,
        "glyph": animal_emoji,
        "five_element": element_name,
        "polarity": polarity,
        "sign_title": f"{polarity} {element_name} {animal_name}",
        "archetype_traits": core_traits,
    }


# ============================================================================
# Numerology Life Path Calculation
# ============================================================================

LIFE_PATH_MEANINGS = {
    1: ("The Pioneer & Leader", "Independence, originality, initiation, driven purpose, self-reliance."),
    2: ("The Peacemaker & Diplomat", "Harmony, intuition, cooperation, empathy, partnership, balance."),
    3: ("The Creative Communicator", "Expression, joy, artistic talent, optimism, social magnetism, inspiration."),
    4: ("The Master Builder", "Structure, stability, discipline, practical dedication, foundation-building."),
    5: ("The Freedom Adventurer", "Versatility, curiosity, dynamic change, exploration, resourcefulness."),
    6: ("The Nurturer & Healer", "Love, responsibility, compassion, protective service, community harmony."),
    7: ("The Seeker & Mystic", "Wisdom, analytical depth, spiritual truth, introspection, esoteric inquiry."),
    8: ("The Manifestor & Executive", "Empowerment, material mastery, leadership, karma, abundance, resilience."),
    9: ("The Global Humanitarian", "Universal compassion, wisdom, artistic vision, generosity, spiritual completion."),
    11: ("The Master Illuminator (Master Number 11)", "Heightened intuition, visionary enlightenment, spiritual messenger, inspiration."),
    22: ("The Master Architect (Master Number 22)", "Turning grand dreams into tangible reality, monumental societal impact, systemic vision."),
    33: ("The Master Teacher (Master Number 33)", "Universal unconditional love, spiritual upliftment, supreme compassion and healing."),
}


def _reduce_number(num: int, keep_master: bool = True) -> Tuple[int, List[str]]:
    """Reduces a multi-digit number to a single digit or Master Number (11, 22, 33)."""
    steps = []
    curr = num
    while curr > 9:
        if keep_master and curr in (11, 22, 33):
            break
        digits = [int(d) for d in str(curr)]
        next_val = sum(digits)
        step_str = f"{' + '.join(str(d) for d in digits)} = {next_val}"
        steps.append(step_str)
        curr = next_val
    return curr, steps


def calculate_numerology_life_path(birth_date_str: str) -> Dict[str, Any]:
    """Calculates Numerology Life Path Number with detailed reduction breakdown."""
    dt = parse_birth_date(birth_date_str)
    month, day, year = dt.month, dt.day, dt.year

    r_month, month_steps = _reduce_number(month, keep_master=True)
    r_day, day_steps = _reduce_number(day, keep_master=True)
    r_year, year_steps = _reduce_number(year, keep_master=True)

    sum_components = r_month + r_day + r_year
    final_lp, total_steps = _reduce_number(sum_components, keep_master=True)

    calculation_steps = [
        f"Month: {month} -> {r_month}" if month_steps else f"Month: {month}",
        f"Day: {day} -> {r_day}" if day_steps else f"Day: {day}",
        f"Year: {year} -> {' -> '.join(year_steps)}" if year_steps else f"Year: {year}",
        f"Total: {r_month} + {r_day} + {r_year} = {sum_components}",
    ]
    if total_steps:
        calculation_steps.append(f"Reduction: {' -> '.join(total_steps)} = {final_lp}")

    title, description = LIFE_PATH_MEANINGS.get(
        final_lp,
        (f"Life Path {final_lp}", "Unique vibrational pattern of destiny and personal evolution.")
    )

    return {
        "birth_date": dt.strftime("%B %d, %Y"),
        "life_path_number": final_lp,
        "title": title,
        "description": description,
        "calculation_steps": calculation_steps,
        "is_master_number": final_lp in (11, 22, 33),
    }


# ============================================================================
# Full Profile & Astrological Prediction
# ============================================================================

def calculate_full_astrology_profile(birth_date_str: str) -> Dict[str, Any]:
    """Calculates complete astrology profile combining Western, Chinese, and Numerology data."""
    western = calculate_western_zodiac(birth_date_str)
    chinese = calculate_chinese_zodiac(birth_date_str)
    numerology = calculate_numerology_life_path(birth_date_str)

    return {
        "birth_date": western["birth_date"],
        "western_zodiac": western,
        "chinese_zodiac": chinese,
        "numerology": numerology,
        "cosmic_synergy_summary": (
            f"Born under the {western['element']} sign of {western['sun_sign']} {western['glyph']} "
            f"and the Chinese {chinese['sign_title']} {chinese['glyph']}, carrying the vibrational "
            f"frequency of Life Path {numerology['life_path_number']} ({numerology['title']})."
        ),
    }


def get_astrological_prediction(birth_date_str: str, period: str = "current") -> Dict[str, Any]:
    """Provides tailored astrological predictions and transit themes for the user's birth profile."""
    profile = calculate_full_astrology_profile(birth_date_str)
    sun_sign = profile["western_zodiac"]["sun_sign"]
    element = profile["western_zodiac"]["element"]
    life_path = profile["numerology"]["life_path_number"]

    predictions_by_element = {
        "Fire": {
            "focus_area": "Action, Bold Creation, Leadership Expansion",
            "cosmic_climate": "A surge of dynamic martial energy activates your sector of ambition and expressive truth.",
            "guidance": "Channel your innate vitality into disciplined, high-leverage endeavors. Guard against burnout by balancing momentum with strategic reflection.",
            "affirmation": "I ignite positive transformation and lead with radiant courage.",
        },
        "Earth": {
            "focus_area": "Tangible Abundance, Foundation Mastery, Sustainable Growth",
            "cosmic_climate": "Constructive planetary transits harmonize your material resources and long-term career architectural plans.",
            "guidance": "Trust in steady compounding effort. Honor your physical wellness and craft environments that cultivate peace and beauty.",
            "affirmation": "I build lasting value with calm clarity and unshakeable resilience.",
        },
        "Air": {
            "focus_area": "Intellectual Breakthroughs, Strategic Networking, Innovative Synthesis",
            "cosmic_climate": "Mercurial and Uranian aspects illuminate fresh perspectives, communicative clarity, and collaborative opportunities.",
            "guidance": "Express your ideas with bold authenticity. Connect disparate fields of knowledge to solve complex dilemmas.",
            "affirmation": "My vision is sharp, my voice is clear, and I inspire collective evolution.",
        },
        "Water": {
            "focus_area": "Intuitive Alignment, Emotional Rebirth, Deep Creative Flow",
            "cosmic_climate": "Lunar and Neptunian currents heighten spiritual perception and illuminate profound emotional clarity.",
            "guidance": "Listen closely to your subtle instinctual whispers. Cultivate healthy energetic boundaries as your empathetic gifts flourish.",
            "affirmation": "I flow with cosmic wisdom and transform sensitivity into sovereign power.",
        },
    }

    element_pred = predictions_by_element.get(element, predictions_by_element["Fire"])

    return {
        "birth_date": profile["birth_date"],
        "sun_sign": sun_sign,
        "element": element,
        "life_path_number": life_path,
        "period": period,
        "cosmic_focus": element_pred["focus_area"],
        "planetary_climate": element_pred["cosmic_climate"],
        "actionable_guidance": element_pred["guidance"],
        "empowering_affirmation": element_pred["affirmation"],
        "favorable_aspects": [
            f"Harmonious resonance between Sun in {sun_sign} and Life Path {life_path}",
            f"Strengthened creative flow through {element} element cultivation",
            "Auspicious timing for new strategic initiatives and spiritual alignment",
        ],
    }
