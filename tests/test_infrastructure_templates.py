"""Offline ingress/monitoring boundaries; not nginx/promtool runtime proof."""
from pathlib import Path
import re

import yaml

ROOT = Path(__file__).parents[1]


def test_host_proxy_keeps_credentials_and_control_plane_private():
    config = (ROOT / "ops/tls/nginx.conf.template").read_text()
    assert set(re.findall(r"\$\{([^}]+)\}", config)) == {"TOKOAI_PUBLIC_HOST"}
    assert "ssl_protocols TLSv1.2 TLSv1.3;" in config
    assert "proxy_set_header X-Forwarded-For $remote_addr;" in config
    assert "$proxy_add_x_forwarded_for" not in config
    assert "access_log off;" in config and "error_log /dev/null crit;" in config
    assert "proxy_cache off;" in config
    assert "(internal|health|docs|redoc)" in config
    assert "proxy_set_header Origin" not in config
    assert "proxy_set_header Cookie" not in config
    assert "proxy_cookie_flags" not in config  # App owns __Host/CSRF policy.
    assert "127.0.0.1:8000" in config and "127.0.0.1:3000" in config
    assert "includeSubDomains" not in config and "preload" not in config


def test_scrape_credentials_are_files_and_endpoints_are_local():
    config = yaml.safe_load((ROOT / "ops/prometheus.proposed.yml").read_text())
    jobs = {s["job_name"]: s for s in config["scrape_configs"]}
    assert jobs["tokoai"]["authorization"] == {"type": "Bearer", "credentials_file": "/etc/tokoai/secrets/ops_metrics_token"}
    assert jobs["tokoai"]["metrics_path"] == "/internal/metrics"
    for scrape in jobs.values():
        assert "params" not in scrape and "bearer_token" not in scrape
        for group in scrape["static_configs"]:
            assert all(t.startswith("127.0.0.1:") for t in group["targets"])
    assert config["rule_files"] == ["/etc/tokoai/alerts.yml"]
