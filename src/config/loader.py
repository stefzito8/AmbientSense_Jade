"""
Configuration loader — module 7.7, requirement R7.

Resolution order for the YAML path:
    1. explicit `path` argument
    2. $AMBIENTSENSE_CONFIG
    3. ./config/config.yaml

All modules on the Raspberry Pi read their parameters from the Config
object returned here. Nothing else in the codebase should open YAML.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


class ConfigError(ValueError):
    """Raised when the configuration file is missing or malformed."""


@dataclass
class SystemCfg:
    name: str
    rpi_id: str


@dataclass
class SensorEntry:
    enabled: bool
    params: Dict[str, Any]


@dataclass
class EventEntry:
    enabled: bool
    params: Dict[str, Any]


@dataclass
class LoggingCfg:
    file: str
    format: str
    rotation_mb: int = 10


@dataclass
class CommunicationCfg:
    protocol: str
    mqtt: Dict[str, Any] = field(default_factory=dict)
    http: Dict[str, Any] = field(default_factory=dict)
    retry_interval_s: float = 5.0
    health_publish_interval_s: float = 10.0


@dataclass
class NotificationCfg:
    display_duration_s: float
    labels: Dict[str, str]


@dataclass
class Config:
    system: SystemCfg
    sensors: Dict[str, SensorEntry]
    events: Dict[str, EventEntry]
    logging: LoggingCfg
    communication: CommunicationCfg
    notification: NotificationCfg
    path: str
    raw: Dict[str, Any]


def load_config(path: Optional[str] = None) -> Config:
    p = Path(path or os.environ.get("AMBIENTSENSE_CONFIG", "config/config.yaml"))
    if not p.exists():
        raise ConfigError(f"config file not found: {p}")
    with p.open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    if not isinstance(raw, dict):
        raise ConfigError("config root must be a mapping")
    return _build(raw, str(p.resolve()))


def _require(d: Dict[str, Any], keys) -> None:
    missing = [k for k in keys if k not in d]
    if missing:
        raise ConfigError(f"missing keys in config: {missing}")


def _build(raw: Dict[str, Any], path: str) -> Config:
    _require(raw, ["system", "sensors", "events", "logging", "communication", "notification"])

    s = raw["system"]
    _require(s, ["name", "rpi_id"])
    system = SystemCfg(name=str(s["name"]), rpi_id=str(s["rpi_id"]))

    sensors = {
        name: SensorEntry(
            enabled=bool(cfg.get("enabled", True)),
            params={k: v for k, v in cfg.items() if k != "enabled"},
        )
        for name, cfg in raw["sensors"].items()
    }
    events = {
        name: EventEntry(
            enabled=bool(cfg.get("enabled", True)),
            params={k: v for k, v in cfg.items() if k != "enabled"},
        )
        for name, cfg in raw["events"].items()
    }

    log_raw = raw["logging"]
    _require(log_raw, ["file", "format"])
    log_cfg = LoggingCfg(
        file=str(log_raw["file"]),
        format=str(log_raw["format"]),
        rotation_mb=int(log_raw.get("rotation_mb", 10)),
    )

    comm = raw["communication"]
    _require(comm, ["protocol"])
    comm_cfg = CommunicationCfg(
        protocol=str(comm["protocol"]),
        mqtt=comm.get("mqtt", {}),
        http=comm.get("http", {}),
        retry_interval_s=float(comm.get("retry_interval_s", 5.0)),
        health_publish_interval_s=float(comm.get("health_publish_interval_s", 10.0)),
    )

    notif = raw["notification"]
    notif_cfg = NotificationCfg(
        display_duration_s=float(notif.get("display_duration_s", 3.0)),
        labels={k: str(v) for k, v in notif.get("labels", {}).items()},
    )

    return Config(
        system=system,
        sensors=sensors,
        events=events,
        logging=log_cfg,
        communication=comm_cfg,
        notification=notif_cfg,
        path=path,
        raw=raw,
    )