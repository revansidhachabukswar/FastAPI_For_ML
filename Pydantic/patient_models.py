"""{
    "name": "Alex Example",
    "age": 24,
    "email": "alex@example.com",
    "weight": 47.5,
    "height": 165,
    "married": false,
    "allergies": ["Dust", "Pollen"],
    "address": {
        "city": "Example City",
        "state": "Example State",
        "pincode": "000000"
    },
    "emergency_contact": {
        "name": "Casey Example",
        "phone": "0000000000",
        "relationship": "Father"
    },
    "website": "https://example.com"
}
"""






# ============================================================
# PATIENT MANAGEMENT SYSTEM USING PYDANTIC V2
# ============================================================

# BaseModel: Used to create Pydantic models
# Field: Used to apply validation rules
# EmailStr: Used to validate email format
# AnyUrl: Used to validate URL format
# field_validator: Used for custom validation of one field
# model_validator: Used for validation involving multiple fields
# computed_field: Used to calculate additional fields

from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    AnyUrl,
    field_validator,
    model_validator,
    computed_field,
    ConfigDict
)

from typing import Optional


# ============================================================
# 1. NESTED MODEL - ADDRESS
# ============================================================

class Address(BaseModel):

    # Required string fields
    city: str
    state: str

    # Pincode is a string because it is an identifier,
    # not a number used for mathematical calculations.
    pincode: str = Field(
        min_length=6,
        max_length=6,
        description="Six-digit Indian pincode"
    )

    # Custom validator for pincode
    @field_validator("pincode")
    @classmethod    # decoder use for define a method 
    def validate_pincode(cls, value):

        # Check whether pincode contains only digits
        if not value.isdigit():
            raise ValueError("Pincode must contain only digits")

        return value


# ============================================================
# 2. NESTED MODEL - EMERGENCY CONTACT
# ============================================================

class EmergencyContact(BaseModel):

    name: str

    # Field validation:
    # Phone number must contain exactly 10 digits.
    phone: str = Field(min_length=10, max_length=10)

    relationship: str


# ============================================================
# 3. MAIN PATIENT MODEL
# ============================================================

class Patient(BaseModel):

    # ConfigDict allows model-level configuration.
    # extra="forbid" rejects fields not declared in this model.
    model_config = ConfigDict(extra="forbid")

    # --------------------------------------------------------
    # REQUIRED FIELDS
    # --------------------------------------------------------

    name: str = Field(
        min_length=3,
        max_length=50,
        description="Patient full name"
    )

    # Age must be between 0 and 120.
    age: int = Field(gt=0, lt=120)

    # EmailStr checks email format.
    email: EmailStr

    # Weight must be greater than zero.
    weight: float = Field(gt=0)

    # Height must be between 30 and 250 cm.
    height: float = Field(gt=30, le=250)

    # --------------------------------------------------------
    # OPTIONAL FIELD
    # --------------------------------------------------------

    # Patient may or may not have a phone number.
    # None is allowed and is also the default.
    phone: Optional[str] = None

    # --------------------------------------------------------
    # DEFAULT VALUE
    # --------------------------------------------------------

    # If married is not supplied, default is False.
    married: bool = False

    # --------------------------------------------------------
    # LIST AND DICTIONARY
    # --------------------------------------------------------

    # List of allergy names.
    allergies: list[str] = Field(default_factory=list)

    # Dictionary containing medical history.
    medical_history: dict[str, str] = Field(default_factory=dict)

    # --------------------------------------------------------
    # NESTED MODELS
    # --------------------------------------------------------

    # These fields contain other Pydantic models.
    address: Address
    emergency_contact: EmergencyContact

    # URL validation.
    website: AnyUrl

    # --------------------------------------------------------
    # FIELD VALIDATOR
    # --------------------------------------------------------

    # Validate the patient's name.
    @field_validator("name")
    @classmethod
    def validate_name(cls, value):

        # Remove unnecessary spaces.
        value = value.strip()

        # Name should contain only alphabetic characters
        # and spaces.
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters")

        return value.title()

    # Validate phone number if provided.
    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):

        # None is allowed because phone is optional.
        if value is None:
            return value

        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone must contain 10 digits")

        return value

    # --------------------------------------------------------
    # MODEL VALIDATOR
    # --------------------------------------------------------

    # This validator checks multiple fields together.
    # Example: If patient is below 18, emergency contact
    # should be provided.
    @model_validator(mode="after")
    def check_minor_patient(self):

        if self.age < 18 and self.emergency_contact is None:
            raise ValueError(
                "Emergency contact is required for minors"
            )

        return self

    # --------------------------------------------------------
    # COMPUTED FIELD - value is not provieded by user, it is calculated automatically
    
    # @property in Python is used to create a computed field (calculated attribute) inside a class.---------------------------------------------------

    # BMI = Weight in kg / (Height in metres)^2
    # This field is calculated automatically.
    @computed_field
    @property
    def bmi(self) -> float:

        height_in_meters = self.height / 100

        return round(
            self.weight / (height_in_meters ** 2),
            2
        )


# ============================================================
# 4. INPUT DATA
# ============================================================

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
        "blood_group": "O+"
    },

    # Nested address data
    "address": {
        "city": "Example City",
        "state": "Example State",
        "pincode": "000000"
    },

    # Nested emergency contact data
    "emergency_contact": {
        "name": "Casey Example",
        "phone": "0000000000",
        "relationship": "Father"
    },

    "website": "https://example.com"
}


# ============================================================
# 5. CREATE AND VALIDATE PATIENT OBJECT
# ============================================================

try:

    # Pydantic validates all incoming data here.
    # Nested dictionaries are converted into nested models.
    patient = Patient(**patient_data)

    print("\nPATIENT OBJECT")
    print(patient)

    # Access individual fields using dot notation.
    print("\nPATIENT NAME:", patient.name)
    print("PATIENT AGE:", patient.age)
    print("PATIENT EMAIL:", patient.email)
    print("PATIENT BMI:", patient.bmi)

    # --------------------------------------------------------
    # 6. SERIALIZATION
    # --------------------------------------------------------

    # Convert Pydantic model into Python dictionary.
    patient_dict = patient.model_dump()

    print("\nPYTHON DICTIONARY")
    print(patient_dict)

    # Convert Pydantic model into JSON string.
    patient_json = patient.model_dump_json(indent=4)

    print("\nJSON OUTPUT")
    print(patient_json)

    # --------------------------------------------------------
    # 7. EXCLUDING FIELDS
    # --------------------------------------------------------

    # Exclude sensitive or unnecessary fields from output.
    public_data = patient.model_dump(
        exclude={"phone", "emergency_contact"}
    )

    print("\nPUBLIC PATIENT DATA")
    print(public_data)

    # --------------------------------------------------------
    # 8. DESERIALIZATION
    # --------------------------------------------------------

    # Validate a Python dictionary and create another model.
    new_patient = Patient.model_validate(patient_dict)

    print("\nDESERIALIZED PATIENT")
    print(new_patient.name)

    # Validate JSON directly.
    patient_from_json = Patient.model_validate_json(patient_json)

    print("\nPATIENT FROM JSON")
    print(patient_from_json.name)

except Exception as error:

    # If validation fails, display the error.
    print("\nVALIDATION ERROR")
    print(error)


