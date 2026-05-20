# ============================================================
#  SwiftHaul Fleet Co. — Messy Data Generator
# ============================================================

import csv
import random
from datetime import datetime, timedelta

random.seed(42)  # Makes results reproducible — same output every run

# ── CONFIG ───────────────────────────────────────────────────
OUTPUT_FILE = "data/fleet_raw.csv"
NUM_RECORDS = 500
START_DATE  = datetime(2024, 1, 1)
END_DATE    = datetime(2024, 6, 30)

# ── DRIVERS ──────────────────────────────────────────────────
# Each driver has a "true" name but we'll introduce typos/variations
# to simulate real-world inconsistency in data entry.
DRIVERS = [
    "Sipho Dlamini",      "Thabo Mokoena",      "Lungelo Nkosi",
    "Bongani Zulu",       "Andile Khumalo",     "Siyanda Mthembu",
    "Nhlanhla Ndlovu",    "Tshepiso Molefe",    "Kagiso Sithole",
    "Lerato Mahlangu",    "Nomsa Shabalala",    "Zanele Buthelezi",
    "Phindile Nkosi",     "Mandla Cele",        "Sibusiso Hadebe",
    "Thulani Mkhize",     "Sanele Radebe",      "Mpho Motsepe",
    "Lindiwe Dube",       "Sifiso Zwane",
]

ROUTES = [
    ("Johannesburg", "Pretoria",    58,  "Urban"),
    ("Johannesburg", "Sandton",     20,  "Urban"),
    ("Pretoria",     "Midrand",     35,  "Urban"),
    ("Johannesburg", "Soweto",      25,  "Urban"),
    ("Durban",       "Pietermaritzburg", 80, "Highway"),
    ("Cape Town",    "Stellenbosch", 55, "Highway"),
    ("Cape Town",    "Paarl",       65,  "Highway"),
    ("Johannesburg", "Krugersdorp", 40,  "Urban"),
    ("Durban",       "Richards Bay",170, "Highway"),
    ("Polokwane",    "Tzaneen",     90,  "Rural"),
    ("Bloemfontein", "Kimberley",  175,  "Highway"),
    ("Port Elizabeth","East London",310, "Highway"),
    ("Johannesburg", "Soweto",      25,  "Urban"),
]

VEHICLE_TYPES = ["Truck", "Van", "Bakkie", "Minibus"]
STATUSES      = ["Completed", "Completed", "Completed", "Late", "Late", "Cancelled", "Failed"]

# ── HELPER FUNCTIONS ─────────────────────────────────────────

def random_date(start, end):
    """Pick a random datetime between start and end."""
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))

def messy_date(dt):
    """
    Return the date in one of several formats.
    WHY: Real exports come from many systems — each formats dates differently.
    """
    formats = [
        "%Y-%m-%d",        # 2024-01-15  (standard ISO format)
        "%d/%m/%Y",        # 15/01/2024  (South African / European)
        "%d-%b-%Y",        # 15-Jan-2024 (human-friendly)
        "%Y/%m/%d",        # 2024/01/15  (some database exports)
        "%d %B %Y",        # 15 January 2024 (fully written out)
    ]
    return dt.strftime(random.choice(formats))

def messy_driver_name(name):
    """
    Introduce realistic name variations.
    WHY: Drivers log their own names, or clerks type them in.
          No one checks for consistency.
    """
    r = random.random()
    if r < 0.70:
        return name                       # Correct 70% of the time
    elif r < 0.80:
        return name.lower()               # "sipho dlamini"
    elif r < 0.87:
        return name.upper()               # "SIPHO DLAMINI"
    elif r < 0.92:
        parts = name.split()
        return f"{parts[0][0]}. {parts[1]}"  # "S. Dlamini"
    else:
        # Introduce a typo in one letter
        idx = random.randint(0, len(name) - 1)
        typo = list(name)
        typo[idx] = random.choice("abcdefghijklmnopqrstuvwxyz")
        return "".join(typo)

def messy_fuel(litres):
    """
    Store fuel as text in various formats.
    WHY: No input validation on the old system — people typed whatever they wanted.
    """
    r = random.random()
    if r < 0.55:
        return str(litres)               # "45"    (plain number — ideal)
    elif r < 0.70:
        return f"{litres}L"              # "45L"
    elif r < 0.82:
        return f"{litres} litres"        # "45 litres"
    elif r < 0.90:
        return f"{litres}l"             # "45l"   (lowercase L)
    else:
        return f"{litres} ltr"          # "45 ltr"

def messy_numeric(value, null_chance=0.06):
    """
    Optionally make a number missing or a text.
    WHY: GPS trackers go offline. Drivers forget to fill in the form.
    """
    if random.random() < null_chance:
        return random.choice(["", "N/A", "n/a", "unknown", None])
    return value

