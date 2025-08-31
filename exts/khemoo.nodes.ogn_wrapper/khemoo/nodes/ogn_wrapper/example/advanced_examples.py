"""
Advanced examples demonstrating complex OmniGraph patterns using the OAL framework.

These examples show sophisticated usage patterns including mathematical operations,
data processing pipelines, and complex node interconnections.
"""

import logging
from typing import List, Tuple
from ..core import Graph
from ..exceptions import OALError

logger = logging.getLogger(__name__)


def create_complex_graph(graph_path: str = "/World/ComplexGraph") -> Graph:
    """
    Create a complex graph with multiple mathematical operations and data flow.
    
    This example demonstrates:
    - Multiple node types and connections
    - Mathematical operations (add, multiply, divide)
    - Data flow through multiple stages
    - Enhanced connect method with complex patterns
    
    Graph structure:
    OnTick -> Counter -> [Multiply by 2] -> [Add 10] -> [Divide by 3] -> Print
                    \-> [Multiply by 5] -> Print
    
    Args:
        graph_path: USD path where the graph will be created
        
    Returns:
        Graph: The created and executed graph
    """
    try:
        logger.info(f"Creating complex mathematical graph at {graph_path}")
        
        # Create graph
        graph = Graph(path=graph_path, evaluator_name="execution")
        
        # Add nodes
        tick = graph.add_node("tick", "omni.graph.action.OnTick")
        counter = graph.add_node("counter", "omni.graph.nodes.Counter")
        
        # Mathematical operation nodes
        multiply_2 = graph.add_node("multiply_2", "omni.graph.nodes.Multiply")
        add_10 = graph.add_node("add_10", "omni.graph.nodes.Add")
        divide_3 = graph.add_node("divide_3", "omni.graph.nodes.Divide")
        multiply_5 = graph.add_node("multiply_5", "omni.graph.nodes.Multiply")
        
        # Output nodes
        print_main = graph.add_node("print_main", "omni.graph.ui_nodes.PrintText")
        print_alt = graph.add_node("print_alt", "omni.graph.ui_nodes.PrintText")
        
        # Configure mathematical operations
        multiply_2.inputs.b.value = 2.0
        add_10.inputs.b.value = 10.0
        divide_3.inputs.b.value = 3.0
        multiply_5.inputs.b.value = 5.0
        
        # Configure counter
        counter.inputs.step.value = 1
        counter.inputs.resetValue.value = 0
        
        # Create complex connections using enhanced connect method
        # Main pipeline: tick -> counter -> multiply_2 -> add_10 -> divide_3 -> print_main
        graph.connect(
            tick.outputs.tick, counter.inputs.execIn,
            counter.outputs.value, multiply_2.inputs.a,
            multiply_2.outputs.product, add_10.inputs.a,
            add_10.outputs.sum, divide_3.inputs.a,
            divide_3.outputs.quotient, print_main.inputs.text,
            tick.outputs.tick, print_main.inputs.execIn
        )
        
        # Alternative pipeline: counter -> multiply_5 -> print_alt
        graph.connect(
            counter.outputs.value, multiply_5.inputs.a,
            multiply_5.outputs.product, print_alt.inputs.text,
            tick.outputs.tick, print_alt.inputs.execIn
        )
        
        # Execute the graph
        graph.execute()
        
        logger.info("Complex graph created successfully")
        return graph
        
    except Exception as e:
        logger.error(f"Failed to create complex graph: {e}")
        raise OALError(f"Complex graph creation failed: {e}")


