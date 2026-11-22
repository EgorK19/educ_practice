"""CLI и легковесный HTTP JSON-сервис модуля СППР диспетчеризации водоснабжения."""
import argparse
import json
import os
import platform
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Dict

from . import CrewCandidate, IncidentInput
from .engine import evaluate_batch


def run_demo_file(input_path: Path) -> Dict[str, Any]:
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    incidents = [IncidentInput(**item) for item in payload["incidents"]]
    crews = [CrewCandidate(**item) for item in payload["crews"]]
    recs = evaluate_batch(incidents, crews)
    return {
        "service": "water-dss-engine",
        "instance": os.getenv("INSTANCE_ID", platform.node()),
        "processed_count": len(recs),
        "recommendations": [r.__dict__ for r in recs],
    }


class DSSRequestHandler(BaseHTTPRequestHandler):
    sample_path: Path = Path("data/sample_incidents.json")

    def _send_json(self, code: int, data: Dict[str, Any]) -> None:
        raw = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            self._send_json(
                200,
                {
                    "status": "ok",
                    "service": "water-dss-engine",
                    "instance": os.getenv("INSTANCE_ID", platform.node()),
                },
            )
        elif self.path == "/api/recommendations":
            self._send_json(200, run_demo_file(self.sample_path))
        else:
            self._send_json(404, {"error": "not_found"})

    def log_message(self, fmt: str, *args: Any) -> None:
        return


def main() -> int:
    parser = argparse.ArgumentParser(description="СППР диспетчеризации водоснабжения")
    parser.add_argument("--input", type=Path, default=Path("data/sample_incidents.json"))
    parser.add_argument("--serve", action="store_true", help="Запустить HTTP API")
    parser.add_argument("--port", type=int, default=int(os.getenv("API_PORT", "8080")))
    args = parser.parse_args()

    if args.serve:
        DSSRequestHandler.sample_path = args.input
        srv = HTTPServer(("0.0.0.0", args.port), DSSRequestHandler)
        print(f"water-dss HTTP API listening on 0.0.0.0:{args.port}", flush=True)
        srv.serve_forever()
        return 0

    result = run_demo_file(args.input)
    print(f"Обработано аварийных заявок: {result['processed_count']} (узел: {result['instance']})")
    print("-" * 86)
    for r in result["recommendations"]:
        crew = r["recommended_crew"] or "НЕТ БРИГАДЫ"
        print(
            f"Заявка #{r['ticket_id']:02d} | {r['node_code']:<6} | "
            f"Балл: {r['priority_score']:>5.2f} | {r['severity_level']:<8} | "
            f"SLA: {r['sla_response_min']:>3} мин | Бригада: {crew}"
        )
        print(f"  -> {r['recommended_action']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
