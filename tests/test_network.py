# tests/test_network.py
import pytest
from nocti_portscan.utils import network

# =========================
# is_valid_ip tests
# =========================
@pytest.mark.parametrize(
    "ip,expected",
    [
        ("127.0.0.1", True),
        ("::1", True),
        ("256.256.256.256", False),
        ("abcd", False),
        ("", False),
        (None, False),
    ],
)
def test_is_valid_ip(ip, expected):
    assert network.is_valid_ip(ip) == expected


# =========================
# is_valid_hostname tests
# =========================
@pytest.mark.parametrize(
    "hostname,expected",
    [
        ("example.com", True),
        ("sub.domain.example.com", True),
        ("-invalid.com", False),
        ("invalid-.com", False),
        ("in..valid.com", False),
        ("", False),
        (None, False),
    ],
)
def test_is_valid_hostname(hostname, expected):
    assert network.is_valid_hostname(hostname) == expected


# =========================
# resolve_hostname tests
# =========================
def test_resolve_hostname_valid():
    ip = network.resolve_hostname("localhost")
    assert network.is_valid_ip(ip)

def test_resolve_hostname_invalid():
    assert network.resolve_hostname("nonexistent.invalid") is None


# =========================
# normalize_target tests
# =========================
@pytest.mark.parametrize(
    "target,expected_ip",
    [
        ("127.0.0.1", "127.0.0.1"),
        ("localhost", "127.0.0.1"),  # assuming localhost resolves to 127.0.0.1
        (" [::1] ", "::1"),
        ("127.0.0.1:80", "127.0.0.1"),
        ("invalid_host", None),
        ("", None),
        (None, None),
    ],
)
def test_normalize_target(monkeypatch, target, expected_ip):
    # Patch resolve_hostname for localhost
    monkeypatch.setattr(network, "resolve_hostname", lambda x: "127.0.0.1")
    assert network.normalize_target(target) == expected_ip


# =========================
# is_port_valid tests
# =========================
@pytest.mark.parametrize(
    "port,expected",
    [
        (80, True),
        (0, False),
        (65535, True),
        (65536, False),
        (-1, False),
        ("80", False),
    ],
)
def test_is_port_valid(port, expected):
    assert network.is_port_valid(port) == expected


# =========================
# parse_port_range tests
# =========================
@pytest.mark.parametrize(
    "input_str,expected",
    [
        ("80", [80]),
        ("20-22", [20, 21, 22]),
        ("22,80,443", [22, 80, 443]),
        ("22,80-82", [22, 80, 81, 82]),
        ("0,65536", []),
        ("abc", []),
        ("", []),
    ],
)
def test_parse_port_range(input_str, expected):
    assert network.parse_port_range(input_str) == expected


# =========================
# chunk_ports tests
# =========================
def test_chunk_ports_normal():
    ports = [1, 2, 3, 4, 5]
    chunks = network.chunk_ports(ports, 2)
    assert chunks == [[1, 2], [3, 4], [5]]


def test_chunk_ports_edge_cases():
    # chunk size larger than list
    ports = [1, 2, 3]
    assert network.chunk_ports(ports, 10) == [[1, 2, 3]]

    # invalid port in list
    ports = [1, 70000]
    assert network.chunk_ports(ports, 2) == []

    # empty list
    assert network.chunk_ports([], 2) == []

    # invalid chunk size
    assert network.chunk_ports([1, 2, 3], 0) == []