def create_math_pipeline(graph_path: str = "/World/MathPipeline", 
                        operations: List[Tuple[str, float]] = None) -> Graph:
    """
    Create a configurable mathematical processing pipeline.
    
    This example demonstrates:
    - Dynamic graph construction based on parameters
    - Configurable operation chains
    - Programmatic node creation and connection
    
    Args:
        graph_path: USD path where the graph will be created
        operations: List of (operation, value) tuples. 
                   Operations: 'add', 'multiply', 'divide', 'subtract'
        
    Returns:
        Graph: The created and executed graph
    """
    if operations is None:
        operations = [('multiply', 2.0), ('add', 5.0), ('divide', 3.0)]
    
    try:
        logger.info(f"Creating math pipeline at {graph_path} with operations: {operations}")
        
        # Create graph
        graph = Graph(path=graph_path, evaluator_name="execution")
        
        # Add input nodes
        tick = graph.add_node("tick", "omni.graph.action.OnTick")
        constant = graph.add_node("input_value", "omni.graph.nodes.ConstantDouble")
        constant.inputs.value.value = 10.0  # Starting value
        
        # Create operation nodes dynamically
        previous_output = constant.outputs.value
        connections = []
        
        for i, (op_type, op_value) in enumerate(operations):
            node_name = f"{op_type}_{i}"
            
            if op_type == 'add':
                node = graph.add_node(node_name, "omni.graph.nodes.Add")
                node.inputs.b.value = op_value
                connections.extend([previous_output, node.inputs.a])
                previous_output = node.outputs.sum
                
            elif op_type == 'multiply':
                node = graph.add_node(node_name, "omni.graph.nodes.Multiply")
                node.inputs.b.value = op_value
                connections.extend([previous_output, node.inputs.a])
                previous_output = node.outputs.product
                
            elif op_type == 'divide':
                node = graph.add_node(node_name, "omni.graph.nodes.Divide")
                node.inputs.b.value = op_value
                connections.extend([previous_output, node.inputs.a])
                previous_output = node.outputs.quotient
                
            elif op_type == 'subtract':
                node = graph.add_node(node_name, "omni.graph.nodes.Subtract")
                node.inputs.b.value = op_value
                connections.extend([previous_output, node.inputs.a])
                previous_output = node.outputs.difference
        
        # Add output node
        print_result = graph.add_node("print_result", "omni.graph.ui_nodes.PrintText")
        connections.extend([previous_output, print_result.inputs.text])
        connections.extend([tick.outputs.tick, print_result.inputs.execIn])
        
        # Connect all nodes using the enhanced connect method
        graph.connect(*connections)
        
        # Execute the graph
        graph.execute()
        
        logger.info("Math pipeline created successfully")
        return graph
        
    except Exception as e:
        logger.error(f"Failed to create math pipeline: {e}")
        raise OALError(f"Math pipeline creation failed: {e}")


def create_conditional_graph(graph_path: str = "/World/ConditionalGraph") -> Graph:
    """
    Create a graph with conditional logic and branching.
    
    This example demonstrates:
    - Conditional nodes and branching
    - Boolean logic operations
    - Multiple execution paths
    
    Args:
        graph_path: USD path where the graph will be created
        
    Returns:
        Graph: The created and executed graph
    """
    try:
        logger.info(f"Creating conditional graph at {graph_path}")
        
        # Create graph
        graph = Graph(path=graph_path, evaluator_name="execution")
        
        # Add input nodes
        tick = graph.add_node("tick", "omni.graph.action.OnTick")
        counter = graph.add_node("counter", "omni.graph.nodes.Counter")
        
        # Add conditional logic
        modulo = graph.add_node("modulo", "omni.graph.nodes.Modulo")
        compare = graph.add_node("compare", "omni.graph.nodes.CompareInt")
        branch = graph.add_node("branch", "omni.graph.action.Branch")
        
        # Add output nodes
        print_even = graph.add_node("print_even", "omni.graph.ui_nodes.PrintText")
        print_odd = graph.add_node("print_odd", "omni.graph.ui_nodes.PrintText")
        
        # Configure nodes
        counter.inputs.step.value = 1
        modulo.inputs.b.value = 2  # Check if even/odd
        compare.inputs.b.value = 0  # Compare with 0
        print_even.inputs.text.value = "Even number!"
        print_odd.inputs.text.value = "Odd number!"
        
        # Create connections for conditional logic
        graph.connect(
            # Main flow
            tick.outputs.tick, counter.inputs.execIn,
            counter.outputs.value, modulo.inputs.a,
            modulo.outputs.remainder, compare.inputs.a,
            compare.outputs.result, branch.inputs.condition,
            
            # Branch execution
            tick.outputs.tick, branch.inputs.execIn,
            branch.outputs.execOutTrue, print_even.inputs.execIn,
            branch.outputs.execOutFalse, print_odd.inputs.execIn
        )
        
        # Execute the graph
        graph.execute()
        
        logger.info("Conditional graph created successfully")
        return graph
        
    except Exception as e:
        logger.error(f"Failed to create conditional graph: {e}")
        raise OALError(f"Conditional graph creation failed: {e}")


if __name__ == "__main__":
    """Run advanced examples when script is executed directly."""
    logging.basicConfig(level=logging.INFO)
    
    try:
        # Run advanced examples
        complex_graph = create_complex_graph()
        
        # Custom math pipeline
        custom_ops = [('multiply', 3.0), ('add', 7.0), ('divide', 2.0), ('subtract', 1.0)]
        math_pipeline = create_math_pipeline(operations=custom_ops)
        
        conditional_graph = create_conditional_graph()
        
        print("All advanced examples completed successfully!")
        
    except Exception as e:
        print(f"Advanced example execution failed: {e}")
        raise
