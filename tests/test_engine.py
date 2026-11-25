"""Модульные тесты компонента СППР диспетчеризации водоснабжения (water_dss)."""
import pytest

from water_dss import CrewCandidate, IncidentInput
from water_dss.engine import (
    calculate_priority_score,
    classify_severity,
    evaluate_batch,
    select_best_crew,
)


def test_critical_pipe_burst_with_social_objects() -> None:
    inc = IncidentInput(
        ticket_id=1,
        node_code="MAG-03",
        district="Центральный",
        incident_category="pipe_burst",
        nominal_pressure_bar=4.5,
        current_pressure_bar=2.1,
        flow_drop_pct=48.5,
        social_objects_cnt=6,
        affected_consumers=4200,
        age_minutes=14,
    )
    score = calculate_priority_score(inc)
    severity, sla = classify_severity(score)
    assert score >= 80.0
    assert severity == "CRITICAL"
    assert sla == 15


def test_minor_leak_low_priority() -> None:
    inc = IncidentInput(
        ticket_id=2,
        node_code="MAG-05",
        district="Восточный",
        incident_category="minor_leak",
        nominal_pressure_bar=3.6,
        current_pressure_bar=3.35,
        flow_drop_pct=5.0,
        social_objects_cnt=0,
        affected_consumers=150,
        age_minutes=5,
    )
    score = calculate_priority_score(inc)
    severity, sla = classify_severity(score)
    assert score < 35.0
    assert severity == "LOW"
    assert sla == 180


def test_crew_selection_prefers_matching_specialization_and_district() -> None:
    inc = IncidentInput(
        ticket_id=3,
        node_code="VNS-01",
        district="Северный",
        incident_category="pump_failure",
        nominal_pressure_bar=4.2,
        current_pressure_bar=2.6,
        flow_drop_pct=30.0,
        social_objects_cnt=3,
        affected_consumers=2100,
    )
    crews = [
        CrewCandidate("AVR-1", "network_avr", "Северный", True, 12),
        CrewCandidate("NEP-2", "pump_power", "Южный", True, 14),
        CrewCandidate("NEP-1", "pump_power", "Северный", True, 19),
    ]
    best = select_best_crew(inc, crews)
    assert best is not None
    assert best.crew_code == "NEP-1"


def test_batch_ranking_and_unique_crew_allocation() -> None:
    incidents = [
        IncidentInput(10, "MAG-05", "Восточный", "minor_leak", 3.6, 3.3, 8.0, 0, 200),
        IncidentInput(11, "MAG-03", "Центральный", "pipe_burst", 4.5, 2.0, 50.0, 5, 4000),
    ]
    crews = [CrewCandidate("AVR-1", "network_avr", "Центральный", True, 15)]
    recs = evaluate_batch(incidents, crews)
    assert [r.ticket_id for r in recs] == [11, 10]
    assert recs[0].recommended_crew == "AVR-1"
    assert recs[1].recommended_crew is None
    assert "нет свободных бригад" in recs[1].recommended_action


def test_validation_rejects_invalid_pressure_or_flow() -> None:
    bad_pressure = IncidentInput(
        99, "VNS-01", "Северный", "pipe_burst", 0.0, 2.0, 10.0, 1, 500
    )
    with pytest.raises(ValueError, match="nominal_pressure_bar"):
        calculate_priority_score(bad_pressure)

    bad_flow = IncidentInput(
        100, "VNS-01", "Северный", "pipe_burst", 4.0, 2.0, 125.0, 1, 500
    )
    with pytest.raises(ValueError, match="flow_drop_pct"):
        calculate_priority_score(bad_flow)
