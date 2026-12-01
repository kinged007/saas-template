"""Test-only example settings (mirrors the demo's message string)."""

from __future__ import annotations

from pydantic_settings import BaseSettings


class ExampleSettings(BaseSettings):
    example_message: str = "hello from the example extension"


example_settings = ExampleSettings()
