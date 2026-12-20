"""
LESSON 2 - PYDANTIC BASICS (data validation)
============================================

HOW TO RUN  (no server needed - this is a normal Python script)
    python 02_pydantic_basics/patient_models.py

WHY PYDANTIC?
    Data that comes from outside (users, forms, JSON files) can be wrong:
    age = "abc", weight = -5, email = "hello". If you do not check it,
    the bug shows up later, deep inside your code, and is hard to find.

    With Pydantic you describe the data ONCE as a class with type hints.
    Pydantic then, automatically:
        - checks every value (type, range, length, format)
        - converts when it safely can   ("24" becomes 24)
        - collects ALL errors and explains each one clearly

WHAT YOU WILL LEARN (same order as the code below)
    1. BaseModel + type hints               a model is just a class
    2. Field(...)                           rules: gt, ge, lt, le, min_length ...
    3. EmailStr, AnyUrl                     ready-made format checks
    4. Optional and default values          required vs not required
    5. Nested models                        a model inside a model (Address)
    6. @field_validator                     custom rule for ONE field
    7. @model_validator                     custom rule using SEVERAL fields
    8. @computed_field                      value calculated automatically (bmi)
    9. ConfigDict(extra="forbid")           reject unknown fields
   10. Serialization                        model -> dict / JSON
   11. Deserialization                      dict / JSON -> model
   12. Reading validation errors

QUICK REFERENCE - Field() rules
    gt  greater than      ge  greater than or equal
    lt  less than         le  less than or equal
    min_length / max_length   for text and lists
    pattern                   regular expression for text
"""

import json
from pathlib import Path
from typing import Optional

from pydantic import (
    AnyUrl,           # checks that a value is a valid URL
    BaseModel,        # parent class of every Pydantic model
    ConfigDict,       # model-level settings
    EmailStr,         # checks that a value is a valid email address
    Field,            # adds rules / defaults / descriptions to a field
    ValidationError,  # the error Pydantic raises when data is invalid
    computed_field,   # a field calculated from other fields
    field_validator,  # custom validation for one field
    model_validator,  # custom validation across fields
)


# ============================================================
# MODEL 1 - ADDRESS  (used inside Patient: a "nested model")
# ============================================================

class Address(BaseModel):

    # Plain required text fields: only the TYPE (str) is checked.
    city: str
    state: str

    # pincode is a string, not an int, because it is an identifier.
    # We never do maths with it, and a leading zero must not be lost.
    pincode: str = Field(
        min_length=6,
        max_length=6,
        description="Six-digit Indian pincode",
    )

    # THEORY - @field_validator
    #   Use it when the built-in Field() rules are not enough.
    #   It runs AFTER the normal checks of that field (type and length).
    #   Rule: either return the value (you may clean it) or raise ValueError.
    #
    # THEORY - @classmethod
    #   While validating, the object does not exist yet, so the method
    #   cannot receive "self". It receives the class ("cls") instead.
    @field_validator("pincode")
    @classmethod
    def validate_pincode(cls, value):
        if not value.isdigit():
            raise ValueError("Pincode must contain only digits")
        return value


# ============================================================
# MODEL 2 - EMERGENCY CONTACT  (also nested inside Patient)
# ============================================================

class EmergencyContact(BaseModel):

    name: str

    # pattern = regular expression. r"^\d{10}$" means "exactly 10 digits".
    # This is the same rule as validate_phone() in Patient, written the
    # short way. Two ways to do one job - use whichever is easier to read.
    phone: str = Field(pattern=r"^\d{10}$")

    relationship: str


# ============================================================
# MODEL 3 - PATIENT  (the main model)
# ============================================================

