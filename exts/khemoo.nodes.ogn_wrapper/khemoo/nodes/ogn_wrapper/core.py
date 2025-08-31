"""
Core classes for the OmniGraph Abstraction Layer (OAL).

This module implements the main object model for the OAL framework, providing
object-oriented representations of OmniGraph components.
"""

from typing import Dict, List, Tuple, Any, Optional, Union
import logging
from .exceptions import OALError, ConnectionError, NodeError, AttributeError as OALAttributeError

try:
    import omni.graph.core as og
    from pxr import Usd
    OMNIVERSE_AVAILABLE = True
except ImportError:
    OMNIVERSE_AVAILABLE = False
    logging.warning("Omniverse modules not available. OAL will run in mock mode.")


class AttributeContainer:
    """Container for node attributes with dynamic access via dot notation."""
    
    def __init__(self, node: 'Node', attribute_type: str):
        self._node = node
        self._attribute_type = attribute_type  # 'inputs' or 'outputs'
        self._attributes: Dict[str, Union['Input', 'Output']] = {}
    
    def __getattr__(self, name: str) -> Union['Input', 'Output']:
        """Dynamic attribute access using dot notation."""
        if name.startswith('_'):
            raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")
        
        if name not in self._attributes:
            # Create attribute on-demand
            if self._attribute_type == 'inputs':
                self._attributes[name] = Input(name, self._node)
            else:
                self._attributes[name] = Output(name, self._node)
        
        return self._attributes[name]
    
    def __setattr__(self, name: str, value: Any):
        if name.startswith('_'):
            super().__setattr__(name, value)
        else:
            attr = getattr(self, name)
            if hasattr(attr, 'value'):
                attr.value = value
            else:
                raise OALAttributeError(f"Cannot set value on output attribute '{name}'")
    
    def __contains__(self, name: str) -> bool:
        return name in self._attributes
    
    def __iter__(self):
        return iter(self._attributes.values())
    
    def items(self):
        return self._attributes.items()
    
    def keys(self):
        return self._attributes.keys()
    
    def values(self):
        return self._attributes.values()


class Attribute:
    """Base class for node attributes (inputs and outputs)."""
    
    def __init__(self, name: str, node: 'Node'):
        self.name = name
        self.node = node
    
    @property
    def full_path(self) -> str:
        """Generate the full attribute path for og.Controller commands."""
        return f"{self.node.name}.{self.__class__.__name__.lower()}s:{self.name}"


class Input(Attribute):
    """Represents an input attribute on a node."""
    
    def __init__(self, name: str, node: 'Node'):
        super().__init__(name, node)
        self.value: Any = None
        self.connection: Optional['Output'] = None
    
    def connect(self, source: 'Output') -> 'Input':
        """Connect this input to an output from another node."""
        if not isinstance(source, Output):
            raise ConnectionError(
                f"Can only connect to Output objects, got {type(source).__name__}",
                source_node=str(source) if hasattr(source, 'node') else None,
                target_node=self.node.name
            )
        
        self.connection = source
        # Clear any static value when connecting
        self.value = None
        return self
    
    def disconnect(self) -> 'Input':
        """Disconnect this input from any connected output."""
        self.connection = None
        return self
    
    @property
    def is_connected(self) -> bool:
        """Check if this input is connected to an output."""
        return self.connection is not None


class Output(Attribute):
    """Represents an output attribute on a node."""
    
    def __init__(self, name: str, node: 'Node'):
        super().__init__(name, node)


class Node:
    """Represents a single OmniGraph node."""
    
    def __init__(self, name: str, node_type: str, graph: 'Graph'):
        self.name = name
        self.node_type = node_type
        self.graph = graph
        self.inputs = AttributeContainer(self, 'inputs')
        self.outputs = AttributeContainer(self, 'outputs')
    
    def __repr__(self) -> str:
        return f"Node(name='{self.name}', type='{self.node_type}')"


