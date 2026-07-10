# Party Data Model — Auto Lending

A PostgreSQL party data model with synthetic data, for an auto-lending context.

Running `model.py` creates the schema and loads:
- **1,000** customers (natural persons, based in New York)
- **50** popular vehicles
- **5** dealers (organizations)
- **1** lender — a credit union (organization)

---

## Data model

Five tables:

| Table          | Represents                                            |
|----------------|-------------------------------------------------------|
| `party`        | The core entity (a natural person or an organization) |
| `person`       | Person-specific details, linked 1:1 to a party        |
| `organization` | Organization-specific details, linked 1:1 to a party  |
| `party_role`   | The role a party plays (customer / dealer / lender)   |
| `vehicle`      | The financed asset (not a party)                      |

A customer is stored across `party` + `person` + `party_role`, linked by `party_id`.
---

## Prerequisites

1. **Python 3** with two libraries:
   ```bash
   pip install psycopg2-binary faker
   ```

2. **PostgreSQL** installed and running.

3. **A database named `auto_finance`.** Create it once:
   ```bash
   createdb auto_finance
   ```
   (or, inside psql: `CREATE DATABASE auto_finance;`)

---

## Configure the database connection

Open `model.py` and update the connection line near the top to match your
PostgreSQL setup (username, password, host, port):

```python
conn = psycopg2.connect(
    dbname="auto_finance",
    user="postgres",      # your PostgreSQL username
    password="",          # your PostgreSQL password
    host="localhost",
    port="5432",
)
```

If your local PostgreSQL connects with your system user and no password
(common on a default Mac Homebrew install), `psycopg2.connect(dbname="auto_finance")`
alone is enough.

---

## Run

```bash
python model.py
```

The script is **re-runnable**: it drops any existing tables first, recreates them,
loads the data, then prints a verification summary.

Expected output:

```
Roles loaded:
  customer: 1000
  dealer: 5
  lender: 1
Vehicles loaded: 50
Done.
```

---

## Verify (optional)

Connect to the database and check the data directly:

```sql
-- counts per role
SELECT role_type, count(*) FROM party_role GROUP BY role_type;

-- a customer stitched together across the three tables
SELECT p.id, pe.first_name, pe.last_name, pe.city, r.role_type
FROM party p
JOIN person pe ON pe.party_id = p.id
JOIN party_role r ON r.party_id = p.id
LIMIT 5;
```

---

## Notes

- Customer names and emails are generated with **Faker** (synthetic data).
- The 50 vehicles are a curated list of real, popular US makes and models.
- `party_type` is constrained to `natural_person` or `organization`;
  `role_type` to `customer`, `dealer`, or `lender`.