# ── GENERATE RECORDS ─────────────────────────────────────────

records = []

for i in range(NUM_RECORDS):
    driver = random.choice(DRIVERS)
    origin, dest, true_km, road_type = random.choice(ROUTES)
    vehicle  = random.choice(VEHICLE_TYPES)
    date_obj = random_date(START_DATE, END_DATE)
    status   = random.choice(STATUSES)

    # ── Simulate realistic values based on route and status ──

    # Distance: mostly correct, but occasionally wildly wrong
    if random.random() < 0.04:  # 4% chance of data entry error
        km_driven = random.choice([9999, 0, -1, true_km * 10])  # Impossible values
    else:
        km_driven = round(true_km * random.uniform(0.92, 1.08), 1)  # ±8% variation

    # Fuel: ~ 10-15L per 100km for trucks, 6-10L for vans
    base_consumption = 12 if vehicle == "Truck" else 8 if vehicle == "Van" else 10
    fuel_used = round((km_driven / 100) * base_consumption * random.uniform(0.85, 1.2), 1)

    # Delivery time in minutes (expected + or - lateness)
    expected_mins = km_driven * 1.5 + random.randint(10, 30)
    if status == "Late":
        actual_mins = expected_mins * random.uniform(1.2, 1.8)
    elif status == "Completed":
        actual_mins = expected_mins * random.uniform(0.85, 1.1)
    else:
        actual_mins = None  # Cancelled / failed — no delivery time

    # Customer rating 1–5 (late deliveries rated lower)
    if status == "Completed":
        rating = random.choices([3, 4, 5], weights=[15, 40, 45])[0]
    elif status == "Late":
        rating = random.choices([1, 2, 3], weights=[20, 50, 30])[0]
    else:
        rating = None

    # Packages delivered
    packages = random.randint(1, 30) if status != "Cancelled" else 0

    # ── Introduce messiness ──
    record = {
        "record_id":        i + 1001,
        "date":             messy_date(date_obj),
        "driver_name":      messy_driver_name(driver),
        "vehicle_type":     vehicle if random.random() > 0.05 else vehicle.lower(),
        "origin":           origin,
        "destination":      dest,
        "road_type":        road_type,
        "km_driven":        messy_numeric(km_driven, null_chance=0.04),
        "fuel_used_litres": messy_fuel(fuel_used) if random.random() > 0.05 else messy_numeric(fuel_used, 0.05),
        "delivery_time_mins": messy_numeric(round(actual_mins, 0) if actual_mins else None, null_chance=0.07),
        "packages_delivered": messy_numeric(packages, null_chance=0.03),
        "customer_rating":  messy_numeric(rating, null_chance=0.10),
        "delivery_status":  status if random.random() > 0.03 else status.lower(),
        "notes":            random.choice([
                                "", "", "", "", "",
                                "Traffic delay on N1",
                                "Vehicle breakdown - tyre",
                                "Customer not available",
                                "Rerouted due to roadworks",
                                "GPS offline for part of route",
                                "late due to traffic",
                                "All good",
                            ]),
    }
    records.append(record)

# ── ADD DUPLICATES ───────────────────────────────────────────
# Pick ~3% of records and duplicate them (system double-export bug)
duplicates = random.sample(records, k=int(NUM_RECORDS * 0.03))
records.extend(duplicates)
random.shuffle(records)

# ── WRITE CSV ────────────────────────────────────────────────
fieldnames = list(records[0].keys())

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(records)

# ── SUMMARY ──────────────────────────────────────────────────
print("=" * 55)
print("  SwiftHaul Fleet Co. — Raw Data Generated")
print("=" * 55)
print(f"  File created : {OUTPUT_FILE}")
print(f"  Total rows   : {len(records)}  (including ~{len(duplicates)} duplicates)")
print(f"  Drivers      : {len(DRIVERS)}")
print(f"  Routes       : {len(ROUTES)}")
print()
print("  Problems intentionally planted in this data:")
print("  ✗  Mixed date formats (5 different styles)")
print("  ✗  Fuel stored as text ('45L', '45 litres', etc.)")
print("  ✗  Missing values (nulls, 'N/A', 'unknown', '')")
print("  ✗  Duplicate rows (~3%)")
print("  ✗  Driver name inconsistencies (typos, case, initials)")
print("  ✗  Impossible km values (0, -1, 9999, etc.)")
print("  ✗  Inconsistent casing in vehicle_type and status")
print()
print("  NEXT STEP: Open fleet_raw.csv in VS Code and look")
print("  at it. Then we will clean it with pandas.")
print("=" * 55)
