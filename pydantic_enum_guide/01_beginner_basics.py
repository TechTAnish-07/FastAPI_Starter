"""
01 - Beginner: Pydantic BaseModel + Python Enum Basics
======================================================
Run:
    uv run python pydantic_enum_guide/01_beginner_basics.py

Topics covered:
1. Enum, IntEnum, and StrEnum (Python 3.11+)
2. Defining a Pydantic BaseModel with Enum fields
3. Creating models from Python objects, dicts, and JSON
4. Serialization: model_dump(), model_dump(mode="json"), model_dump_json()
5. Handling ValidationError when invalid data is passed
"""

from enum import Enum, IntEnum, StrEnum
from pydantic import BaseModel, ValidationError


# ---------------------------------------------------------------------------
# 1. Defining Enums
# ---------------------------------------------------------------------------
# StrEnum (available in Python 3.11+) is usually the best choice with Pydantic
# and FastAPI because members behave like strings directly.
class Role(StrEnum):
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


# IntEnum is useful for numeric codes or ordered levels.
class Priority(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


# Classic Enum works too (values can be any type).
class AccountStatus(Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"


# ---------------------------------------------------------------------------
# 2. Basic Pydantic BaseModel using Enums
# ---------------------------------------------------------------------------
class UserProfile(BaseModel):
    id: int
    username: str
    role: Role = Role.VIEWER  # Default enum value
    priority: Priority = Priority.MEDIUM
    status: AccountStatus = AccountStatus.ACTIVE
    bio: str | None = None  # Optional field, defaults to None


def main() -> None:
    print("=== 1. Creating models with Enum members ===")
    user1 = UserProfile(id=1, username="tanish", role=Role.ADMIN, priority=Priority.HIGH)
    print("user1:", user1)
    print("role == 'admin':", user1.role == "admin")  # True because Role is a StrEnum
    print("priority > 2:", user1.priority > 2)  # True because Priority is an IntEnum

    print("\n=== 2. Coercion from raw values (dict / JSON) ===")
    # Pydantic automatically converts matching raw strings/ints into Enum members!
    raw_data = {
        "id": "42",  # Coerced from str -> int
        "username": "alex",
        "role": "editor",  # Coerced from str -> Role.EDITOR
        "priority": 1,  # Coerced from int -> Priority.LOW
        "status": "suspended",  # Coerced from str -> AccountStatus.SUSPENDED
    }
    user2 = UserProfile.model_validate(raw_data)
    print("user2:", user2)
    print("type(user2.role):", type(user2.role))

    # Parsing directly from a JSON string:
    json_str = '{"id": 99, "username": "maya", "role": "viewer"}'
    user3 = UserProfile.model_validate_json(json_str)
    print("user3 (from JSON):", user3)

    print("\n=== 3. Serialization (dumping back to dict / JSON) ===")
    # model_dump() keeps Python Enum objects in the dict
    print("model_dump():", user1.model_dump())
    # model_dump(mode="json") converts Enums to plain JSON-safe primitives
    print("model_dump(mode='json'):", user1.model_dump(mode="json"))
    # model_dump_json() produces a JSON string
    print("model_dump_json():", user1.model_dump_json())

    print("\n=== 4. ValidationError on invalid Enum or field ===")
    try:
        UserProfile(id=7, username="bad_user", role="superadmin")  # type: ignore[arg-type]
    except ValidationError as exc:
        print("Caught ValidationError:")
        for err in exc.errors():
            print(f"  field={err['loc']}, msg={err['msg']}, type={err['type']}")


if __name__ == "__main__":
    main()
