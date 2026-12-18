from datetime import datetime

from pydantic import Field

from app.schemas import CamelModel


class MetricSnapshot(CamelModel):
    mae: float | None = None
    rmse: float | None = None
    mape_percent: float | None = None
    sample_count: int = 0


class UciModelComparisonRow(CamelModel):
    model_key: str
    model_name: str
    is_baseline: bool
    is_selected: bool
    validation_metrics: MetricSnapshot
    test_metrics: MetricSnapshot
    walk_forward_metrics: MetricSnapshot
    beats_baseline_on_val: bool
    beats_baseline_on_test: bool
    beats_baseline_on_walk_forward: bool


class UciDatasetSummary(CamelModel):
    dataset_name: str
    source_url: str
    currency: str = "GBP"
    raw_rows: int
    clean_rows: int
    complete_months: int
    supervised_rows: int
    complete_month_range: str
    train_months: list[str]
    validation_months: list[str]
    test_months: list[str]
    excluded_partial_months: list[str]
    is_production_ready: bool
    selection_criterion: str


class ModelEvaluationSummary(CamelModel):
    model_name: str
    model_version: str
    baseline_name: str
    trained_at: datetime
    training_period: str
    validation_period: str
    train_samples: int
    test_samples: int
    model_mae: float
    model_rmse: float
    model_mape_percent: float | None = None
    baseline_mae: float
    baseline_rmse: float
    baseline_mape_percent: float | None = None
    beats_baseline: bool
    is_synthetic_data: bool
    evaluation_currency: str | None = None
    uci_walk_forward_rmse: float | None = None
    uci_test_rmse: float | None = None
    uci_test_mape_percent: float | None = None
    is_production_ready: bool = False
    feature_weights: dict[str, float] = Field(default_factory=dict)


class BusinessMlEvaluationResponse(CamelModel):
    business_id: str
    is_synthetic_demo: bool
    models: list[ModelEvaluationSummary]
    dataset_summary: UciDatasetSummary | None = None
    uci_model_comparison: list[UciModelComparisonRow] = Field(default_factory=list)
    limitations: list[str]
