"""
Unit Test Suite for ADIRE (Agribusiness Diagnostic & Investment Readiness Engine).
Run using: pytest
"""

import pytest
from src.exceptions import (
    DataValidationError,
    InvalidWeightError,
    UnsupportedEnterpriseError,
)
from src.models import AgribusinessEntity, CropEnterprise, LivestockEnterprise, ProcessingFacility
from src.engine import AgribusinessFactory, ReadinessEngine


def test_abstract_base_class_cannot_be_instantiated():
    """Verifies Abstraction: AgribusinessEntity cannot be instantiated directly."""
    with pytest.raises(TypeError):
        AgribusinessEntity("ID-1", "Test", "Kampala", {}, {}, {}, {}, {}, {})


def test_polymorphic_operational_efficiency():
    """Verifies Polymorphism across Crop, Livestock, and Processing subclasses."""
    common_args = dict(
        region="Kampala",
        financial_data={"annual_revenue_ugx": 100000000},
        operational_data={
            "actual_output": 80.0,
            "benchmark_output": 100.0,
            "post_harvest_loss_pct": 10.0,
        },
        market_data={},
        management_data={},
        risk_data={"biosecurity_score": 80.0},
        growth_data={},
    )
    crop = CropEnterprise("C1", "Crop Farm", **common_args)
    livestock = LivestockEnterprise("L1", "Dairy Farm", **common_args)
    processing = ProcessingFacility("P1", "Mill Plant", **common_args)

    # Same method call produces distinct domain-specific calculations
    assert crop.evaluate_operational_efficiency() == 68.0
    assert livestock.evaluate_operational_efficiency() == 70.0
    assert processing.evaluate_operational_efficiency() == 80.0


def test_encapsulation_invalid_weights():
    """Verifies Encapsulation: weights not summing to 1.0 raise InvalidWeightError."""
    with pytest.raises(InvalidWeightError):
        ReadinessEngine(weights={"Financial Health": 0.50, "Operational Performance": 0.30})


def test_negative_financial_data_raises_validation_error():
    """Verifies input data validation prevents negative financial figures."""
    with pytest.raises(DataValidationError):
        CropEnterprise(
            "C2",
            "Bad Data Farm",
            "Gulu",
            financial_data={"annual_revenue_ugx": -50000},
            operational_data={},
            market_data={},
            management_data={},
            risk_data={},
            growth_data={},
        )


def test_factory_unsupported_type():
    """Verifies Factory raises UnsupportedEnterpriseError on unknown type."""
    with pytest.raises(UnsupportedEnterpriseError):
        AgribusinessFactory.create_from_record({"enterprise_type": "Mining"})


def test_end_to_end_csv_assessment():
    """Verifies full CSV ingestion and readiness index calculation."""
    engine = ReadinessEngine()
    entities = engine.load_and_assess_csv("data/sample_agribusinesses.csv")
    assert len(entities) == 6
    for ent in entities:
        assert 0.0 <= ent.readiness_index <= 100.0
        assert len(ent.pillar_scores) == 6