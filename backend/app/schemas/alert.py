from app.schemas import CamelModel


class RiskAlertResponse(CamelModel):
    id: str
    alert_type: str
    severity: str
    metric_name: str
    observed_value: str
    threshold_value: str
    reporting_period: str
    explanation: str
    suggested_action: str
    limitations: str
