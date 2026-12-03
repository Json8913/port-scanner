import argparse
import json
import sys
from unittest.mock import patch

import pytest

import port_scanner as scanner


@pytest.mark.parametrize("spec,count", [("1-1", 1), ("20-30", 11), ("1-4096", 4096)])
def test_valid_port_ranges(spec, count):
    ports = scanner.parse_ports(spec)
    assert len(ports) == count


@pytest.mark.parametrize("spec", ["0-4", "1-65536", "4-3", "1:2", "a-b", "1-4097"])
def test_invalid_port_ranges(spec):
    with pytest.raises(argparse.ArgumentTypeError):
        scanner.parse_ports(spec)


def test_rejects_public_ip(capsys):
    with patch.object(sys, "argv", ["port_scanner.py", "8.8.8.8"]):
        with pytest.raises(SystemExit) as error:
            scanner.main()
    assert error.value.code == 2
    assert "scope is limited" in capsys.readouterr().err


def test_rejects_hostname(capsys):
    with patch.object(sys, "argv", ["port_scanner.py", "example.test"]):
        with pytest.raises(SystemExit):
            scanner.main()
    assert "hostnames are not resolved" in capsys.readouterr().err


def test_json_report_for_local_listener(capsys):
    from contextlib import contextmanager

    @contextmanager
    def fake_connection(address, timeout):
        assert address == ("127.0.0.1", 443)
        assert timeout > 0
        yield object()

    with patch.object(sys, "argv", ["port_scanner.py", "127.0.0.1", "--ports", "443-443", "--delay", "0", "--json"]):
        with patch.object(scanner.socket, "create_connection", side_effect=fake_connection):
            scanner.main()
    data = json.loads(capsys.readouterr().out)
    assert data["target"] == "127.0.0.1"
    assert data["ports_scanned"] == 1
    assert data["open_ports"][0]["port"] == 443
    assert data["open_ports"][0]["protocol"] == "tcp"


def test_connection_refused_is_not_reported_open(capsys):
    with patch.object(sys, "argv", ["port_scanner.py", "127.0.0.1", "--ports", "42-42", "--delay", "0", "--json"]):
        with patch.object(scanner.socket, "create_connection", side_effect=ConnectionRefusedError):
            scanner.main()
    assert json.loads(capsys.readouterr().out)["open_ports"] == []
