import json
import pytest
from unittest.mock import Mock

from app import ai_analyzer


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(RuntimeError, match="Gemini API key is not configured"):
        ai_analyzer.analyze_incident({
            "metric": "CPU",
            "value": 95,
            "severity": "CRITICAL",
            "message": "CPU usage is critically high."
        })


def test_successful_ai_analysis(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")

    expected_analysis = {
        "root_cause": "High CPU utilization",
        "possible_causes": ["Heavy application workload"],
        "recommended_actions": ["Inspect running processes"],
        "preventive_actions": ["Configure CPU alerts"]
    }

    mock_client = Mock()
    mock_client.models.generate_content.return_value.text = json.dumps(
        expected_analysis
    )

    monkeypatch.setattr(
        ai_analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    incident = {
        "metric": "CPU",
        "value": 95,
        "severity": "CRITICAL",
        "message": "CPU usage is critically high."
    }

    result = ai_analyzer.analyze_incident(incident)

    assert result == expected_analysis
    mock_client.models.generate_content.assert_called_once()



def test_retry_on_gemini_503(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")

    expected_analysis = {
        "root_cause": "High CPU utilization",
        "possible_causes": ["Heavy workload"],
        "recommended_actions": ["Inspect processes"],
        "preventive_actions": ["Configure alerts"]
    }

    mock_client = Mock()

    from google.genai import errors

    mock_client.models.generate_content.side_effect = [
        errors.ServerError(
            503,
            {"error": {"message": "Temporary service unavailable"}}
        ),
        Mock(text=json.dumps(expected_analysis))
    ]

    monkeypatch.setattr(
        ai_analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    monkeypatch.setattr(ai_analyzer.time, "sleep", lambda seconds: None)

    incident = {
        "metric": "CPU",
        "value": 95,
        "severity": "CRITICAL",
        "message": "CPU usage is critically high."
    }

    result = ai_analyzer.analyze_incident(incident)

    assert result == expected_analysis
    assert mock_client.models.generate_content.call_count == 2



def test_invalid_json_response(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")

    mock_client = Mock()
    mock_client.models.generate_content.return_value.text = "Invalid JSON response"

    monkeypatch.setattr(
        ai_analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    incident = {
        "metric": "CPU",
        "value": 95,
        "severity": "CRITICAL",
        "message": "CPU usage is critically high."
    }

    with pytest.raises(json.JSONDecodeError):
        ai_analyzer.analyze_incident(incident)


def test_reject_non_object_response(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")

    mock_client = Mock()
    mock_client.models.generate_content.return_value.text = '["invalid"]'

    monkeypatch.setattr(
        ai_analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    incident = {
        "metric": "CPU",
        "value": 95,
        "severity": "CRITICAL",
        "message": "CPU usage is critically high."
    }

    with pytest.raises(ValueError, match="JSON object"):
        ai_analyzer.analyze_incident(incident)


def test_reject_invalid_field_types(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")

    invalid_analysis = {
        "root_cause": 123,
        "possible_causes": ["Heavy workload"],
        "recommended_actions": ["Inspect processes"],
        "preventive_actions": ["Configure alerts"]
    }

    mock_client = Mock()
    mock_client.models.generate_content.return_value.text = json.dumps(
        invalid_analysis
    )

    monkeypatch.setattr(
        ai_analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    incident = {
        "metric": "CPU",
        "value": 95,
        "severity": "CRITICAL",
        "message": "CPU usage is critically high."
    }

    with pytest.raises(ValueError, match="root_cause"):
        ai_analyzer.analyze_incident(incident)


def test_reject_empty_list_items(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")

    invalid_analysis = {
        "root_cause": "High CPU utilization",
        "possible_causes": ["Heavy workload", ""],
        "recommended_actions": ["Inspect processes"],
        "preventive_actions": ["Configure alerts"]
    }

    mock_client = Mock()
    mock_client.models.generate_content.return_value.text = json.dumps(
        invalid_analysis
    )

    monkeypatch.setattr(
        ai_analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    incident = {
        "metric": "CPU",
        "value": 95,
        "severity": "CRITICAL",
        "message": "CPU usage is critically high."
    }

    with pytest.raises(ValueError, match="possible_causes"):
        ai_analyzer.analyze_incident(incident)
