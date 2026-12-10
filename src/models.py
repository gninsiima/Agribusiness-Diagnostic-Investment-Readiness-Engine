"""
Core Object-Oriented Domain Models for ADIRE.
Demonstrates Abstraction, Encapsulation, Inheritance, and Polymorphism.
"""

from abc import ABC, abstractmethod
from typing import Dict
from src.exceptions import DataValidationError


class AgribusinessEntity(ABC):
    """
    Abstract Base Class representing a client farm or agribusiness.
    Enforces a standardized diagnostic interface across all enterprise types.
    """

    def __init__(
        self,
        enterprise_id: str,
        name: str,
        region: str,
        financial_data: Dict[str, float],
        operational_data: Dict[str, float],
        market_data: Dict[str, float],
        management_data: Dict[str, float],
        risk_data: Dict[str, float],
        growth_data: Dict[str, float],
    ):
        self._enterprise_id = enterprise_id
        self._name = name
        self._region = region

        # Encapsulated diagnostic data dictionaries
        self._financial_data = self._validate_non_negative(financial_data)
        self._operational_data = self._validate_non_negative(operational_data)
        self._market_data = market_data
        self._management_data = management_data
        self._risk_data = risk_data
        self._growth_data = growth_data

        # Encapsulated diagnostic results (populated by evaluators/engine)
        self.__pillar_scores: Dict[str, float] = {}
        self.__readiness_index: float = 0.0

    @staticmethod
    def _validate_non_negative(data: Dict[str, float]) -> Dict[str, float]:
        """Validates that numeric financial and operational metrics are non-negative."""
        for key, val in data.items():
            if isinstance(val, (int, float)) and val < 0:
                raise DataValidationError(
                    field=key,
                    value=val,
                    message="Numeric metrics cannot be negative",
                )
        return data

    # --- Encapsulated Properties ---
    @property
    def enterprise_id(self) -> str:
        return self._enterprise_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def region(self) -> str:
        return self._region

    @property
    @abstractmethod
    def enterprise_type(self) -> str:
        """Subclasses must identify their enterprise category."""
        pass

    @property
    def pillar_scores(self) -> Dict[str, float]:
        return self.__pillar_scores.copy()

    @pillar_scores.setter
    def pillar_scores(self, scores: Dict[str, float]) -> None:
        for pillar, score in scores.items():
            if not (0.0 <= score <= 100.0):
                raise DataValidationError(
                    field=pillar,
                    value=score,
                    message="Pillar scores must be normalized between 0 and 100",
                )
        self.__pillar_scores = scores.copy()

    @property
    def readiness_index(self) -> float:
        return self.__readiness_index

    @readiness_index.setter
    def readiness_index(self, value: float) -> None:
        if not (0.0 <= value <= 100.0):
            raise DataValidationError(
                field="readiness_index",
                value=value,
                message="Readiness index must be between 0 and 100",
            )
        self.__readiness_index = round(value, 2)

    # --- Polymorphic Abstract Methods ---
    @abstractmethod
    def evaluate_operational_efficiency(self) -> float:
        """
        Calculates the normalized Operational Performance score (0-100).
        Must be overridden by specialized agribusiness subclasses.
        """
        pass

    def get_summary_dict(self) -> Dict:
        """Returns a structured dictionary representation of the entity."""
        return {
            "enterprise_id": self.enterprise_id,
            "name": self.name,
            "enterprise_type": self.enterprise_type,
            "region": self.region,
            "pillar_scores": self.pillar_scores,
            "readiness_index": self.readiness_index,
        }

    def __repr__(self) -> str:
        return (
            f"<{self.__class__.__name__}(id='{self.enterprise_id}', "
            f"name='{self.name}', index={self.readiness_index})>"
        )


class CropEnterprise(AgribusinessEntity):
    """Specialized model for crop production farms (e.g., coffee, horticulture, grains)."""

    @property
    def enterprise_type(self) -> str:
        return "Crop"

    def evaluate_operational_efficiency(self) -> float:
        """
        Evaluates crop yield per hectare against regional benchmark,
        penalized by post-harvest spoilage/loss percentage.
        """
        actual_yield = self._operational_data.get("actual_output", 0.0)
        benchmark_yield = self._operational_data.get("benchmark_output", 1.0)
        post_harvest_loss = self._operational_data.get("post_harvest_loss_pct", 0.0)

        if benchmark_yield <= 0:
            raise DataValidationError("benchmark_output", benchmark_yield, "Must be > 0")

        yield_ratio = min((actual_yield / benchmark_yield) * 100.0, 100.0)
        loss_penalty = post_harvest_loss * 1.2  # High spoilage heavily impacts crop margins
        score = max(0.0, min(100.0, yield_ratio - loss_penalty))
        return round(score, 2)


class LivestockEnterprise(AgribusinessEntity):
    """Specialized model for dairy, poultry, and livestock operations."""

    @property
    def enterprise_type(self) -> str:
        return "Livestock"

    def evaluate_operational_efficiency(self) -> float:
        """
        Evaluates herd/flock productivity & survival rate against benchmark,
        combined with cold-chain / handling loss control and biosecurity synergy.
        """
        actual_prod = self._operational_data.get("actual_output", 0.0)
        benchmark_prod = self._operational_data.get("benchmark_output", 1.0)
        handling_loss = self._operational_data.get("post_harvest_loss_pct", 0.0)
        biosecurity = self._risk_data.get("biosecurity_score", 50.0)

        if benchmark_prod <= 0:
            raise DataValidationError("benchmark_output", benchmark_prod, "Must be > 0")

        prod_score = min((actual_prod / benchmark_prod) * 100.0, 100.0)
        # Livestock operations depend heavily on biosecurity & low mortality/spoilage
        composite = (0.70 * prod_score) + (0.30 * biosecurity) - handling_loss
        return round(max(0.0, min(100.0, composite)), 2)


class ProcessingFacility(AgribusinessEntity):
    """Specialized model for agro-processing, milling, and value-addition plants."""

    @property
    def enterprise_type(self) -> str:
        return "Processing"

    def evaluate_operational_efficiency(self) -> float:
        """
        Evaluates plant capacity utilization against target capacity
        and raw-material-to-finished-goods conversion efficiency.
        """
        actual_util = self._operational_data.get("actual_output", 0.0)
        target_util = self._operational_data.get("benchmark_output", 1.0)
        processing_waste = self._operational_data.get("post_harvest_loss_pct", 0.0)

        if target_util <= 0:
            raise DataValidationError("benchmark_output", target_util, "Must be > 0")

        utilization_score = min((actual_util / target_util) * 100.0, 100.0)
        waste_efficiency = max(0.0, 100.0 - (processing_waste * 2.0))
        composite = (0.75 * utilization_score) + (0.25 * waste_efficiency)
        return round(max(0.0, min(100.0, composite)), 2)