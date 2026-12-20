"""
LESSON 3 - PYDANTIC + FASTAPI  (POST, GET, PUT, DELETE)
=======================================================

HOW TO RUN
    cd 03_pydantic_with_fastapi
    uvicorn pydantic_fastapi:app --reload

    Then open  http://127.0.0.1:8000/docs  and test every endpoint
    with "Try it out".

WHAT YOU WILL LEARN
    1. CRUD = Create, Read, Update, Delete  ->  POST, GET, PUT, DELETE
    2. Request body: sending JSON to the server
    3. How FastAPI uses a Pydantic model to validate that JSON for you
    4. Correct error responses (404, 409, 422)


THEORY
------
CRUD and HTTP methods
    Create  -> POST     add a new patient
    Read    -> GET      get a patient
    Update  -> PUT      replace a patient's data
    Delete  -> DELETE   remove a patient

Request body
    GET requests only carry data in the URL. POST and PUT also carry a
    BODY: a JSON document, e.g.  {"name": "Rahul", "age": 25, "city": "Pune"}

How FastAPI and Pydantic work together
    Look at:   def create_patient(patient_id: int, patient: Patient)

        patient_id: int      -> appears in the URL path, so it is a path parameter
        patient: Patient     -> a Pydantic model, so FastAPI reads it from the
                                JSON body and validates it using the class

    If the JSON is wrong (age = -3, city missing ...) FastAPI automatically
    answers with  422 Unprocessable Entity  and tells the client exactly which
    field is wrong. Your function is never even called.

In-memory "database"
    We store patients in a normal Python dictionary. It is perfect for
    learning, but all data disappears when the server restarts.
    A real project would use a database (SQLite, PostgreSQL ...).

Status codes used here
    200  OK                  default success
    201  Created             a new thing was created (POST)
    404  Not Found           patient id does not exist
    409  Conflict            patient id already exists
    422  Unprocessable       body failed Pydantic validation (automatic)
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()


# ============================================================
# 1. DATA MODEL  (describes the JSON body we accept)
# ============================================================

class Patient(BaseModel):
    name: str                          # required
    age: int = Field(gt=0)             # required, must be greater than 0
    city: str                          # required
    gender: str = "Not specified"      # optional, has a default value


# ============================================================
# 2. TEMPORARY DATABASE
# ============================================================
# Key = patient id (int), value = patient data (dict).
patients: dict[int, dict] = {}


def get_patient_or_404(patient_id: int) -> dict:
    """Return the patient, or stop with a 404 error if it does not exist.

    GET, PUT and DELETE all need this same check, so it lives in one place.
    """
    if patient_id not in patients:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patients[patient_id]


# ============================================================
# 3. CREATE  ->  POST /patients/1
# ============================================================
# status_code=201 changes the success code from 200 to "201 Created".

@app.post("/patients/{patient_id}", status_code=201)
def create_patient(patient_id: int, patient: Patient):

    # Do not silently overwrite an existing patient.
    if patient_id in patients:
        raise HTTPException(status_code=409, detail="Patient ID already exists")

    # model_dump() converts the Pydantic object into a plain dictionary.
    patients[patient_id] = patient.model_dump()

    return {"message": "Patient created", "patient": patients[patient_id]}


# ============================================================
# 4. READ  ->  GET /patients/1
# ============================================================

@app.get("/patients/{patient_id}")
def get_patient(patient_id: int):
    return get_patient_or_404(patient_id)


# ============================================================
# 5. UPDATE  ->  PUT /patients/1
# ============================================================
# PUT replaces the whole record, so the body must contain all required fields.

@app.put("/patients/{patient_id}")
def update_patient(patient_id: int, patient: Patient):

    get_patient_or_404(patient_id)   # makes sure it exists first

    patients[patient_id] = patient.model_dump()

    return {"message": "Patient updated", "patient": patients[patient_id]}


# ============================================================
# 6. DELETE  ->  DELETE /patients/1
# ============================================================

@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int):

    get_patient_or_404(patient_id)   # makes sure it exists first

    del patients[patient_id]

    return {"message": "Patient deleted"}


# ============================================================
# TRY IT IN /docs  (in this order)
# ============================================================
#   1. POST   /patients/1   body: {"name": "Rahul", "age": 25, "city": "Pune"}
#   2. GET    /patients/1   -> returns Rahul
#   3. POST   /patients/1   again -> 409, the id already exists
#   4. POST   /patients/2   body: {"name": "Priya", "age": -3, "city": "Mumbai"}
#                           -> 422, Pydantic rejects the negative age
#   5. PUT    /patients/1   body: {"name": "Rahul", "age": 26, "city": "Mumbai"}
#   6. DELETE /patients/1
#   7. GET    /patients/1   -> 404, it is gone
