from __future__ import annotations

import requests

from newsgenie.config import Settings


def build_langchain_llm(settings: Settings, temperature: float = 0.2):
    """Return a LangChain chat model (used where we call `.invoke()`)."""

    # Import lazily so configuration-only commands can run without dependencies installed yet.
    try:
        from langchain_openai import AzureChatOpenAI, ChatOpenAI
    except ModuleNotFoundError as e:
        raise ModuleNotFoundError(
            "Missing dependency 'langchain-openai'. Install requirements.txt (pip install -r requirements.txt)."
        ) from e

    # If Azure OpenAI is configured, use AzureChatOpenAI.
    if settings.azure_openai_endpoint:
        if not settings.azure_openai_api_version or not settings.azure_openai_deployment:
            raise ValueError(
                "Azure OpenAI is enabled but missing AZURE_OPENAI_API_VERSION or AZURE_OPENAI_DEPLOYMENT"
            )

        return AzureChatOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            api_version=settings.azure_openai_api_version,
            azure_deployment=settings.azure_openai_deployment,
            temperature=temperature,
        )

    # Default: OpenAI (optionally with a custom OpenAI-compatible base URL).
    # ChatOpenAI reads OPENAI_API_KEY from env by default.
    # We keep Settings for validation/reporting, but avoid manually passing secrets around.
    return ChatOpenAI(
        model=settings.model,
        temperature=temperature,
        base_url=settings.openai_base_url,
    )


def call_chat_completions_url(
    settings: Settings,
    *,
    messages: list[dict[str, str]],
    temperature: float = 0.0,
    timeout_secs: float = 30.0,
) -> str:
    """Call a full chat/completions URL (useful for Azure APIM gateways).

    Expects `OPENAI_CHAT_COMPLETIONS_URL` to be the full endpoint including api-version.
    Uses Azure-style `api-key` header.
    """

    if not settings.openai_chat_completions_url:
        raise ValueError("OPENAI_CHAT_COMPLETIONS_URL is not set")
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is not set")

    resp = requests.post(
        settings.openai_chat_completions_url,
        headers={
            "Content-Type": "application/json",
            "api-key": settings.openai_api_key,
        },
        json={
            "messages": messages,
            "temperature": temperature,
        },
        timeout=timeout_secs,
    )

    if resp.status_code >= 400:
        raise RuntimeError(f"LLM HTTP {resp.status_code}: {resp.text}")

    data = resp.json()
    # Azure/OpenAI chat completions response shape
    return data["choices"][0]["message"]["content"]


def build_crewai_llm(settings: Settings, temperature: float = 0.2) -> str:
    """Return a CrewAI-compatible LLM spec.

    CrewAI's `Agent.llm` does NOT accept a LangChain `ChatOpenAI` instance.
    Passing a model name string is the most compatible option across CrewAI versions.

    Note: temperature is not expressed when using the string form.
    """

    _ = temperature

    # When using Azure OpenAI through CrewAI/LiteLLM, the "model" is typically the deployment name.
    if settings.azure_openai_endpoint and settings.azure_openai_deployment:
        return settings.azure_openai_deployment

    return settings.model


# Backwards compatibility for existing imports.
build_llm = build_langchain_llm
