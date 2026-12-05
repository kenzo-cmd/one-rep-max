# One Rep Max Calculator

Estimates a lifter's one-rep max from a weight and a number of reps. It can also turn a one-rep max into weights at given percentages.

## Run it

```
pip install -r requirements.txt
python app.py
```

It runs on http://localhost:5007. Set the `PORT` environment variable to use a different port.

## How to request data

Send a POST request with a JSON body.

`POST /one-rep-max` needs `weight` (a number above 0) and `reps` (a whole number from 1 to 12).

`POST /training-weights` needs `one_rep_max` (a number above 0) and `percentages` (a list of numbers from 1 to 100).

```python
import requests

base = "http://localhost:5007"
r = requests.post(base + "/one-rep-max", json={"weight": 200, "reps": 5})
r2 = requests.post(base + "/training-weights", json={"one_rep_max": 200, "percentages": [70, 80, 90]})
```

## How to receive data

Responses are JSON.

- `/one-rep-max` returns status 200 and `{"one_rep_max": 233.3}`. It uses the Epley formula, weight x (1 + reps / 30), rounded to 1 decimal. One rep returns the weight itself.
- `/training-weights` returns status 200 and `{"weights": [140.0, 160.0, 180.0]}`, in the same order as the percentages.
- A bad request returns status 400 and `{"error": "..."}`. The message names the field and the allowed values.

```python
if r.status_code == 200:
    print(r.json()["one_rep_max"])   # 233.3
else:
    print(r.json()["error"])
```

## Sequence diagram

```mermaid
sequenceDiagram
    participant Caller as Calling program
    participant API as One Rep Max Calculator

    Caller->>API: POST /one-rep-max {"weight": 200, "reps": 5}
    alt valid request
        API-->>Caller: 200 {"one_rep_max": 233.3}
    else invalid request
        API-->>Caller: 400 {"error": "..."}
    end
    Caller->>API: POST /training-weights {"one_rep_max": 200, "percentages": [70, 80, 90]}
    API-->>Caller: 200 {"weights": [140.0, 160.0, 180.0]}
```

## Tests

```
python -m unittest -v
```
