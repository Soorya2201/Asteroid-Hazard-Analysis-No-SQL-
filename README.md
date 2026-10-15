# Asteroid Hazard Analysis — a NoSQL query engine from scratch

Query NASA near-Earth-object (NEO) close-approach data with **filter, projection, sort, group-by, aggregation, distinct and join**, all implemented in plain Python with no database engine and a hand-written JSON parser.

## What's implemented

| Component | File | What it does |
|---|---|---|
| JSON parser | `custom_parser.py` | Hand-written recursive-descent parser (objects, arrays, strings, numbers, booleans, null). Doesn't use `json.loads`. |
| Query operators | `operations.py` | `NeoOperations`: filter, project, group-by, aggregate (count/sum/avg/min/max), distinct, sort, hash join |
| CLI | `app.py` | Menu-driven terminal app over the operators, with export of filtered results |
| Web UI | `main.py` | Streamlit dashboard over the same operators |
| Data | `asteroids.json`, `asteroids.pkl` | NEO close approaches (name, hazard flag, approach date, magnitude, estimated diameter); pickle is the pre-parsed cache |

Each record looks like:

```json
{
  "_id": "3427459",
  "name": "(2008 SS)",
  "is_potentially_hazardous_asteroid": false,
  "close_approach_date": "2025-10-03",
  "absolute_magnitude_h": 22.11,
  "min_estimated_diameter_km": 0.1006,
  "max_estimated_diameter_km": 0.2249,
  "orbiting_body": "Earth"
}
```

## Run it

```bash
pip install streamlit pandas
streamlit run main.py      # web dashboard
python app.py              # terminal app
```

## Why build it this way

The goal was to understand what a document database actually does underneath. Joins are hash joins (O(n + m) instead of nested loops), and group-by builds buckets in one pass with aggregation applied per bucket. Parsing the source JSON by hand made every type-handling edge case explicit.
