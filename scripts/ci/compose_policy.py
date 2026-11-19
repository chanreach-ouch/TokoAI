"""Reject a rehearsal plan unless all data resources/networking are disposable."""
import json
import sys


def validate(config):
    project = config["name"]
    assert project.startswith("tokoai-ci-compose-") and len(project.removeprefix("tokoai-ci-compose-")) == 32
    assert config["networks"]["default"]["internal"] is True
    for service in config["services"].values():
        assert service["restart"] == "no"
        assert not service.get("privileged", False)
        assert set(service.get("networks", {})) == {"default"}
        assert not service.get("container_name")
        for volume in service.get("volumes", []):
            assert volume["type"] == "volume" and volume["source"] in config["volumes"]
        assert not service.get("ports"), "Rehearsal publishes no host ports"
    for role in ("postgres", "redis"):
        assert not config["services"][role].get("ports")
    redis = config["services"]["redis"]
    assert redis.get("user") == "999:1000", "Redis must run as its explicit service UID"
    assert redis.get("entrypoint") == ["redis-server"] and redis.get("command") == ["/etc/redis/redis.conf"], "Redis external-module autoload must remain bypassed"
    assert redis.get("read_only") is True and redis.get("cap_drop") == ["ALL"]
    for volume in config["volumes"].values():
        assert not volume.get("external") and volume["name"].startswith(project + "_")
    for role in ("backend", "worker"):
        assert config["services"][role]["environment"]["APP_ENV"] == "test"
        assert config["services"][role]["environment"]["TOKOAI_SYNTHETIC_ONLY"] == "1"


if __name__ == "__main__":
    validate(json.load(sys.stdin))  # Consumed privately; never echo rendered secret paths/config.
    print("Compose rehearsal scope: fresh project/volumes, internal network, no database host ports")
