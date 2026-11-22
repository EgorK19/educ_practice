"""Модели данных СППР диспетчеризации водоснабжения и обработки аварийных заявок."""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class IncidentInput:
    """Входные параметры аварийной заявки и телеметрии узла водоснабжения."""
    ticket_id: int
    node_code: str
    district: str
    incident_category: str  # 'pipe_burst' | 'pump_failure' | 'quality_alert' | 'minor_leak'
    nominal_pressure_bar: float
    current_pressure_bar: float
    flow_drop_pct: float
    social_objects_cnt: int
    affected_consumers: int
    age_minutes: int = 0


@dataclass(frozen=True)
class CrewCandidate:
    """Параметры аварийно-восстановительной бригады."""
    crew_code: str
    specialization: str  # 'network_avr' | 'pump_power' | 'quality_lab'
    base_district: str
    available: bool
    eta_minutes: int


@dataclass(frozen=True)
class DispatchRecommendation:
    """Результат работы модуля поддержки принятия решений для диспетчера."""
    ticket_id: int
    node_code: str
    priority_score: float
    severity_level: str  # 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW'
    sla_response_min: int
    recommended_crew: Optional[str]
    recommended_action: str