class Patient(BaseModel):

    # THEORY - ConfigDict
    #   Settings for the whole model. extra="forbid" means: if the incoming
    #   data has a field that is NOT declared below, raise an error
    #   (the default is to silently ignore it).
    model_config = ConfigDict(extra="forbid")

    # --------------------------------------------------------
    # REQUIRED FIELDS  (no default value = must be provided)
    # --------------------------------------------------------

    name: str = Field(min_length=3, max_length=50, description="Patient full name")

    # gt=0 and lt=120  ->  age must be between 1 and 119
    age: int = Field(gt=0, lt=120)

    # EmailStr checks the email format. (Needs: pip install "pydantic[email]")
    email: EmailStr

    # Weight in kg, must be above zero.
    weight: float = Field(gt=0)

    # Height in cm, must be above 30 and at most 250.
    height: float = Field(gt=30, le=250)

    # --------------------------------------------------------
    # OPTIONAL FIELD
    # --------------------------------------------------------

    # Optional[str] means "a string OR None". "= None" makes it not required.
    phone: Optional[str] = None

    # --------------------------------------------------------
    # DEFAULT VALUE
    # --------------------------------------------------------

    # If the caller does not send "married", it becomes False.
    married: bool = False

    # --------------------------------------------------------
    # LIST AND DICTIONARY
    # --------------------------------------------------------

    # list[str]       -> a list where every item must be text
    # dict[str, str]  -> a dictionary with text keys and text values
    #
    # For empty list / dict defaults use default_factory (not "= []").
    # It means "create a fresh empty list for every new patient".
    allergies: list[str] = Field(default_factory=list)
    medical_history: dict[str, str] = Field(default_factory=dict)

    # --------------------------------------------------------
    # NESTED MODELS
    # --------------------------------------------------------

    # A field can be another model. Pydantic validates the inner dictionary
    # using the Address model and gives back a real Address object.
    address: Address

    # CHANGED FROM YOUR ORIGINAL: this is now optional.
    # Before, it was required, so the "minor patient" rule below could never
    # fail (a required field is never None). Now the rule really works.
    emergency_contact: Optional[EmergencyContact] = None

    # URL check: must look like https://something
    # (Pydantic adds a "/" to a bare domain: https://example.com -> https://example.com/
    #  This is normal URL cleanup, not a bug.)
    website: AnyUrl

    # --------------------------------------------------------
    # FIELD VALIDATORS  (custom rule for ONE field)
    # --------------------------------------------------------

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()  # "  alex  " -> "alex"

        # Remove spaces, then every remaining character must be a letter.
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters")

        return value.title()  # "alex example" -> "Alex Example"

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        # phone is optional, so None is allowed - nothing to check.
        if value is None:
            return value

        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone must contain exactly 10 digits")

        return value

    # --------------------------------------------------------
    # MODEL VALIDATOR  (custom rule using SEVERAL fields)
    # --------------------------------------------------------

    # THEORY - @model_validator(mode="after")
    #   Runs after ALL fields passed their own checks, so you can safely
    #   compare fields with each other. Here we need age AND emergency_contact.
    #   It receives "self" (the finished object) and must return it.
    @model_validator(mode="after")
    def check_minor_patient(self):
        if self.age < 18 and self.emergency_contact is None:
            raise ValueError("Emergency contact is required for patients under 18")
        return self

    # --------------------------------------------------------
    # COMPUTED FIELD  (the user never sends it - we calculate it)
    # --------------------------------------------------------

    # THEORY
    #   @property       lets you write patient.bmi instead of patient.bmi()
    #   @computed_field makes Pydantic include it in model_dump() / JSON output
    #
    #   BMI = weight (kg) / height (metres) squared
    @computed_field
    @property
    def bmi(self) -> float:
        height_in_meters = self.height / 100
        return round(self.weight / (height_in_meters ** 2), 2)


# ============================================================
# SAMPLE DATA
# ============================================================
# Note the extra spaces in the name - validate_name() will clean them.

