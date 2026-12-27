import os
import json
import time
from google.genai import errors
from google import genai
from google.genai import types


def analyze_incident(incident):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("Gemini API key is not configured.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an experienced DevOps engineer.

    Analyze the following infrastructure incident:

    Metric: {incident["metric"]}
    Current Value: {incident["value"]}%
    Severity: {incident["severity"]}
    Alert: {incident["message"]}

    Provide a practical incident analysis.

    Return valid JSON with exactly these four fields:
    {{
        "root_cause": "Likely explanation of the incident",
        "possible_causes": [
            "Possible cause 1",
            "Possible cause 2"
        ],
        "recommended_actions": [
            "Troubleshooting action 1",
            "Troubleshooting action 2"
        ],
        "preventive_actions": [
            "Preventive action 1",
            "Preventive action 2"
        ]
    }}

    Do not claim certainty when the available metrics are insufficient.
    Do not invent system logs or other evidence.
    """

    # Retry once if Gemini temporarily returns a 503 error
    for attempt in range(2):
        try:
            response = client.models.generate_content(
                model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            break

        except errors.ServerError as exc:
            if exc.code != 503 or attempt == 1:
                raise

            time.sleep(2)

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    analysis = json.loads(response.text)

    required_fields = {
        "root_cause",
        "possible_causes",
        "recommended_actions",
        "preventive_actions"
    }

    if not isinstance(analysis, dict):
        raise ValueError("Gemini response must be a JSON object.")

    if set(analysis.keys()) != required_fields:
        raise ValueError(
            "Gemini response must contain exactly these four fields."
        )

    if not isinstance(analysis["root_cause"], str) or not analysis["root_cause"].strip():
        raise ValueError("root_cause must be a non-empty string.")

    list_fields = [
        "possible_causes",
        "recommended_actions",
        "preventive_actions"
    ]

    for field in list_fields:
        if not isinstance(analysis[field], list):
            raise ValueError(f"{field} must be a list.")

        if not all(
            isinstance(item, str) and item.strip()
            for item in analysis[field]
        ):
            raise ValueError(f"Every item in {field} must be a non-empty string.")

    return analysis
