from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime

from flows import internal

MIB = 1024 * 1024
UPLOAD_LIMIT = 100 * MIB
PORT_LIMIT = 12
PORT_ACTIVITY = "Port activity"
LARGE_UPLOAD = "Large outbound flow"
KINDS = (PORT_ACTIVITY, LARGE_UPLOAD)


@dataclass(frozen=True)
class Alert:
    kind: str
    host: str
    start: datetime
    end: datetime
    reason: str
    lines: tuple[int, ...]


def inside_window(flow):
    return flow.time.replace(minute=flow.time.minute // 15 * 15, second=0, microsecond=0)


def is_large_outbound(flow):
    return flow.outbound and flow.size >= UPLOAD_LIMIT


def upload_alert(flow):
    reason = f"{flow.size / MIB:.1f} MiB to {flow.dst} on {flow.protocol}/{flow.port}"
    return Alert(LARGE_UPLOAD, flow.src, flow.time, flow.time, reason, (flow.line,))


def port_alert(host, rows):
    first_by_port = {}
    for row in rows:
        first_by_port.setdefault(row.port, row)
    if len(first_by_port) < PORT_LIMIT:
        return None
    witnesses = list(first_by_port.values())
    destinations = len({row.dst for row in rows})
    reason = f"{len(witnesses)} distinct ports across {destinations} destination(s)"
    return Alert(PORT_ACTIVITY, host, witnesses[0].time, witnesses[-1].time,
                 reason, tuple(row.line for row in witnesses))


def scan(export):
    groups = defaultdict(list)
    alerts = []
    for flow in export.flows:
        if is_large_outbound(flow):
            alerts.append(upload_alert(flow))
        if flow.protocol == "TCP" and flow.port and internal(flow.src):
            groups[(flow.src, inside_window(flow))].append(flow)
    for (host, _), rows in groups.items():
        alert = port_alert(host, rows)
        if alert:
            alerts.append(alert)
    return sorted(alerts, key=lambda item: (item.start, item.host, item.kind))


def select(alerts, *, kind=None, host=None):
    return [
        alert for alert in alerts
        if (kind is None or kind == alert.kind) and (host is None or host == alert.host)
    ]
