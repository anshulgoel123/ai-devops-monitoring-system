
from app.incident_detector import detect_incidents


def test_no_incidents():
    incidents = detect_incidents(40, 50, 60)

    assert incidents == []


def test_cpu_critical():
    incidents = detect_incidents(95, 50, 60)

    assert len(incidents) == 1
    assert incidents[0]["metric"] == "CPU"
    assert incidents[0]["severity"] == "CRITICAL"


def test_memory_warning():
    incidents = detect_incidents(40, 85, 60)

    assert len(incidents) == 1
    assert incidents[0]["metric"] == "Memory"
    assert incidents[0]["severity"] == "WARNING"


def test_disk_warning():
    incidents = detect_incidents(40, 50, 88)

    assert len(incidents) == 1
    assert incidents[0]["metric"] == "Disk"
    assert incidents[0]["severity"] == "WARNING"


def test_multiple_incidents():
    incidents = detect_incidents(95, 92, 88)

    assert len(incidents) == 3
    assert incidents[0]["severity"] == "CRITICAL"
    assert incidents[1]["severity"] == "CRITICAL"
    assert incidents[2]["severity"] == "WARNING"
