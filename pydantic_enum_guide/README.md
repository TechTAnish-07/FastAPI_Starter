# Pydantic & Enum Learning Guide (Beginner → Advanced)

A hands-on, runnable progression for mastering **Python `Enum`** + **Pydantic v2** + **FastAPI**.

## Lessons

| File | Level | Topics |
| :--- | :--- | :--- |
| `01_beginner_basics.py` | Beginner | `Enum`, `IntEnum`, `StrEnum`, `BaseModel`, defaults, JSON parsing, `model_dump`, `ValidationError` |
| `02_intermediate_validation.py` | Intermediate | `Field(...)` constraints, `ConfigDict`, nested models, `@field_validator`, `@model_validator`, `@computed_field` |
| `03_advanced_patterns.py` | Advanced | Discriminated unions, `Generic[T]` models, rich Enums with metadata, `TypeAdapter`, `Annotated` validators, `frozen=True` |
| `04_fastapi_pydantic_enum.py` | FastAPI | `StrEnum` path/query params, discriminated union request bodies, `TestClient` |

## Run Any Lesson

```bash
uv run python pydantic_enum_guide/01_beginner_basics.py
uv run python pydantic_enum_guide/02_intermediate_validation.py
uv run python pydantic_enum_guide/03_advanced_patterns.py
uv run python pydantic_enum_guide/04_fastapi_pydantic_enum.py
```

Or launch the FastAPI interactive docs for lesson 4:

```bash
uv run fastapi dev pydantic_enum_guide/04_fastapi_pydantic_enum.py
```