class Graph:
    """Top-level container for an OmniGraph definition."""
    
    def __init__(self, path: str, evaluator_name: str = "execution"):
        self.path = path
        self.evaluator_name = evaluator_name
        self.nodes: Dict[str, Node] = {}
        self._logger = logging.getLogger(f"{__name__}.Graph")
    
    def add_node(self, name: str, node_type: str) -> Node:
        """Create and register a new node in the graph."""
        if name in self.nodes:
            raise NodeError(f"Node with name '{name}' already exists in graph", node_name=name)
        
        node = Node(name, node_type, self)
        self.nodes[name] = node
        self._logger.debug(f"Added node '{name}' of type '{node_type}'")
        return node
    
    def get_node(self, name: str) -> Node:
        """Get a node by name."""
        if name not in self.nodes:
            raise NodeError(f"Node '{name}' not found in graph", node_name=name)
        return self.nodes[name]
    
    def remove_node(self, name: str) -> None:
        """Remove a node from the graph."""
        if name not in self.nodes:
            raise NodeError(f"Node '{name}' not found in graph", node_name=name)
        
        # Disconnect all connections involving this node
        node = self.nodes[name]
        for other_node in self.nodes.values():
            if other_node == node:
                continue
            for input_attr in other_node.inputs.values():
                if input_attr.connection and input_attr.connection.node == node:
                    input_attr.disconnect()
        
        del self.nodes[name]
        self._logger.debug(f"Removed node '{name}'")

    def connect(self, *connections) -> 'Graph':
        """
        Enhanced connect method that can handle multiple node connections in a single call.

        This method provides comprehensive connection capabilities with debugging support.
        It can connect multiple outputs to inputs in various patterns:

        Usage patterns:
        1. Simple connection: graph.connect(node1.outputs.out, node2.inputs.in)
        2. Chain connection: graph.connect(node1.outputs.out, node2.inputs.in, node2.outputs.out, node3.inputs.in)
        3. Multiple separate connections: graph.connect((node1.outputs.out, node2.inputs.in), (node3.outputs.out, node4.inputs.in))

        Args:
            *connections: Variable arguments that can be:
                - Alternating Output and Input objects for chaining
                - Tuples of (Output, Input) pairs for explicit connections
                - Mixed patterns

        Returns:
            Graph: Self for method chaining

        Raises:
            ConnectionError: If connection patterns are invalid or incompatible
        """
        if not connections:
            return self

        connection_pairs = []

        # Parse connection arguments
        if len(connections) == 2 and isinstance(connections[0], (Output, tuple)) and isinstance(connections[1], (Input, tuple)):
            # Handle tuple pairs or simple output->input
            if isinstance(connections[0], tuple) and isinstance(connections[1], tuple):
                connection_pairs.extend(zip(connections[0], connections[1]))
            else:
                connection_pairs.append((connections[0], connections[1]))

        elif all(isinstance(conn, tuple) and len(conn) == 2 for conn in connections):
            # All arguments are (output, input) tuples
            connection_pairs.extend(connections)

        else:
            # Parse alternating output, input, output, input... pattern
            if len(connections) % 2 != 0:
                raise ConnectionError("Odd number of arguments provided. Expected alternating Output, Input pairs.")

            for i in range(0, len(connections), 2):
                output = connections[i]
                input_attr = connections[i + 1]

                if not isinstance(output, Output):
                    raise ConnectionError(f"Expected Output at position {i}, got {type(output).__name__}")
                if not isinstance(input_attr, Input):
                    raise ConnectionError(f"Expected Input at position {i+1}, got {type(input_attr).__name__}")

                connection_pairs.append((output, input_attr))

        # Execute connections with debugging
        successful_connections = []
        failed_connections = []

        for output, input_attr in connection_pairs:
            try:
                # Validate connection
                if not isinstance(output, Output):
                    raise ConnectionError(f"Source must be an Output, got {type(output).__name__}")
                if not isinstance(input_attr, Input):
                    raise ConnectionError(f"Target must be an Input, got {type(input_attr).__name__}")

                # Check if nodes belong to this graph
                if output.node.graph != self:
                    raise ConnectionError(f"Source node '{output.node.name}' does not belong to this graph")
                if input_attr.node.graph != self:
                    raise ConnectionError(f"Target node '{input_attr.node.name}' does not belong to this graph")

                # Perform connection
                input_attr.connect(output)
                successful_connections.append((output, input_attr))

                self._logger.debug(f"Connected {output.node.name}.{output.name} -> {input_attr.node.name}.{input_attr.name}")

            except Exception as e:
                failed_connections.append((output, input_attr, str(e)))
                self._logger.error(f"Failed to connect {output.node.name}.{output.name} -> {input_attr.node.name}.{input_attr.name}: {e}")

        # Report results
        if failed_connections:
            error_details = []
            for output, input_attr, error in failed_connections:
                error_details.append(f"{output.node.name}.{output.name} -> {input_attr.node.name}.{input_attr.name}: {error}")

            raise ConnectionError(
                f"Failed to establish {len(failed_connections)} connection(s):\n" + "\n".join(error_details)
            )

        self._logger.info(f"Successfully established {len(successful_connections)} connection(s)")
        return self

    def compile(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Compile the object model into og.Controller.edit() command dictionaries.

        This is the core method of the Generative Engine that translates the high-level
        object model into the low-level imperative commands required by OmniGraph.

        Returns:
            Tuple[Dict, Dict]: (graph_description, edit_commands) for og.Controller.edit()

        Raises:
            CompilationError: If the graph cannot be compiled
        """
        from .exceptions import CompilationError

        try:
            # Graph description dictionary
            graph_desc = {
                "graph_path": self.path,
                "evaluator_name": self.evaluator_name
            }

            if not OMNIVERSE_AVAILABLE:
                self._logger.warning("Omniverse not available - returning mock compilation")
                return graph_desc, {}

            keys = og.Controller.Keys
            edit_commands = {}

            # 1. Node Serialization - CREATE_NODES
            if self.nodes:
                create_nodes = []
                for node in self.nodes.values():
                    create_nodes.append((node.name, node.node_type))
                edit_commands[keys.CREATE_NODES] = create_nodes
                self._logger.debug(f"Compiled {len(create_nodes)} nodes for creation")

            # 2. Value Serialization - SET_VALUES
            set_values = []
            for node in self.nodes.values():
                for input_attr in node.inputs.values():
                    if input_attr.value is not None and not input_attr.is_connected:
                        set_values.append((input_attr.full_path, input_attr.value))

            if set_values:
                edit_commands[keys.SET_VALUES] = set_values
                self._logger.debug(f"Compiled {len(set_values)} value assignments")

            # 3. Connection Serialization - CONNECT
            connections = []
            for node in self.nodes.values():
                for input_attr in node.inputs.values():
                    if input_attr.is_connected:
                        source_path = input_attr.connection.full_path
                        target_path = input_attr.full_path
                        connections.append((source_path, target_path))

            if connections:
                edit_commands[keys.CONNECT] = connections
                self._logger.debug(f"Compiled {len(connections)} connections")

            self._logger.info(f"Successfully compiled graph '{self.path}' with {len(self.nodes)} nodes")
            return graph_desc, edit_commands

        except Exception as e:
            raise CompilationError(f"Failed to compile graph: {e}", graph_path=self.path)

    def execute(self, **kwargs) -> Tuple[Any, List[Any], Any, Any]:
        """
        Compile and execute the graph using og.Controller.edit().

        This convenience method compiles the object model and immediately applies
        it to the Omniverse stage.

        Args:
            **kwargs: Additional arguments passed to og.Controller.edit()
                     (e.g., undoable=True, update_usd=True)

        Returns:
            Tuple: Result from og.Controller.edit() call

        Raises:
            CompilationError: If compilation fails
            OALError: If execution fails
        """
        if not OMNIVERSE_AVAILABLE:
            self._logger.warning("Omniverse not available - cannot execute graph")
            raise OALError("Omniverse modules not available. Cannot execute graph.")

        graph_desc, edit_commands = self.compile()

        try:
            result = og.Controller.edit(graph_desc, edit_commands, **kwargs)
            self._logger.info(f"Successfully executed graph '{self.path}'")
            return result
        except Exception as e:
            raise OALError(f"Failed to execute graph: {e}")

    @staticmethod
    def from_prim(prim: 'Usd.Prim') -> 'Graph':
        """
        Parse an existing OmniGraph prim and create a Graph object.

        This is the primary entry point for the Parsing Engine that reconstructs
        the object model from an existing USD prim.

        Args:
            prim: USD prim representing an OmniGraph

        Returns:
            Graph: Populated Graph object representing the prim's structure

        Raises:
            ParseError: If the prim cannot be parsed
        """
        from .exceptions import ParseError

        if not OMNIVERSE_AVAILABLE:
            raise ParseError("Omniverse modules not available. Cannot parse prim.")

        try:
            # This is a placeholder for the full parsing implementation
            # The complete implementation would inspect the prim hierarchy,
            # identify child node prims, extract their types and connections
            graph_path = str(prim.GetPath())

            # Extract evaluator name from prim attributes if available
            evaluator_name = "execution"  # Default
            if prim.HasAttribute("evaluator_name"):
                evaluator_name = prim.GetAttribute("evaluator_name").Get()

            graph = Graph(graph_path, evaluator_name)

            # TODO: Implement full parsing logic
            # - Iterate through child prims
            # - Create Node objects for each child
            # - Parse connections from attribute metadata
            # - Reconstruct the complete object model

            return graph

        except Exception as e:
            raise ParseError(f"Failed to parse prim: {e}", prim_path=str(prim.GetPath()))

    def __repr__(self) -> str:
        return f"Graph(path='{self.path}', nodes={len(self.nodes)}, evaluator='{self.evaluator_name}')"
