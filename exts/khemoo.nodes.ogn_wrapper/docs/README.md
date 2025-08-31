# OmniGraph Abstraction Layer (OAL)

A Pythonic abstraction framework for declarative OmniGraph authoring and parsing in NVIDIA Omniverse and IsaacSim.

## Overview

The OmniGraph Abstraction Layer (OAL) provides a high-level, object-oriented interface for creating and managing OmniGraphs in NVIDIA Omniverse. It addresses the challenges of the low-level `og.Controller.edit()` API by offering:

- **Object-oriented representation** of graphs, nodes, and attributes
- **Declarative syntax** for graph construction
- **Type-safe connections** and attribute access
- **Enhanced debugging capabilities** with comprehensive error reporting
- **Comprehensive connect method** for complex graph topologies
- **Bidirectional parsing and generation** (parse existing graphs, generate new ones)

## Key Features

### 1. Intuitive API Design

Transform complex dictionary-based graph definitions into clean, readable Python code:

**Before (og.Controller.edit):**
```python
import omni.graph.core as og

keys = og.Controller.Keys
(graph_handle, list_of_nodes, _, _) = og.Controller.edit(
    {"graph_path": "/action_graph", "evaluator_name": "execution"},
    {
        keys.CREATE_NODES: [
            ("tick", "omni.graph.action.OnTick"),
            ("print", "omni.graph.ui_nodes.PrintText")
        ],
        keys.SET_VALUES: [
            ("print.inputs:text", "Hello World")
        ],
        keys.CONNECT: [
            ("tick.outputs:tick", "print.inputs:execIn")
        ],
    },
)
```

**After (OAL):**
```python
from khemoo.nodes.ogn_wrapper import Graph

# Create a graph object
graph = Graph(path="/action_graph", evaluator_name="execution")

# Add nodes in an object-oriented way
tick_node = graph.add_node("tick", "omni.graph.action.OnTick")
print_node = graph.add_node("print", "omni.graph.ui_nodes.PrintText")

# Set values on node attributes directly
print_node.inputs.text.value = "Hello World"

# Create connections using object references
print_node.inputs.execIn.connect(tick_node.outputs.tick)

# Compile and execute the graph definition
graph.execute()
```

### 2. Enhanced Connect Method

The OAL provides a powerful `connect()` method that can handle multiple connection patterns in a single call:

```python
# Simple connection
graph.connect(node1.outputs.out, node2.inputs.in)

# Chain connections
graph.connect(
    node1.outputs.out, node2.inputs.in,
    node2.outputs.out, node3.inputs.in,
    node3.outputs.out, node4.inputs.in
)

# Multiple separate connections using tuples
graph.connect(
    (node1.outputs.out, node2.inputs.in),
    (node3.outputs.out, node4.inputs.in),
    (node5.outputs.out, node6.inputs.in)
)
```

### 3. Comprehensive Error Handling and Debugging

The framework provides detailed error messages and debugging information:

```python
try:
    graph.connect(invalid_output, invalid_input)
except ConnectionError as e:
    print(f"Connection failed: {e}")
    print(f"Source node: {e.source_node}")
    print(f"Target node: {e.target_node}")
```

## Installation

### For Omniverse Kit Extensions

1. Clone this repository to your Omniverse extensions directory:
```bash
git clone https://github.com/kickthemoon0817/OgnWrapper.git
```

2. Enable the extension in Omniverse Kit:
   - Go to **Window > Extensions**
   - Search for "OmniGraph Abstraction Layer"
   - Enable the extension

### For IsaacSim

1. Add the extension path to your IsaacSim configuration
2. Import and use the OAL framework in your scripts:

```python
from khemoo.nodes.ogn_wrapper import Graph, Node
```

## Quick Start

### Basic Graph Creation

```python
from khemoo.nodes.ogn_wrapper import Graph

# Create a new graph
graph = Graph("/World/MyActionGraph")

# Add nodes
on_tick = graph.add_node("on_tick", "omni.graph.action.OnTick")
print_text = graph.add_node("print_text", "omni.graph.ui_nodes.PrintText")

# Configure node properties
print_text.inputs.text.value = "Hello from OAL!"

# Connect nodes
graph.connect(on_tick.outputs.tick, print_text.inputs.execIn)

# Execute the graph
graph.execute()
```