patient_data = {
    "name": "  Alex Example  ",
    "age": 24,
    "email": "alex@example.com",
    "phone": "0000000000",
    "weight": 47.5,
    "height": 165,
    "married": False,
    "allergies": ["Dust", "Pollen"],
    "medical_history": {
        "previous_condition": "None",
        "blood_group": "O+",
    },
    "address": {                      # nested data = a dict inside the dict
        "city": "Example City",
        "state": "Example State",
        "pincode": "000000",
    },
    "emergency_contact": {
        "name": "Casey Example",
        "phone": "0000000000",
        "relationship": "Father",
    },
    "website": "https://example.com",
}


# ============================================================
# DEMOS - these only run when you start this file directly
# ============================================================
# THEORY - if __name__ == "__main__"
#   Code under this line runs when you do "python patient_models.py", but NOT
#   when another file does "from patient_models import Patient".
#   That way the models can be reused without the demo printing anything.

def heading(title):
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def show_errors(title, data):
    """Try to create a Patient from `data` and print every error found."""
    print(f"\n{title}")
    try:
        Patient(**data)
        print("  No errors")
    except ValidationError as error:
        # error.errors() is a list, one entry per problem.
        for item in error.errors():
            field = " -> ".join(str(part) for part in item["loc"]) or "(whole patient)"
            print(f"  [{field}]  {item['msg']}")


def demo_valid_patient():
    heading("A. CREATE A VALID PATIENT")

    # Patient(**patient_data) unpacks the dictionary into keyword arguments.
    # All validation happens right here, in this one line.
    patient = Patient(**patient_data)

    print(patient)
    print("\nAccess fields with dot notation:")
    print("  name :", patient.name)   # 'Alex Example'  (cleaned + title case)
    print("  age  :", patient.age)
    print("  email:", patient.email)
    print("  bmi  :", patient.bmi)    # calculated automatically
    print("  city :", patient.address.city)  # nested model

    heading("B. SERIALIZATION  (model -> dict / JSON)")

    print("Python dictionary:")
    print(patient.model_dump())

    print("\nJSON string:")
    print(patient.model_dump_json(indent=4))

    print("\nHide some fields with exclude=:")
    print(patient.model_dump(exclude={"phone", "emergency_contact"}))

    heading("C. DESERIALIZATION  (dict / JSON -> model)")

    # GOTCHA: model_dump() includes the computed field "bmi". But our model
    # uses extra="forbid", so feeding "bmi" back in would be rejected.
    # Computed fields are OUTPUT only - exclude them before validating again.
    clean_dict = patient.model_dump(exclude={"bmi"})
    from_dict = Patient.model_validate(clean_dict)
    print("From dict:", from_dict.name)

    clean_json = patient.model_dump_json(exclude={"bmi"})
    from_json = Patient.model_validate_json(clean_json)
    print("From JSON:", from_json.name)


def demo_validation_errors():
    heading("D. WHAT HAPPENS WHEN DATA IS WRONG")

    # Several mistakes at once. Pydantic reports ALL of them together.
    show_errors(
        "Many mistakes at once:",
        {
            **patient_data,           # start from the good data ...
            "name": "R2D2",           # digits in name
            "age": -5,                # not greater than 0
            "email": "not-an-email",  # bad format
            "weight": 0,              # not greater than 0
            "nickname": "Al",         # not declared -> extra="forbid"
        },
    )

    # The @model_validator rule: a minor without an emergency contact.
    show_errors(
        "Minor without emergency contact:",
        {**patient_data, "age": 15, "emergency_contact": None},
    )

    # Same minor, but with a contact -> accepted.
    show_errors(
        "Minor WITH emergency contact:",
        {**patient_data, "age": 15},
    )


def demo_validate_file():
    heading("E. VALIDATE DATA READ FROM A JSON FILE")

    data_file = Path(__file__).resolve().parent.parent / "data" / "patients.example.json"

    with open(data_file, "r", encoding="utf-8") as f:
        records = json.load(f)        # {"P001": {...}, ...}

    for patient_id, record in records.items():
        patient = Patient.model_validate(record)
        print(f"{patient_id}: {patient.name}, BMI {patient.bmi}")


if __name__ == "__main__":
    demo_valid_patient()
    demo_validation_errors()
    demo_validate_file()
