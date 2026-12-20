# FastAPI + Pydantic Learning Project

A small **Patient Management** project used to learn FastAPI and Pydantic step by step.
Every code file starts with a theory section, so read the top of each file first.

## Study order

| # | Folder | File | You learn | How to run |
|---|--------|------|-----------|------------|
| 1 | `01_fastapi_basics` | `main.py` | routes, path params, query params, errors | `uvicorn main:app --reload` |
| 2 | `02_pydantic_basics` | `patient_models.py` | validation, nested models, validators, computed fields | `python patient_models.py` |
| 3 | `03_pydantic_with_fastapi` | `pydantic_fastapi.py` | POST / PUT / DELETE using Pydantic models | `uvicorn pydantic_fastapi:app --reload` |

For the two `uvicorn` lessons, first `cd` into the lesson folder, then open
<http://127.0.0.1:8000/docs> to test the API in your browser.

## One-time setup (Windows PowerShell)

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Next time, you only need `venv\Scripts\activate`.

## Folder layout

```
fastapi-learning/
â”œâ”€â”€ README.md
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ .gitignore
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ patients.demo.json       fictional sample data used by lesson 1
â”‚   â””â”€â”€ patients.example.json    sample input for the Pydantic model (lesson 2)
â”œâ”€â”€ 01_fastapi_basics/
â”‚   â””â”€â”€ main.py
â”œâ”€â”€ 02_pydantic_basics/
â”‚   â””â”€â”€ patient_models.py
â””â”€â”€ 03_pydantic_with_fastapi/
    â””â”€â”€ pydantic_fastapi.py
```

## Cheat sheet

**HTTP methods**

| Method | Meaning | Example |
|--------|---------|---------|
| GET | read | `GET /patients/1` |
| POST | create | `POST /patients/1` + JSON body |
| PUT | update | `PUT /patients/1` + JSON body |
| DELETE | delete | `DELETE /patients/1` |

**Path parameter vs query parameter**

| | Path parameter | Query parameter |
|---|---|---|
| Looks like | `/patient/P001` | `/sort?sort_by=bmi&order=desc` |
| Purpose | picks ONE item | changes how results look |
| Required? | always | can be optional |

**Pydantic tools**

| Tool | Use it when |
|------|-------------|
| `Field(gt=0, max_length=50)` | simple rules on one field |
| `EmailStr`, `AnyUrl` | email / URL format |
| `Optional[...] = None` | field may be missing |
| `Field(default_factory=list)` | empty list / dict as default |
| nested model | a field that holds another model |
| `@field_validator` | custom rule for one field |
| `@model_validator` | rule that compares several fields |
| `@computed_field` | value calculated from other fields |
| `model_dump()` / `model_dump_json()` | model to dict / JSON |
| `model_validate()` / `model_validate_json()` | dict / JSON to model |

**Status codes you will see**

`200` OK, `201` Created, `400` bad request, `404` not found, `409` conflict, `422` validation failed.

