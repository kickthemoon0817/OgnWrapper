"""
Exception classes for the OmniGraph Abstraction Layer (OAL).

This module defines custom exception types used throughout the OAL framework
to provide clear error messages and debugging information.
"""

class OALError(Exception):
    """Base exception class for all OAL-related errors."""
    pass


class ConnectionError(OALError):
    """Raised when there are issues with node connections."""
    
    def __init__(self, message: str, source_node: str = None, target_node: str = None):
        super().__init__(message)
        self.source_node = source_node
        self.target_node = target_node
        
    def __str__(self):
        base_msg = super().__str__()
        if self.source_node and self.target_node:
            return f"{base_msg} (Source: {self.source_node}, Target: {self.target_node})"
        return base_msg


class NodeError(OALError):
    """Raised when there are issues with node operations."""
    
    def __init__(self, message: str, node_name: str = None, node_type: str = None):
        super().__init__(message)
        self.node_name = node_name
        self.node_type = node_type
        
    def __str__(self):
        base_msg = super().__str__()
        if self.node_name:
            return f"{base_msg} (Node: {self.node_name})"
        return base_msg


class AttributeError(OALError):
    """Raised when there are issues with attribute access or operations."""
    
    def __init__(self, message: str, attribute_name: str = None, node_name: str = None):
        super().__init__(message)
        self.attribute_name = attribute_name
        self.node_name = node_name
        
    def __str__(self):
        base_msg = super().__str__()
        if self.node_name and self.attribute_name:
            return f"{base_msg} (Node: {self.node_name}, Attribute: {self.attribute_name})"
        return base_msg


class ParseError(OALError):
    """Raised when there are issues parsing existing OmniGraph prims."""
    
    def __init__(self, message: str, prim_path: str = None):
        super().__init__(message)
        self.prim_path = prim_path
        
    def __str__(self):
        base_msg = super().__str__()
        if self.prim_path:
            return f"{base_msg} (Prim: {self.prim_path})"
        return base_msg


class CompilationError(OALError):
    """Raised when there are issues compiling the object model to OmniGraph commands."""
    
    def __init__(self, message: str, graph_path: str = None):
        super().__init__(message)
        self.graph_path = graph_path
        
    def __str__(self):
        base_msg = super().__str__()
        if self.graph_path:
            return f"{base_msg} (Graph: {self.graph_path})"
        return base_msg
