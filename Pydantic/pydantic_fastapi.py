# from fastapi import FastAPI
# from pydantic import BaseModel, Field

# app = FastAPI()

# # Pydantic model
# class Patient(BaseModel):

#     # Required fields
#     name: str
#     age: int
#     city: str

#     # Optional field with default value
#     gender: str = "Not specified"

#     # Validation condition
#     weight: float = Field(gt=0)


# # POST API endpoint
# @app.post("/create_patient")
# def create_patient(patient: Patient):

#     # Access validated data
#     return {
#         "message": "Patient created successfully",
#         "patient_name": patient.name,
#         "patient_age": patient.age,
#         "patient_city": patient.city,
#         "patient_weight": patient.weight,
#         "patient_gender": patient.gender
#     }







from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

# Data model
class Patient(BaseModel):
    name: str
    age: int = Field(gt=0)
    city: str


# Temporary in-memory database
patients = {}


# POST - Create patient
@app.post("/patients/{patient_id}")
def create_patient(patient_id: int, patient: Patient):

    patients[patient_id] = patient.model_dump()

    return {
        "message": "Patient created",
        "patient": patients[patient_id]
    }


# GET - Retrieve patient
@app.get("/patients/{patient_id}")
def get_patient(patient_id: int):

    if patient_id not in patients:
        return {"error": "Patient not found"}

    return patients[patient_id]


# PUT - Update patient
@app.put("/patients/{patient_id}")
def update_patient(patient_id: int, patient: Patient):

    if patient_id not in patients:
        return {"error": "Patient not found"}

    patients[patient_id] = patient.model_dump()

    return {
        "message": "Patient updated",
        "patient": patients[patient_id]
    }


# DELETE - Delete patient
@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int):

    if patient_id not in patients:
        return {"error": "Patient not found"}

    del patients[patient_id]

    return {"message": "Patient deleted"}
