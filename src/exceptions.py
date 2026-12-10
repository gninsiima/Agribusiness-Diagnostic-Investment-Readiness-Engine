"""
Custom exception hierarchy for the Agribusiness Diagnostic and
Investment Readiness Engine (ADIRE).
"""


class ADIREBaseError(Exception):
    """Base exception class for all ADIRE application errors."""
    pass


class DataValidationError(ADIREBaseError):
    """Raised when input CSV/Excel records contain invalid or missing fields."""

    def __init__(self, field: str, value, message: str = "Invalid agribusiness data"):
        self.field = field
        self.value = value
        super().__init__(f"{message} | Field: '{field}', Received: '{value}'")


class InvalidWeightError(ADIREBaseError):
    """Raised when pillar weights do not sum to 1.0 or contain negative values."""

    def __init__(self, weight_sum: float):
        self.weight_sum = weight_sum
        super().__init__(
            f"Pillar weights must sum to 1.0 (100%). Current sum: {weight_sum:.4f}"
        )


class UnsupportedEnterpriseError(ADIREBaseError):
    """Raised when an unrecognized agribusiness enterprise type is encountered."""

    def __init__(self, enterprise_type: str):
        self.enterprise_type = enterprise_type
        super().__init__(
            f"Unsupported enterprise type: '{enterprise_type}'. "
            "Expected 'Crop', 'Livestock', or 'Processing'."
        )