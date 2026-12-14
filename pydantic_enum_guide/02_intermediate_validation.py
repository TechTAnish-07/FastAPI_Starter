"""
02 - Intermediate: Field Constraints, ConfigDict, Nested Models & Validators
============================================================================
Run:
    uv run python pydantic_enum_guide/02_intermediate_validation.py

Topics covered:
1. Field(...) constraints (ge, le, min_length, pattern, alias, description)
2. model_config = ConfigDict(...) options (extra="forbid", str_strip_whitespace, etc.)
3. Nested models + collections of Enums (list[Tag], dict[Currency, float])
4. @field_validator(mode="before") for case-insensitive Enum parsing
5. @model_validator(mode="after") for cross-field rules driven by an Enum
6. @computed_field for derived properties
"""

from decimal import Decimal
from enum import StrEnum
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    computed_field,
    field_validator,
    model_validator,
)


class Currency(StrEnum):
    USD = "USD"
    EUR = "EUR"
    INR = "INR"


class PaymentMethod(StrEnum):
    CARD = "card"
    UPI = "upi"
    CASH = "cash"


class OrderStatus(StrEnum):
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"


class OrderItem(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,  # Automatically strip leading/trailing spaces
        extra="forbid",  # Reject unexpected keys instead of ignoring them
    )

    sku: str = Field(min_length=3, max_length=20, pattern=r"^[A-Z0-9-]+$")
    quantity: int = Field(ge=1, le=100, description="Number of units ordered")
    unit_price: Decimal = Field(gt=0, decimal_places=2)


class PaymentOrder(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,  # Allow both field name and alias when validating
        extra="forbid",
    )

    order_id: str = Field(alias="orderId", min_length=4)
    currency: Currency = Currency.INR
    payment_method: PaymentMethod
    status: OrderStatus = OrderStatus.PENDING
    items: list[OrderItem] = Field(min_length=1)

    # Conditional fields depending on payment_method:
    card_last4: str | None = Field(default=None, pattern=r"^\d{4}$")
    upi_id: str | None = Field(default=None, pattern=r"^[\w.-]+@[\w.-]+$")

    # 1) Normalize currency before Enum validation (e.g., "usd" -> "USD")
    @field_validator("currency", mode="before")
    @classmethod
    def normalize_currency(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().upper()
        return value

    # 2) Cross-field validation based on the payment_method Enum
    @model_validator(mode="after")
    def validate_payment_details(self) -> "PaymentOrder":
        if self.payment_method == PaymentMethod.CARD and not self.card_last4:
            raise ValueError("card_last4 is required when payment_method is 'card'")
        if self.payment_method == PaymentMethod.UPI and not self.upi_id:
            raise ValueError("upi_id is required when payment_method is 'upi'")
        if self.payment_method == PaymentMethod.CASH and (self.card_last4 or self.upi_id):
            raise ValueError("card_last4 and upi_id must be omitted for 'cash' payments")
        return self

    # 3) Computed property included automatically in model_dump() / JSON
    @computed_field
    @property
    def total_amount(self) -> Decimal:
        return sum(
            (item.unit_price * item.quantity for item in self.items),
            start=Decimal("0.00"),
        )


def main() -> None:
    print("=== 1. Valid order with alias + case-insensitive Enum ===")
    order = PaymentOrder.model_validate(
        {
            "orderId": "ORD-1001",
            "currency": "  usd ",  # Normalized to Currency.USD
            "payment_method": "card",
            "card_last4": "4242",
            "items": [
                {"sku": "  BOOK-01 ", "quantity": 2, "unit_price": "19.99"},
                {"sku": "PEN-09", "quantity": 3, "unit_price": "2.50"},
            ],
        }
    )
    print("order:", order)
    print("total_amount (computed):", order.total_amount)
    print("JSON:", order.model_dump_json(indent=2))

    print("\n=== 2. Cross-field validation failure (UPI without upi_id) ===")
    try:
        PaymentOrder(
            order_id="ORD-1002",
            payment_method=PaymentMethod.UPI,
            items=[OrderItem(sku="ITEM-1", quantity=1, unit_price=Decimal("10.00"))],
        )
    except ValidationError as exc:
        print("Caught expected error:", exc.errors()[0]["msg"])

    print("\n=== 3. extra='forbid' rejects unknown fields ===")
    try:
        OrderItem(sku="ITEM-1", quantity=1, unit_price=Decimal("10.00"), discount=5)  # type: ignore[call-arg]
    except ValidationError as exc:
        print("Caught extra field error:", exc.errors()[0]["type"], exc.errors()[0]["loc"])


if __name__ == "__main__":
    main()
