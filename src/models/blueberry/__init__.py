"""
Blueberry LLM module for MMC.

This module provides the Blueberry minimal dense LLM architecture
with Squared ReLU feedforward and GQA (Grouped Query Attention).

Components:
    - MinimalLLM: Core Blueberry model
    - BlueberryWrapper: MMCModel-compliant wrapper

Source: 5-dollar-llm project
"""

from .blueberry_wrapper import BlueberryWrapper, create_blueberry

__all__ = [
    "BlueberryWrapper",
    "create_blueberry",
]
