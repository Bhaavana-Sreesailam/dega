"""
DEGA — Dataset Generator
Generates simulated CCTNS-style CSVs for Prakasam Police Hackathon 2026.
"""

import csv
import os
import random

random.seed(42)

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT, exist_ok=True)

DISTRICTS = ["Prakasam", "Guntur", "Nellore", "Vijayawada"]
CRIME_TYPES = ["Vehicle Theft", "Robbery", "Chain Snatching", "Burglary",
               "Cybercrime", "Assault", "Narcotics Possession", "Cheating"]
STATUSES = ["Under Investigation", "Chargesheet Filed", "Closed", "Court Trial"]

FIRST_NAMES = ["Ravi", "Suresh", "Praveen", "Mahesh", "Kiran", "Naveen",
               "Srinivas", "Venkatesh", "Anil", "Sunil", "Rajesh", "Vijay",
               "Krishna", "Ramesh", "Lokesh"]
LAST_NAMES = ["Kumar", "Babu", "Reddy", "Rao", "Naidu", "Chowdary", "Prasad", "Varma"]

LOCATION_NAMES = ["Ongole Bus Stand", "Markapur Town", "Chirala Beach Road",
                   "Kandukur Market", "Guntur Railway Station", "Nellore Fort Road",
                   "Vijayawada Bus Depot", "Addanki Circle", "Darsi Junction",
                   "Kanigiri Cross Roads"]


def gen_name():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def gen_phone():
    return "9" + "".join(str(random.randint(0, 9)) for _ in range(9))


def gen_imei():
    return "".join(str(random.randint(0, 9)) for _ in range(15))


def gen_vehicle():
    state = random.choice(["AP", "TG"])
    dist_code = random.randint(10, 39)
    letters = "".join(random.choice("ABCDEFGHJKLMNPQR") for _ in range(2))
    nums = random.randint(1000, 9999)
    return f"{state}{dist_code:02d}{letters}{nums}"


def gen_date():
    month = random.randint(1, 6)
    day = random.randint(1, 28)
    return f"2026-{month:02d}-{day:02d}"


N_CASES = 18
N_PERSONS = 26
N_LOCATIONS = 10

cases = []
for i in range(1, N_CASES + 1):
    cases.append({
        "case_id": f"C{i:03d}",
        "district": random.choice(DISTRICTS),
        "crime_type": random.choice(CRIME_TYPES),
        "date": gen_date(),
        "status": random.choice(STATUSES),
    })

persons = []
used_names = set()
for i in range(1, N_PERSONS + 1):
    name = gen_name()
    while name in used_names:
        name = gen_name()
    used_names.add(name)
    persons.append({
        "person_id": f"P{i:03d}",
        "name": name,
        "role": random.choice(["Suspect", "Suspect", "Suspect", "Witness", "Victim"]),
        "address": f"{random.choice(LOCATION_NAMES)}, {random.choice(DISTRICTS)}",
    })

locations = []
for i, loc_name in enumerate(LOCATION_NAMES[:N_LOCATIONS], 1):
    dist = random.choice(DISTRICTS)
    locations.append({
        "location_id": f"L{i:03d}",
        "name": loc_name,
        "district": dist,
    })

phones = []
for i in range(1, 16):
    phones.append({
        "number": gen_phone(),
        "imei": gen_imei(),
    })

vehicles = []
for i in range(1, 12):
    vehicles.append({
        "registration_number": gen_vehicle(),
        "type": random.choice(["Motorcycle", "Car", "Auto-rickshaw", "Lorry", "Van"]),
    })

case_persons = []
person_phones = []
person_vehicles = []
case_locations = []
calls = []

phone_pool = [p["number"] for p in phones]
vehicle_pool = [v["registration_number"] for v in vehicles]

for case in cases:
    n_people = random.choice([1, 1, 2])
    chosen_people = random.sample(persons, n_people)
    for person in chosen_people:
        case_persons.append({"case_id": case["case_id"], "person_id": person["person_id"]})

    loc = random.choice(locations)
    case_locations.append({"case_id": case["case_id"], "location_id": loc["location_id"]})

person_ids = [p["person_id"] for p in persons]
random.shuffle(person_ids)

for idx, pid in enumerate(person_ids):
    phone = phone_pool[idx % len(phone_pool)]
    person_phones.append({"person_id": pid, "number": phone})

suspect_ids = [p["person_id"] for p in persons if p["role"] == "Suspect"]
random.shuffle(suspect_ids)
for idx, pid in enumerate(suspect_ids):
    if random.random() < 0.7:
        vehicle = vehicle_pool[idx % len(vehicle_pool)]
        person_vehicles.append({"person_id": pid, "registration_number": vehicle})

for _ in range(30):
    a, b = random.sample(phone_pool, 2)
    calls.append({
        "caller": a,
        "receiver": b,
        "timestamp": f"{gen_date()}T{random.randint(0,23):02d}:{random.randint(0,59):02d}:00",
        "duration_sec": random.randint(10, 600),
        "tower_id": f"TWR-{random.randint(100,199)}",
    })


def write_csv(filename, fieldnames, rows):
    path = os.path.join(OUT, filename)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows):3d} rows -> {filename}")


write_csv("cases.csv", ["case_id", "district", "crime_type", "date", "status"], cases)
write_csv("persons.csv", ["person_id", "name", "role", "address"], persons)
write_csv("phones.csv", ["number", "imei"], phones)
write_csv("vehicles.csv", ["registration_number", "type"], vehicles)
write_csv("locations.csv", ["location_id", "name", "district"], locations)
write_csv("case_persons.csv", ["case_id", "person_id"], case_persons)
write_csv("person_phones.csv", ["person_id", "number"], person_phones)
write_csv("person_vehicles.csv", ["person_id", "registration_number"], person_vehicles)
write_csv("case_locations.csv", ["case_id", "location_id"], case_locations)
write_csv("calls.csv", ["caller", "receiver", "timestamp", "duration_sec", "tower_id"], calls)

print("\nDataset generation complete.")
print(f"Output directory: {os.path.abspath(OUT)}")
