import os
from typing import Any, Dict, Optional

import requests
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_API_URL = "https://api.openai.com/v1/chat/completions"
LLM_MODEL = "gpt-4o-mini"


def build_prompt(form_data: Dict[str, str]) -> str:
    patient_name = form_data.get("patient_name", "").strip()
    patient_dob = form_data.get("patient_dob", "").strip()
    provider_npi = form_data.get("provider_npi", "").strip()
    patient_mrn = form_data.get("patient_mrn", "").strip()
    primary_concern = form_data.get("primary_concern", "").strip()

    identifier_part = ""
    if patient_mrn:
        identifier_part = f"Patient MRN: {patient_mrn}"
    elif provider_npi:
        identifier_part = f"Referring Provider NPI: {provider_npi}"

    lines = [
        "You are a clinical assistant generating a structured care plan.",
        "",
        f"Patient name: {patient_name}",
        f"Date of birth: {patient_dob}",
        identifier_part,
        f"Primary concern or diagnosis: {primary_concern}",
        "",
        "Please generate a concise, structured, and clinically appropriate care plan.",
    ]

    return "\n".join(lines)


def call_llm(prompt: str) -> Optional[str]:
    if not LLM_API_KEY:
        return "LLM_API_KEY is not configured in the environment."

    headers = {
        "Authorization": f"Bearer {LLM_API_KEY}",
        "Content-Type": "application/json",
    }
    data: Dict[str, Any] = {
        "model": LLM_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "You generate care plans based on brief patient information.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
    }

    response = requests.post(LLM_API_URL, headers=headers, json=data, timeout=60)
    response.raise_for_status()
    body = response.json()

    try:
        return body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return "Unexpected response format from LLM API."


def careplan_view(request: HttpRequest) -> HttpResponse:
    careplan_result: Optional[str] = None

    if request.method == "POST":
        form_data = {
            "patient_name": request.POST.get("patient_name", ""),
            "patient_dob": request.POST.get("patient_dob", ""),
            "provider_npi": request.POST.get("provider_npi", ""),
            "patient_mrn": request.POST.get("patient_mrn", ""),
            "primary_concern": request.POST.get("primary_concern", ""),
        }
        prompt = build_prompt(form_data)
        careplan_result = call_llm(prompt)

    return render(
        request,
        "careplan/careplan_form.html",
        {
            "careplan_result": careplan_result,
        },
    )

