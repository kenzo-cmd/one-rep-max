# One Rep Max Calculator microservice

A small REST API that estimates a lifter's one-rep max and turns a one-rep max into training weights. Any program that can send HTTP and JSON can call it.

## Run it

```
pip install -r requirements.txt
python app.py
```
It listens on http://localhost:5007 (set the `PORT` environment variable to change this).

## How to REQUEST data

**Estimate a one-rep max:** `POST /one-rep-max` with a JSON body (Content-Type: application/json).

| Field | Type | Meaning |
|---|---|---|
| weight | number | the weight lifted, greater than 0 |
| reps | whole number | reps completed, 1 to 12 |

**Get training weights:** `POST /training-weights`

| Field | Type | Meaning |
|---|---|---|
| one_rep_max | number | the lifter's one-rep max, greater than 0 |
| percentages | list of numbers | each from 1 to 100 |

Example call (Python):
```python
import requests

base = "http://localhost:5007"
r1 = requests.post(base + "/one-rep-max", json={"weight": 200, "reps": 5})
r2 = requests.post(base + "/training-weights", json={"one_rep_max": 200, "percentages": [70, 80, 90]})
```

## How to RECEIVE data

Every response is JSON.

- `/one-rep-max`, status 200: `{"one_rep_max": 233.3}`. The estimate uses the Epley formula, weight x (1 + reps / 30), rounded to 1 decimal. With 1 rep it returns the weight unchanged (225 gives 225.0).
- `/training-weights`, status 200: `{"weights": [140.0, 160.0, 180.0]}`, in the same order as the percentages.
- Failure, status 400: `{"error": "..."}`. The message names the field that caused the problem and its allowed values, for example `Field "reps" must be a whole number from 1 to 12.`
- `GET /health` returns `{"status": "ok", "service": "one-rep-max"}`.

Example call (Python):
```python
if r1.status_code == 200:
    print(r1.json()["one_rep_max"])      # 233.3
else:
    print("One Rep Max failure:", r1.json()["error"])
```

## UML sequence diagram

```mermaid
sequenceDiagram
    participant Caller as Calling program
    participant API as One Rep Max Calculator (localhost:5007)

    Caller->>API: POST /one-rep-max {"weight": 200, "reps": 5}
    API->>API: check weight and reps
    alt request is valid
        API->>API: weight x (1 + reps / 30), round to 1 decimal
        API-->>Caller: 200 {"one_rep_max": 233.3}
    else request is invalid
        API-->>Caller: 400 {"error": "message naming the field and allowed values"}
    end
    Caller->>Caller: read response.json()

    Caller->>API: POST /training-weights {"one_rep_max": 200, "percentages": [70, 80, 90]}
    API-->>Caller: 200 {"weights": [140.0, 160.0, 180.0]}
```

## Test it

`python -m unittest -v` runs the unit tests (10 hand-calculated estimates, the 1-rep case, every invalid-reps case, and the error messages).
