"""
Modular Diagnostic Pillar Evaluators for ADIRE.
Computes normalized scores (0-100) for Financial Health, Market Readiness,
Management Capacity, Key Risks, and Growth/Investment Readiness.
"""

from abc import ABC, abstractmethod
from src.models import AgribusinessEntity


class BaseEvaluator(ABC):
    """Abstract base class for all pillar evaluators."""

    @abstractmethod
    def evaluate(self, entity: AgribusinessEntity) -> float:
        """Evaluates a specific diagnostic dimension and returns a score in [0, 100]."""
        pass

    @staticmethod
    def _clamp(value: float) -> float:
        return round(max(0.0, min(100.0, value)), 2)


class FinancialEvaluator(BaseEvaluator):
    """
    Evaluates Financial Health using Net Profit Margin, Current Ratio (liquidity),
    and Debt Service Coverage Ratio (DSCR).
    """

    def evaluate(self, entity: AgribusinessEntity) -> float:
        fin = entity._financial_data
        revenue = fin.get("annual_revenue_ugx", 0.0)
        expenses = fin.get("operating_expenses_ugx", 0.0)
        curr_assets = fin.get("current_assets_ugx", 0.0)
        curr_liab = fin.get("current_liabilities_ugx", 1.0)
        debt_service = fin.get("annual_debt_service_ugx", 1.0)

        if revenue <= 0:
            return 0.0

        ebitda = max(0.0, revenue - expenses)
        profit_margin = ebitda / revenue
        current_ratio = curr_assets / max(curr_liab, 1.0)
        dscr = ebitda / max(debt_service, 1.0)

        # Normalize against agribusiness benchmarks:
        # Target margin >= 30%, Current Ratio >= 2.0, DSCR >= 2.5
        margin_score = min((profit_margin / 0.30) * 100.0, 100.0)
        liquidity_score = min((current_ratio / 2.0) * 100.0, 100.0)
        dscr_score = min((dscr / 2.5) * 100.0, 100.0)

        composite = (0.35 * margin_score) + (0.30 * liquidity_score) + (0.35 * dscr_score)
        return self._clamp(composite)


class MarketEvaluator(BaseEvaluator):
    """Evaluates Market Readiness via off-take contract security and channel diversity."""

    def evaluate(self, entity: AgribusinessEntity) -> float:
        mkt = entity._market_data
        contracts = mkt.get("offtake_contracts_count", 0)
        channels = mkt.get("market_channels_count", 0)

        # Benchmark: >= 3 formal off-take contracts and >= 4 active market channels
        contract_score = min((contracts / 3.0) * 100.0, 100.0)
        channel_score = min((channels / 4.0) * 100.0, 100.0)

        composite = (0.60 * contract_score) + (0.40 * channel_score)
        return self._clamp(composite)


class ManagementEvaluator(BaseEvaluator):
    """Evaluates Management Capacity via digital records, staff training, and governance."""

    def evaluate(self, entity: AgribusinessEntity) -> float:
        mgmt = entity._management_data
        digital_score = 100.0 if mgmt.get("has_digital_records", False) else 35.0
        trained_pct = float(mgmt.get("staff_trained_pct", 0.0))
        governance = float(mgmt.get("governance_score", 0.0))

        composite = (0.30 * digital_score) + (0.30 * trained_pct) + (0.40 * governance)
        return self._clamp(composite)


class RiskEvaluator(BaseEvaluator):
    """
    Evaluates Key Risk Resilience (higher score = lower vulnerability / stronger resilience).
    Inverts raw climate and price volatility exposure scores and combines with biosecurity.
    """

    def evaluate(self, entity: AgribusinessEntity) -> float:
        risk = entity._risk_data
        climate_resilience = 100.0 - float(risk.get("climate_risk_score", 50.0))
        price_resilience = 100.0 - float(risk.get("price_volatility_score", 50.0))
        biosecurity = float(risk.get("biosecurity_score", 50.0))

        composite = (
            (0.35 * climate_resilience)
            + (0.35 * price_resilience)
            + (0.30 * biosecurity)
        )
        return self._clamp(composite)


class GrowthEvaluator(BaseEvaluator):
    """Evaluates Growth & Investment Readiness via expansion capacity and financial audit readiness."""

    def evaluate(self, entity: AgribusinessEntity) -> float:
        growth = entity._growth_data
        expansion_cap = float(growth.get("expansion_land_or_capacity_pct", 0.0))
        audit_score = 100.0 if growth.get("audit_ready", False) else 30.0

        composite = (0.50 * expansion_cap) + (0.50 * audit_score)
        return self._clamp(composite)