"""
Blueberry LLM module for Olympiad-AI.

This module provides the Blueberry minimal dense LLM architecture
with Squared ReLU feedforward and GQA (Grouped Query Attention).

Components:
    - MinimalLLM: Core Blueberry model
    - BlueberryWrapper: OlympiadModel-compliant wrapper

Source: 5-dollar-llm project
"""

from .blueberry_wrapper import BlueberryWrapper, create_blueberry

__all__ = [
    "BlueberryWrapper",
    "create_blueberry",
]
