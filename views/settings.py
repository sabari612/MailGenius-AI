"""Settings page for LLM configuration."""

import os

import streamlit as st

from components.ui_helpers import page_header, show_error, show_info, show_success
from services.llm_service import LLMService
from utils.config import AppConfig, get_config
from utils.constants import LLM_PROVIDERS
from utils.ollama_health import check_ollama_status


def render_settings_page(llm_service: LLMService) -> None:
    """Render application settings page."""
    page_header("Settings", "Configure LLM provider, model, and generation parameters.")

    config = get_config()

    ollama_ok, ollama_msg = check_ollama_status()
    if ollama_ok:
        show_success(ollama_msg)
    else:
        show_info(
            f"{ollama_msg} AI features will not work until Ollama is set up. "
            "You can still use the demo inbox and dashboard."
        )

    st.subheader("LLM Provider")
    provider = st.selectbox(
        "Select Provider",
        LLM_PROVIDERS,
        index=LLM_PROVIDERS.index(config.llm_provider)
        if config.llm_provider in LLM_PROVIDERS
        else 0,
    )

    st.subheader("Ollama Configuration")
    col1, col2 = st.columns(2)
    with col1:
        ollama_url = st.text_input("Ollama Base URL", value=config.ollama_base_url)
    with col2:
        ollama_model = st.text_input("Ollama Model", value=config.ollama_model)

    st.subheader("HuggingFace Configuration")
    col3, col4 = st.columns(2)
    with col3:
        hf_token = st.text_input(
            "HuggingFace API Token",
            value=config.huggingface_api_token,
            type="password",
        )
    with col4:
        hf_model = st.text_input("HuggingFace Model", value=config.huggingface_model)

    hf_endpoint = st.text_input(
        "HuggingFace Endpoint URL (optional)",
        value=config.huggingface_endpoint_url,
        placeholder="https://api-inference.huggingface.co/models/...",
    )

    st.subheader("Generation Parameters")
    col5, col6 = st.columns(2)
    with col5:
        temperature = st.slider("Temperature", 0.0, 1.0, config.temperature, 0.1)
    with col6:
        max_tokens = st.number_input("Max Tokens", 256, 8192, config.max_tokens, 256)

    if st.button("Save Settings", type="primary", use_container_width=True):
        os.environ["LLM_PROVIDER"] = provider
        os.environ["OLLAMA_BASE_URL"] = ollama_url
        os.environ["OLLAMA_MODEL"] = ollama_model
        os.environ["HUGGINGFACE_API_TOKEN"] = hf_token
        os.environ["HUGGINGFACE_MODEL"] = hf_model
        os.environ["HUGGINGFACE_ENDPOINT_URL"] = hf_endpoint
        os.environ["TEMPERATURE"] = str(temperature)
        os.environ["MAX_TOKENS"] = str(max_tokens)

        import utils.config as config_module
        config_module._config = None
        new_config = AppConfig()
        new_config.ensure_directories()
        llm_service.update_config(new_config)
        st.session_state.model_info = llm_service.get_model_info()
        show_success("Settings saved successfully.")

    st.markdown("---")
    st.subheader("Connection Test")

    if st.button("Test LLM Connection", use_container_width=True):
        with st.spinner("Testing connection..."):
            success, message = llm_service.test_connection()
            if success:
                show_success(message)
            else:
                show_error(message)

    st.markdown("---")
    st.subheader("Current Configuration")
    model_info = llm_service.get_model_info()
    st.json(model_info)
