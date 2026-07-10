import random
import psycopg2
from faker import Faker

# Creating a Faker instance to generate synthetic data.
fake = Faker("en_US")

# Connecting to database.
conn = psycopg2.connect(dbname="auto_finance")
cur = conn.cursor()

# Creating appropriate tables.
cur.execute("""
    DROP TABLE IF EXISTS party_role, person, organization, vehicle, party CASCADE;
    
    CREATE TABLE party (
        id         bigserial PRIMARY KEY,
        party_type text NOT NULL CHECK (party_type IN ('natural_person','organization'))
    );
    CREATE TABLE person (
        party_id     bigint REFERENCES party(id),
        first_name   text NOT NULL,
        last_name    text NOT NULL,
        email        text UNIQUE,
        city         text,
        credit_score integer
    );
    CREATE TABLE organization (
        party_id   bigint REFERENCES party(id),
        legal_name text NOT NULL,
        org_type   text
    );
    CREATE TABLE party_role (
        party_id  bigint REFERENCES party(id),
        role_type text NOT NULL CHECK (role_type IN ('customer','dealer','lender'))
    );
    CREATE TABLE vehicle (
        id    bigserial PRIMARY KEY,
        make  text NOT NULL,
        model text NOT NULL
    );
""")

# Helper method to create a party.
def new_party(ptype):
    cur.execute("INSERT INTO party (party_type) VALUES (%s) RETURNING id", (ptype,))
    return cur.fetchone()[0]

# Generating 1000 customers from NYC.
for _ in range(1000):
    pid = new_party("natural_person")
    cur.execute(
        "INSERT INTO person (party_id, first_name, last_name, email, city, credit_score) "
        "VALUES (%s, %s, %s, %s, 'New York', %s)",
        (pid, fake.first_name(), fake.last_name(), fake.unique.email(),
         random.randint(500, 820)))
    cur.execute("INSERT INTO party_role (party_id, role_type) VALUES (%s, 'customer')", (pid,))

# Generating 50 vehicles.
makes_models = {
    "Toyota": ["RAV4","Camry","Corolla","Highlander","Tacoma"],
    "Honda": ["CR-V","Civic","Accord","Pilot","HR-V"],
    "Ford": ["F-150","Explorer","Escape","Bronco","Mustang"],
    "Chevrolet": ["Silverado","Equinox","Tahoe","Malibu","Traverse"],
    "Tesla": ["Model Y","Model 3","Model S","Model X","Cybertruck"],
    "Nissan": ["Rogue","Altima","Sentra","Pathfinder","Kicks"],
    "Jeep": ["Grand Cherokee","Wrangler","Compass","Cherokee","Gladiator"],
    "Hyundai": ["Tucson","Elantra","Santa Fe","Kona","Palisade"],
    "Kia": ["Sportage","Telluride","Forte","Sorento","Soul"],
    "Subaru": ["Outback","Forester","Crosstrek","Ascent","Impreza"],
}
for make, models in makes_models.items():
    for model in models:
        cur.execute("INSERT INTO vehicle (make, model) VALUES (%s, %s)", (make, model))

# Generating 5 dealers.
dealers = ["Empire State Motors","Hudson Auto Group","Manhattan Premier Cars",
           "Five Boroughs Auto","Liberty Vehicle Sales"]
for name in dealers:
    pid = new_party("organization")
    cur.execute("INSERT INTO organization (party_id, legal_name, org_type) VALUES (%s, %s, 'dealer')", (pid, name))
    cur.execute("INSERT INTO party_role (party_id, role_type) VALUES (%s, 'dealer')", (pid,))

# Generating 1 lender (credit union).
pid = new_party("organization")
cur.execute("INSERT INTO organization (party_id, legal_name, org_type) VALUES (%s, %s, 'lender')",
            (pid, "Five Boroughs Federal Credit Union"))
cur.execute("INSERT INTO party_role (party_id, role_type) VALUES (%s, 'lender')", (pid,))

# Saving changes in the database.
conn.commit()

# Verification
cur.execute("SELECT role_type, count(*) FROM party_role GROUP BY role_type ORDER BY role_type")
print("Roles loaded:")
for role, n in cur.fetchall():
    print(f"  {role}: {n}")
cur.execute("SELECT count(*) FROM vehicle")
print("Vehicles loaded:", cur.fetchone()[0])
cur.close()
conn.close()
print("Done.")