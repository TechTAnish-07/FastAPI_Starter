"""
03 - Advanced: Discriminated Unions, Generics, Rich Enums & TypeAdapter
=======================================================================
Run:
    uv run python pydantic_enum_guide/03_advanced_patterns.py

Topics covered:
1. Discriminated Unions (tagged unions) using Literal + StrEnum
2. Generic Pydantic models (BaseModel + Generic[T]) with Enum status codes
3. Rich Enums with custom attributes and helper methods
4. TypeAdapter for validating standalone Enum collections without a BaseModel
5. Reusable Annotated types (BeforeValidator / AfterValidator)
6. Immutable (frozen=True) models + model_copy(update=...) & @field_serializer
"""

from datetime import UTC, datetime
from enum import Enum, StrEnum
from typing import Annotated, Generic, Literal, TypeVar
from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    TypeAdapter,
    ValidationError,
    field_serializer,
)


# ---------------------------------------------------------------------------
# 1. Discriminated Unions (fast, unambiguous polymorphic parsing)
# ---------------------------------------------------------------------------
class NotificationChannel(StrEnum):
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"


class EmailNotification(BaseModel):
    channel: Literal[NotificationChannel.EMAIL] = NotificationChannel.EMAIL
    to_email: str
    subject: str


class SmsNotification(BaseModel):
    channel: Literal[NotificationChannel.SMS] = NotificationChannel.SMS
    phone_number: str = Field(pattern=r"^\+\d{10,15}$")
    message: str = Field(max_length=160)


class WebhookNotification(BaseModel):
    channel: Literal[NotificationChannel.WEBHOOK] = NotificationChannel.WEBHOOK
    url: str = Field(pattern=r"^https?://")
    retry_count: int = Field(default=3, ge=0, le=10)


NotificationPayload = Annotated[
    EmailNotification | SmsNotification | WebhookNotification,
    Field(discriminator="channel"),
]


class NotificationEnvelope(BaseModel):
    model_config = ConfigDict(frozen=True)  # Immutable model

    id: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    payload: NotificationPayload

    @field_serializer("created_at")
    def serialize_dt(self, dt: datetime) -> str:
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# 2. Rich Enum with metadata (value + label + HTTP status)
# ---------------------------------------------------------------------------
class ApiStatus(str, Enum):
    """Custom Enum carrying both a string code and an HTTP status."""

    OK = ("ok", 200)
    CREATED = ("created", 201)
    BAD_REQUEST = ("bad_request", 400)
    NOT_FOUND = ("not_found", 404)

    def __new__(cls, code: str, http_status: int) -> "ApiStatus":
        obj = str.__new__(cls, code)
        obj._value_ = code
        obj.http_status = http_status  # type: ignore[attr-defined]
        return obj


# ---------------------------------------------------------------------------
# 3. Generic Response Wrapper with Enum status
# ---------------------------------------------------------------------------
T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    status: ApiStatus
    data: T | None = None
    error: str | None = None


# ---------------------------------------------------------------------------
# 4. Reusable Annotated Validator
# ---------------------------------------------------------------------------
def ensure_non_empty_slug(value: str) -> str:
    cleaned = value.strip().lower().replace(" ", "-")
    if not cleaned:
        raise ValueError("Slug cannot be empty")
    return cleaned


Slug = Annotated[str, AfterValidator(ensure_non_empty_slug)]


class Topic(BaseModel):
    slug: Slug
    channel: NotificationChannel


def main() -> None:
    print("=== 1. Discriminated Union ===")
    raw_events = [
        {"id": "n1", "payload": {"channel": "email", "to_email": "a@b.com", "subject": "Hi"}},
        {"id": "n2", "payload": {"channel": "sms", "phone_number": "+919876543210", "message": "OTP: 1234"}},
        {"id": "n3", "payload": {"channel": "webhook", "url": "https://example.com/hook"}},
    ]
    for raw in raw_events:
        env = NotificationEnvelope.model_validate(raw)
        print(f"Parsed {type(env.payload).__name__}: {env.model_dump_json()}")

    print("\n=== 2. Immutable model + model_copy(update=...) ===")
    first = NotificationEnvelope.model_validate(raw_events[0])
    cloned = first.model_copy(update={"id": "n1-copy"})
    print("Original id:", first.id, "| Cloned id:", cloned.id)

    print("\n=== 3. Generic ApiResponse[T] + Rich Enum ===")
    topic = Topic(slug="  Pydantic Enum Guide ", channel=NotificationChannel.WEBHOOK)
    resp = ApiResponse[Topic](status=ApiStatus.CREATED, data=topic)
    print("HTTP status from Enum:", resp.status.http_status)  # type: ignore[attr-defined]
    print("Serialized generic response:", resp.model_dump_json())

    print("\n=== 4. TypeAdapter for standalone Enum collections ===")
    channel_counts_adapter = TypeAdapter(dict[NotificationChannel, int])
    counts = channel_counts_adapter.validate_python({"email": 10, "sms": "5"})
    print("Validated dict[NotificationChannel, int]:", counts)

    try:
        channel_counts_adapter.validate_python({"pigeon": 1})
    except ValidationError as exc:
        print("TypeAdapter caught invalid Enum key:", exc.errors()[0]["msg"])


if __name__ == "__main__":
    main()
