import streamlit.components.v1 as components
import os

_COMPONENT_DIR = os.path.join(os.path.dirname(__file__), "frontend")


def chat_component(messages=None, voice_enabled=False, key=None):
    return components.declare_component(
        "chat_component",
        path=_COMPONENT_DIR,
    )(messages=messages or [], voice_enabled=voice_enabled, key=key, default=None)
