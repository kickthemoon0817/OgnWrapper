"""
OmniGraph Abstraction Layer (OAL) - A Pythonic Framework for Declarative OmniGraph Authoring

This module provides a high-level, object-oriented interface for creating and managing OmniGraphs
in NVIDIA Omniverse, addressing the challenges of the low-level og.Controller.edit() API.

Key Features:
- Object-oriented representation of graphs, nodes, and attributes
- Declarative syntax for graph construction
- Type-safe connections and attribute access
- Bidirectional parsing and generation
- Enhanced debugging capabilities
- Comprehensive connect method for complex graph topologies

Author: kickthemoon0817
License: MIT
"""

from .core import Graph, Node, Input, Output, AttributeContainer
from .exceptions import OALError, ConnectionError, NodeError, AttributeError as OALAttributeError
from .extension import OgnWrapperExtension

__version__ = "0.1.0"
__author__ = "kickthemoon0817"

__all__ = [
    "Graph",
    "Node",
    "Input",
    "Output",
    "AttributeContainer",
    "OALError",
    "ConnectionError",
    "NodeError",
    "OALAttributeError",
    "OgnWrapperExtension"
]

# Extension entry point for Omniverse Kit
def get_extension():
    """Entry point for Omniverse Kit extension system."""
    return OgnWrapperExtension()
