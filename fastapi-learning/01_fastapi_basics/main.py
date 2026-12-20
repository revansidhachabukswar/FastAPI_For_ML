"""
LESSON 1 - FASTAPI BASICS (GET requests)
========================================

WHAT YOU WILL LEARN
    1. What an API is and how to create a FastAPI app
    2. Routes (endpoints) using @app.get
    3. Path parameters   ->  /patient/P001
    4. Query parameters  ->  /sort?sort_by=bmi&order=desc
    5. Sending errors with HTTPException (400, 404)

HOW TO RUN
    cd 01_fastapi_basics
    uvicorn main:app --reload

    Then open  http://127.0.0.1:8000/docs
    FastAPI builds this page automatically. You can click "Try it out"
    on every endpoint and test it without writing any extra code.

TRY THESE URLS
    http://127.0.0.1:8000/
    http://127.0.0.1:8000/view
    http://127.0.0.1:8000/patient/P001
    http://127.0.0.1:8000/patient/P999            (gives a 404 error)
    http://127.0.0.1:8000/sort?sort_by=bmi
    http://127.0.0.1:8000/sort?sort_by=weight&order=desc


THEORY
------
API
    A way for one program (browser, mobile app) to talk to another
    program (your server). The client sends a REQUEST (URL + method),
    your server sends back a RESPONSE (usually JSON).

FastAPI
    A Python framework for building APIs. It reads your type hints
    (str, int ...) to validate input automatically, and it creates the
    /docs page for you.

uvicorn
    The program that actually runs your app and listens for requests.
    "main:app"  means  "file main.py, variable named app".
    "--reload"  restarts the server every time you save the file.

HTTP methods (what do you want to do?)
    GET     read data        <- this lesson
    POST    create data      <- lesson 3
    PUT     update data      <- lesson 3
    DELETE  delete data      <- lesson 3

Status codes (how did it go?)
    200  OK
    400  Bad Request - the client sent something wrong (e.g. bad sort field)
    404  Not Found   - the thing you asked for does not exist
"""

import json
from pathlib import Path as FilePath   # renamed so it does not clash with FastAPI's Path

from fastapi import FastAPI, HTTPException, Path, Query


# ============================================================
# 1. CREATE THE APP
# ============================================================
# Every FastAPI project starts with this one line.
# "app" is the object uvicorn runs and where we attach our routes.
app = FastAPI()


# ============================================================
# 2. LOAD DATA FROM THE JSON FILE
# ============================================================
# __file__ is the location of this Python file. Building the path from it
# means the app finds the data no matter which folder you start it from.
DATA_FILE = FilePath(__file__).resolve().parent.parent / "data" / "patients.demo.json"


def load_data():
    """Read patients.demo.json and return it as a Python dictionary."""
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================
# 3. SIMPLE ROUTES
# ============================================================
# THEORY: a "decorator" like @app.get("/") means:
#   "when someone sends a GET request to this path, run the function below".
# Whatever the function returns is converted to JSON automatically.

@app.get("/")
def hello():
    return {"message": "Patient management system API"}


@app.get("/about")
def about():
    return {"message": "A fully functional API to manage your patient records"}


@app.get("/view")
def view():
    """Return every patient."""
    return load_data()


# ============================================================
# 4. PATH PARAMETER  ->  /patient/P001
# ============================================================
# THEORY: a path parameter is a changing part of the URL, written inside
# { } in the route. It always identifies ONE specific thing and is required.
#
# Path(...)  adds extra info that appears in /docs.
#            The three dots (...) mean "this value is required".

@app.get("/patient/{patient_id}")
def view_patient(
    patient_id: str = Path(
        ...,
        description="The ID of the patient to retrieve",
        examples=["P001"],
    )
):
    data = load_data()

    if patient_id in data:
        return data[patient_id]

    # HTTPException stops the function immediately and sends an error response.
    raise HTTPException(status_code=404, detail="Patient not found")


# ============================================================
# 5. QUERY PARAMETERS  ->  /sort?sort_by=bmi&order=desc
# ============================================================
# THEORY: query parameters come after the "?" in the URL as key=value pairs.
# Use them for options: sorting, filtering, searching, paging.
#
#   Path parameter  -> identifies WHICH thing        /patient/P001
#   Query parameter -> changes HOW you see things    /sort?order=desc
#
# Query(...)     = required parameter
# Query("asc")   = optional parameter, "asc" is the default value

@app.get("/sort")
def sort_patients(
    sort_by: str = Query(..., description="Sort on the basis of height, weight or bmi"),
    order: str = Query("asc", description="Sort in asc or desc order"),
):
    # Step 1 - validate what the client sent. Wrong input = 400 error.
    valid_fields = ["height", "weight", "bmi"]

    if sort_by not in valid_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid field. Select from {valid_fields}",
        )

    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid order. Select between asc and desc",
        )

    # Step 2 - sort.
    #   data.values()          -> just the patient records (without the P001 keys)
    #   key=lambda x: ...      -> "compare patients using this field"
    #   x.get(sort_by, 0)      -> use 0 if a patient has no such field (no crash)
    #   reverse=True           -> biggest first (descending)
    data = load_data()
    reverse = (order == "desc")

    return sorted(
        data.values(),
        key=lambda patient: patient.get(sort_by, 0),
        reverse=reverse,
    )

