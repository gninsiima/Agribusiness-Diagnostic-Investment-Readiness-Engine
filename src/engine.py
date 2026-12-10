"""
Investment Readiness Engine & Agribusiness Factory for ADIRE.
Demonstrates Factory Design Pattern, Encapsulation, and Robust Exception Handling.
"""

from typing import Dict, List
import pandas as pd

from src.exceptions import (
    DataValidationError,
    InvalidWeightError,
    UnsupportedEnterpriseError,
)
from src.models import (
    AgribusinessEntity,
    CropEnterprise,
    LivestockEnterprise,
    ProcessingFacility,
)
from src.evaluators import (
    FinancialEvaluator,
    MarketEvaluator,
    ManagementEvaluator,
    RiskEvaluator,
    GrowthEvaluator,
)


class AgribusinessFactory:
    """Factory class that instantiates the appropriate AgribusinessEntity subclass."""

    _REGISTRY = {
        "Crop": CropEnterprise,
        "Livestock": LivestockEnterprise,
        "Processing": ProcessingFacility,
    }

    @classmethod
    def create_from_record(cls, row: Dict) -> AgribusinessEntity:
        ent_type = str(row.get("enterprise_type", "")).strip()
        entity_cls = cls._REGISTRY.get(ent_type)
        if entity_cls is None:
            raise UnsupportedEnterpriseError(ent_type)

        financial_data = {
            "annual_revenue_ugx": float(row["annual_revenue_ugx"]),
            "operating_expenses_ugx": float(row["operating_expenses_ugx"]),
            "current_assets_ugx": float(row["current_assets_ugx"]),
            "current_liabilities_ugx": float(row["current_liabilities_ugx"]),
            "total_debt_ugx": float(row["total_debt_ugx"]),
            "annual_debt_service_ugx": float(row["annual_debt_service_ugx"]),
        }
        operational_data = {
            "actual_output": float(row["actual_output"]),
            "benchmark_output": float(row["benchmark_output"]),
            "post_harvest_loss_pct": float(row["post_harvest_loss_pct"]),
        }
        market_data = {
            "offtake_contracts_count": int(row["offtake_contracts_count"]),
            "market_channels_count": int(row["market_channels_count"]),
        }
        management_data = {
            "has_digital_records": str(row["has_digital_records"]).lower() == "true",
            "staff_trained_pct": float(row["staff_trained_pct"]),
            "governance_score": float(row["governance_score"]),
        }
        risk_data = {
            "climate_risk_score": float(row["climate_risk_score"]),
            "price_volatility_score": float(row["price_volatility_score"]),
            "biosecurity_score": float(row["biosecurity_score"]),
        }
        growth_data = {
            "expansion_land_or_capacity_pct": float(row["expansion_land_or_capacity_pct"]),
            "audit_ready": str(row["audit_ready"]).lower() == "true",
        }

        return entity_cls(
            enterprise_id=str(row["enterprise_id"]),
            name=str(row["name"]),
            region=str(row["region"]),
            financial_data=financial_data,
            operational_data=operational_data,
            market_data=market_data,
            management_data=management_data,
            risk_data=risk_data,
            growth_data=growth_data,
        )


class ReadinessEngine:
    """
    Core diagnostic orchestrator that computes all six pillar scores
    and calculates the weighted composite Investment Readiness Index.
    """

    DEFAULT_WEIGHTS = {
        "Financial Health": 0.25,
        "Operational Performance": 0.20,
        "Market Readiness": 0.20,
        "Management Capacity": 0.15,
        "Key Risks": 0.10,
        "Growth Readiness": 0.10,
    }

    def __init__(self, weights: Dict[str, float] = None):
        self.__weights = {}
        self.weights = weights if weights is not None else self.DEFAULT_WEIGHTS.copy()

        self._financial_eval = FinancialEvaluator()
        self._market_eval = MarketEvaluator()
        self._management_eval = ManagementEvaluator()
        self._risk_eval = RiskEvaluator()
        self._growth_eval = GrowthEvaluator()

    @property
    def weights(self) -> Dict[str, float]:
        return self.__weights.copy()

    @weights.setter
    def weights(self, new_weights: Dict[str, float]) -> None:
        if any(w < 0 for w in new_weights.values()):
            raise InvalidWeightError(sum(new_weights.values()))
        total = sum(new_weights.values())
        if abs(total - 1.0) > 1e-4:
            raise InvalidWeightError(total)
        self.__weights = new_weights.copy()

    def assess_entity(self, entity: AgribusinessEntity) -> AgribusinessEntity:
        """Runs all 6 evaluators (including polymorphic operational scoring) on an entity."""
        scores = {
            "Financial Health": self._financial_eval.evaluate(entity),
            "Operational Performance": entity.evaluate_operational_efficiency(),
            "Market Readiness": self._market_eval.evaluate(entity),
            "Management Capacity": self._management_eval.evaluate(entity),
            "Key Risks": self._risk_eval.evaluate(entity),
            "Growth Readiness": self._growth_eval.evaluate(entity),
        }
        entity.pillar_scores = scores

        weighted_sum = sum(
            self.__weights.get(pillar, 0.0) * score for pillar, score in scores.items()
        )
        entity.readiness_index = weighted_sum
        return entity

    @staticmethod
    def classify_readiness(index_score: float) -> str:
        """Maps the numerical Readiness Index to an investment advisory tier."""
        if index_score >= 75.0:
            return "Investment Ready (Tier 1)"
        elif index_score >= 55.0:
            return "Growth Candidate - Targeted Advisory (Tier 2)"
        return "Early Stage - Restructuring Required (Tier 3)"

    def load_and_assess_csv(self, filepath: str) -> List[AgribusinessEntity]:
        """
        Loads agribusiness records from CSV with full try-except-else-finally
        exception handling and runs diagnostics on every valid record.
        """
        entities: List[AgribusinessEntity] = []
        try:
            df = pd.read_csv(filepath)
        except FileNotFoundError as exc:
            raise DataValidationError("filepath", filepath, f"Dataset not found: {exc}")
        except Exception as exc:
            raise DataValidationError("filepath", filepath, f"Failed to parse CSV: {exc}")
        else:
            for idx, row in df.iterrows():
                try:
                    entity = AgribusinessFactory.create_from_record(row.to_dict())
                    self.assess_entity(entity)
                    entities.append(entity)
                except KeyError as missing_col:
                    raise DataValidationError(
                        str(missing_col), f"Row {idx}", "Missing required column in CSV"
                    )
        finally:
            pass

        return entities