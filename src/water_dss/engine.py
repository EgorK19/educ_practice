"""Ядро расчёта приоритета инцидентов и формирования рекомендаций диспетчеру ЦДС."""
from typing import Iterable, List, Optional
from . import CrewCandidate, DispatchRecommendation, IncidentInput

CATEGORY_SPECIALIZATION = {
    "pipe_burst": "network_avr",
    "minor_leak": "network_avr",
    "pump_failure": "pump_power",
    "quality_alert": "quality_lab",
}

CATEGORY_BASE_WEIGHT = {
    "pipe_burst": 18.0,
    "pump_failure": 16.0,
    "quality_alert": 20.0,
    "minor_leak": 6.0,
}


def calculate_priority_score(inc: IncidentInput) -> float:
    """Многокритериальная оценка критичности инцидента по шкале [0; 100]."""
    if inc.nominal_pressure_bar <= 0:
        raise ValueError("nominal_pressure_bar must be positive")
    if inc.current_pressure_bar < 0:
        raise ValueError("current_pressure_bar cannot be negative")
    if not (0.0 <= inc.flow_drop_pct <= 100.0):
        raise ValueError("flow_drop_pct must be within [0, 100]")

    pressure_deficit_ratio = max(
        0.0, (inc.nominal_pressure_bar - inc.current_pressure_bar) / inc.nominal_pressure_bar
    )
    pressure_component = min(35.0, pressure_deficit_ratio * 55.0)
    flow_component = min(20.0, inc.flow_drop_pct * 0.35)
    social_component = min(20.0, inc.social_objects_cnt * 4.0)
    population_component = min(10.0, (inc.affected_consumers / 500.0) * 1.5)
    aging_component = min(5.0, max(0, inc.age_minutes) * 0.1)
    category_component = CATEGORY_BASE_WEIGHT.get(inc.incident_category, 8.0) * 0.5

    total = (
        pressure_component
        + flow_component
        + social_component
        + population_component
        + aging_component
        + category_component
    )
    return round(min(100.0, total), 2)


def classify_severity(score: float) -> tuple[str, int]:
    """Определение класса критичности и нормативного времени реагирования (SLA, мин)."""
    if score >= 80.0:
        return "CRITICAL", 15
    if score >= 60.0:
        return "HIGH", 30
    if score >= 35.0:
        return "MEDIUM", 60
    return "LOW", 180


def select_best_crew(
    inc: IncidentInput, crews: Iterable[CrewCandidate]
) -> Optional[CrewCandidate]:
    """Выбор оптимальной свободной бригады по профилю аварии, району и времени прибытия."""
    required_spec = CATEGORY_SPECIALIZATION.get(inc.incident_category, "network_avr")
    available_crews = [c for c in crews if c.available]
    if not available_crews:
        return None

    matching = [c for c in available_crews if c.specialization == required_spec]
    pool = matching if matching else available_crews

    def rank_key(crew: CrewCandidate) -> tuple[int, int, str]:
        same_district_bonus = 0 if crew.base_district == inc.district else 1
        return (same_district_bonus, crew.eta_minutes, crew.crew_code)

    return min(pool, key=rank_key)


def build_action_text(
    inc: IncidentInput, severity: str, crew: Optional[CrewCandidate]
) -> str:
    """Формирование текстовой оперативной рекомендации для диспетчера водоканала."""
    crew_part = (
        f"направить бригаду {crew.crew_code} (ETA {crew.eta_minutes} мин)"
        if crew
        else "эскалировать старшему диспетчеру: нет свободных бригад"
    )
    if inc.incident_category == "pipe_burst":
        tech = "локализовать аварийный участок задвижками, перевести питание на резервную ветку"
    elif inc.incident_category == "pump_failure":
        tech = "выполнить пуск резервного насосного агрегата по схеме АВР"
    elif inc.incident_category == "quality_alert":
        tech = "скорректировать дозирование реагентов и отобрать контрольную пробу воды"
    else:
        tech = "выполнить плановый осмотр запорной арматуры и устранить утечку"

    return f"[{severity}] Узел {inc.node_code}: {tech}; {crew_part}."


def evaluate_batch(
    incidents: Iterable[IncidentInput], crews: List[CrewCandidate]
) -> List[DispatchRecommendation]:
    """Пакетное ранжирование очереди заявок и распределение свободных бригад."""
    scored = sorted(
        ((calculate_priority_score(inc), inc) for inc in incidents),
        key=lambda pair: (-pair[0], pair[1].ticket_id),
    )
    remaining_crews = list(crews)
    results: List[DispatchRecommendation] = []

    for score, inc in scored:
        severity, sla_min = classify_severity(score)
        chosen = select_best_crew(inc, remaining_crews)
        if chosen is not None:
            remaining_crews = [
                CrewCandidate(
                    c.crew_code, c.specialization, c.base_district, False, c.eta_minutes
                )
                if c.crew_code == chosen.crew_code
                else c
                for c in remaining_crews
            ]
        action = build_action_text(inc, severity, chosen)
        results.append(
            DispatchRecommendation(
                ticket_id=inc.ticket_id,
                node_code=inc.node_code,
                priority_score=score,
                severity_level=severity,
                sla_response_min=sla_min,
                recommended_crew=chosen.crew_code if chosen else None,
                recommended_action=action,
            )
        )
    return results