### Advanced Usage Examples

#### Complex Graph with Multiple Connections

```python
from khemoo.nodes.ogn_wrapper import Graph

# Create a more complex graph
graph = Graph("/World/ComplexGraph")

# Add multiple nodes
tick = graph.add_node("tick", "omni.graph.action.OnTick")
counter = graph.add_node("counter", "omni.graph.nodes.Counter")
multiply = graph.add_node("multiply", "omni.graph.nodes.Multiply")
print_result = graph.add_node("print_result", "omni.graph.ui_nodes.PrintText")

# Configure properties
multiply.inputs.b.value = 10.0

# Use the enhanced connect method for multiple connections
graph.connect(
    tick.outputs.tick, counter.inputs.execIn,
    counter.outputs.value, multiply.inputs.a,
    multiply.outputs.product, print_result.inputs.text,
    tick.outputs.tick, print_result.inputs.execIn
)

# Execute the graph
graph.execute()
```

#### Parsing Existing Graphs

```python
from khemoo.nodes.ogn_wrapper import Graph
from pxr import Usd

# Load an existing USD stage
stage = Usd.Stage.Open("path/to/your/stage.usd")
graph_prim = stage.GetPrimAtPath("/World/ExistingGraph")

# Parse the existing graph into OAL format
parsed_graph = Graph.from_prim(graph_prim)

# Now you can modify it programmatically
new_node = parsed_graph.add_node("new_node", "omni.graph.nodes.ConstantString")
new_node.inputs.value.value = "Added via OAL"

# Re-execute with modifications
parsed_graph.execute()
```

## API Reference

### Graph Class

The main container for an OmniGraph definition.

#### Constructor
```python
Graph(path: str, evaluator_name: str = "execution")
```

- `path`: USD path where the graph will be created
- `evaluator_name`: Graph evaluation engine ("execution" for Action Graphs, "push" for Push Graphs)

#### Methods

- `add_node(name: str, node_type: str) -> Node`: Create and register a new node
- `get_node(name: str) -> Node`: Retrieve a node by name
- `remove_node(name: str)`: Remove a node from the graph
- `connect(*connections) -> Graph`: Enhanced connection method with multiple patterns
- `compile() -> Tuple[Dict, Dict]`: Compile to og.Controller.edit() format
- `execute(**kwargs) -> Tuple`: Compile and execute the graph
- `from_prim(prim: Usd.Prim) -> Graph`: Parse existing graph from USD prim

### Node Class

Represents a single OmniGraph node.

#### Properties
- `name`: Node's script-level name
- `node_type`: Full OmniGraph node type string
- `inputs`: AttributeContainer for input attributes
- `outputs`: AttributeContainer for output attributes

### Attribute Classes

#### Input
- `value`: Static value for unconnected inputs
- `connect(source: Output) -> Input`: Connect to an output
- `disconnect() -> Input`: Disconnect from any output
- `is_connected`: Check if connected

#### Output
- `name`: Output attribute name
- `full_path`: Full attribute path for og.Controller commands

## Error Handling

The OAL framework provides comprehensive error handling with specific exception types:

- `OALError`: Base exception for all OAL-related errors
- `ConnectionError`: Issues with node connections
- `NodeError`: Issues with node operations
- `AttributeError`: Issues with attribute access
- `ParseError`: Issues parsing existing graphs
- `CompilationError`: Issues compiling to OmniGraph commands

## Best Practices

1. **Use descriptive node names**: Makes debugging easier
2. **Group related connections**: Use the enhanced connect method for logical groupings
3. **Handle exceptions**: Always wrap graph operations in try-catch blocks
4. **Validate before execution**: Check connections and values before calling execute()
5. **Use logging**: Enable debug logging for development

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

- GitHub Issues: [Report bugs and request features](https://github.com/kickthemoon0817/OgnWrapper/issues)
- Documentation: [Full API documentation](https://github.com/kickthemoon0817/OgnWrapper/wiki)
- Examples: See the `examples/` directory for more usage examples