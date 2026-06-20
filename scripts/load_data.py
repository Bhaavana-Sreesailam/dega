"""
DEGA — Neo4j Data Loader
Reads CSVs from /data and loads them into Neo4j as nodes + relationships.
"""

import csv
import os
from neo4j import GraphDatabase

HERE = os.path.dirname(__file__)
ENV_PATH = os.path.join(HERE, "..", ".env")

config = {}
with open(ENV_PATH) as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, val = line.split("=", 1)
            config[key.strip()] = val.strip()

URI = config["NEO4J_URI"]
USER = config["NEO4J_USER"]
PASSWORD = config["NEO4J_PASSWORD"]
DATABASE = config["NEO4J_DATABASE"]

DATA_DIR = os.path.join(HERE, "..", "data")


def read_csv(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def main():
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

    with driver.session(database=DATABASE) as session:
        print("Clearing existing data...")
        session.run("MATCH (n) DETACH DELETE n")

        print("Creating constraints...")
        constraints = [
            "CREATE CONSTRAINT IF NOT EXISTS FOR (c:Case) REQUIRE c.case_id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Person) REQUIRE p.person_id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (ph:Phone) REQUIRE ph.number IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (v:Vehicle) REQUIRE v.registration_number IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (l:Location) REQUIRE l.location_id IS UNIQUE",
        ]
        for c in constraints:
            session.run(c)

        print("Loading Case nodes...")
        for row in read_csv("cases.csv"):
            session.run(
                """
                CREATE (c:Case {
                    case_id: $case_id, district: $district, crime_type: $crime_type,
                    date: $date, status: $status
                })
                """,
                **row,
            )

        print("Loading Person nodes...")
        for row in read_csv("persons.csv"):
            session.run(
                """
                CREATE (p:Person {
                    person_id: $person_id, name: $name, role: $role, address: $address
                })
                """,
                **row,
            )

        print("Loading Phone nodes...")
        for row in read_csv("phones.csv"):
            session.run(
                "CREATE (ph:Phone {number: $number, imei: $imei})",
                **row,
            )

        print("Loading Vehicle nodes...")
        for row in read_csv("vehicles.csv"):
            session.run(
                "CREATE (v:Vehicle {registration_number: $registration_number, type: $type})",
                **row,
            )

        print("Loading Location nodes...")
        for row in read_csv("locations.csv"):
            session.run(
                "CREATE (l:Location {location_id: $location_id, name: $name, district: $district})",
                **row,
            )

        print("Linking Person -> Case (INVOLVED_IN)...")
        for row in read_csv("case_persons.csv"):
            session.run(
                """
                MATCH (p:Person {person_id: $person_id}), (c:Case {case_id: $case_id})
                CREATE (p)-[:INVOLVED_IN]->(c)
                """,
                **row,
            )

        print("Linking Person -> Phone (OWNS)...")
        for row in read_csv("person_phones.csv"):
            session.run(
                """
                MATCH (p:Person {person_id: $person_id}), (ph:Phone {number: $number})
                CREATE (p)-[:OWNS]->(ph)
                """,
                **row,
            )

        print("Linking Person -> Vehicle (OWNS)...")
        for row in read_csv("person_vehicles.csv"):
            session.run(
                """
                MATCH (p:Person {person_id: $person_id}), (v:Vehicle {registration_number: $registration_number})
                CREATE (p)-[:OWNS]->(v)
                """,
                **row,
            )

        print("Linking Case -> Location (OCCURRED_AT)...")
        for row in read_csv("case_locations.csv"):
            session.run(
                """
                MATCH (c:Case {case_id: $case_id}), (l:Location {location_id: $location_id})
                CREATE (c)-[:OCCURRED_AT]->(l)
                """,
                **row,
            )

        print("Linking Phone -> Phone (CALLED, from CDR)...")
        for row in read_csv("calls.csv"):
            session.run(
                """
                MATCH (a:Phone {number: $caller}), (b:Phone {number: $receiver})
                CREATE (a)-[:CALLED {timestamp: $timestamp, duration_sec: toInteger($duration_sec), tower_id: $tower_id}]->(b)
                """,
                **row,
            )

        result = session.run(
            "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS count ORDER BY label"
        )
        print("\n--- Load complete. Node counts: ---")
        for record in result:
            print(f"  {record['label']}: {record['count']}")

        rel_result = session.run(
            "MATCH ()-[r]->() RETURN type(r) AS rel_type, count(*) AS count ORDER BY rel_type"
        )
        print("\n--- Relationship counts: ---")
        for record in rel_result:
            print(f"  {record['rel_type']}: {record['count']}")

    driver.close()


if __name__ == "__main__":
    main()
