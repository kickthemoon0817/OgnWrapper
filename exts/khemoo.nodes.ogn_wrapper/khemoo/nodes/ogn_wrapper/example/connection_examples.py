"""
Connection pattern examples demonstrating the enhanced connect method of the OAL framework.

These examples showcase the various ways to use the comprehensive connect method
that can handle multiple node connections in a single call with debugging capabilities.
"""

import logging
from ..core import Graph
from ..exceptions import OALError, ConnectionError

logger = logging.getLogger(__name__)


def demonstrate_connection_patterns(graph_path: str = "/World/ConnectionDemo") -> Graph:
    """
    Demonstrate all supported connection patterns using the enhanced connect method.
    
    This example shows:
    1. Simple connections: connect(output, input)
    2. Chain connections: connect(out1, in1, out2, in2, ...)
    3. Tuple connections: connect((out1, in1), (out2, in2), ...)
    4. Mixed patterns and error handling
    
    Args:
        graph_path: USD path where the graph will be created
        
    Returns:
        Graph: The created graph with various connection patterns
    """
    try:
        logger.info(f"Demonstrating connection patterns at {graph_path}")
        
        # Create graph with multiple nodes for connection testing
        graph = Graph(path=graph_path, evaluator_name="execution")
        
        # Create nodes for different connection patterns
        tick = graph.add_node("tick", "omni.graph.action.OnTick")
        
        # Pattern 1: Simple connections
        counter1 = graph.add_node("counter1", "omni.graph.nodes.Counter")
        print1 = graph.add_node("print1", "omni.graph.ui_nodes.PrintText")
        
        # Pattern 2: Chain connections
        counter2 = graph.add_node("counter2", "omni.graph.nodes.Counter")
        multiply = graph.add_node("multiply", "omni.graph.nodes.Multiply")
        add = graph.add_node("add", "omni.graph.nodes.Add")
        print2 = graph.add_node("print2", "omni.graph.ui_nodes.PrintText")
        
        # Pattern 3: Tuple connections
        counter3 = graph.add_node("counter3", "omni.graph.nodes.Counter")
        counter4 = graph.add_node("counter4", "omni.graph.nodes.Counter")
        print3 = graph.add_node("print3", "omni.graph.ui_nodes.PrintText")
        print4 = graph.add_node("print4", "omni.graph.ui_nodes.PrintText")
        
        # Configure nodes
        counter1.inputs.step.value = 1
        counter2.inputs.step.value = 2
        counter3.inputs.step.value = 3
        counter4.inputs.step.value = 4
        multiply.inputs.b.value = 10.0
        add.inputs.b.value = 5.0
        
        print1.inputs.text.value = "Pattern 1: Simple"
        print2.inputs.text.value = "Pattern 2: Chain"
        print3.inputs.text.value = "Pattern 3: Tuple A"
        print4.inputs.text.value = "Pattern 3: Tuple B"
        
        logger.info("Pattern 1: Simple connections")
        # Pattern 1: Simple connection (output, input)
        graph.connect(tick.outputs.tick, counter1.inputs.execIn)
        graph.connect(tick.outputs.tick, print1.inputs.execIn)
        
        logger.info("Pattern 2: Chain connections")
        # Pattern 2: Chain connections (out1, in1, out2, in2, out3, in3, ...)
        graph.connect(
            tick.outputs.tick, counter2.inputs.execIn,
            counter2.outputs.value, multiply.inputs.a,
            multiply.outputs.product, add.inputs.a,
            add.outputs.sum, print2.inputs.text,
            tick.outputs.tick, print2.inputs.execIn
        )
        
        logger.info("Pattern 3: Tuple connections")
        # Pattern 3: Tuple connections ((out1, in1), (out2, in2), ...)
        graph.connect(
            (tick.outputs.tick, counter3.inputs.execIn),
            (tick.outputs.tick, counter4.inputs.execIn),
            (tick.outputs.tick, print3.inputs.execIn),
            (tick.outputs.tick, print4.inputs.execIn)
        )
        
        logger.info("All connection patterns demonstrated successfully")
        return graph
        
    except Exception as e:
        logger.error(f"Failed to demonstrate connection patterns: {e}")
        raise OALError(f"Connection pattern demonstration failed: {e}")


def demonstrate_connection_debugging(graph_path: str = "/World/ConnectionDebugDemo") -> Graph:
    """
    Demonstrate the debugging capabilities of the enhanced connect method.
    
    This example shows:
    - Error detection and reporting
    - Connection validation
    - Detailed error messages with source/target information
    
    Args:
        graph_path: USD path where the graph will be created
        
    Returns:
        Graph: The created graph (if successful)
    """
    try:
        logger.info(f"Demonstrating connection debugging at {graph_path}")
        
        # Create graph
        graph = Graph(path=graph_path, evaluator_name="execution")
        
        # Add nodes
        tick = graph.add_node("tick", "omni.graph.action.OnTick")
        counter = graph.add_node("counter", "omni.graph.nodes.Counter")
        print_node = graph.add_node("print", "omni.graph.ui_nodes.PrintText")
        
        # Configure nodes
        counter.inputs.step.value = 1
        print_node.inputs.text.value = "Debug demo working!"
        
        logger.info("Testing valid connections...")
        # Valid connections - should work
        graph.connect(
            tick.outputs.tick, counter.inputs.execIn,
            counter.outputs.value, print_node.inputs.text,
            tick.outputs.tick, print_node.inputs.execIn
        )
        
        logger.info("Testing error conditions...")
        # Test error conditions (these will be caught and logged)
        
        # Test 1: Invalid connection types
        try:
            graph.connect("invalid_string", print_node.inputs.execIn)
        except ConnectionError as e:
            logger.info(f"Caught expected error - invalid type: {e}")
        
        # Test 2: Odd number of arguments in chain pattern
        try:
            graph.connect(
                tick.outputs.tick, counter.inputs.execIn,
                counter.outputs.value  # Missing target - odd number
            )
        except ConnectionError as e:
            logger.info(f"Caught expected error - odd arguments: {e}")
        
        # Test 3: Connection to already connected input (should work - overwrites)
        try:
            # This should work but will overwrite the previous connection
            graph.connect(tick.outputs.tick, print_node.inputs.execIn)
            logger.info("Connection overwrite successful")
        except Exception as e:
            logger.warning(f"Unexpected error in connection overwrite: {e}")
        
        logger.info("Connection debugging demonstration completed")
        return graph
        
    except Exception as e:
        logger.error(f"Failed to demonstrate connection debugging: {e}")
        raise OALError(f"Connection debugging demonstration failed: {e}")


def demonstrate_complex_topology(graph_path: str = "/World/ComplexTopology") -> Graph:
    """
    Demonstrate complex graph topologies using the enhanced connect method.
    
    This example creates a complex graph with:
    - Multiple input sources
    - Fan-out patterns (one output to multiple inputs)
    - Fan-in patterns (multiple outputs to one input via different paths)
    - Mixed connection patterns
    
    Args:
        graph_path: USD path where the graph will be created
        
    Returns:
        Graph: The created graph with complex topology
    """
    try:
        logger.info(f"Creating complex topology graph at {graph_path}")
        
        # Create graph
        graph = Graph(path=graph_path, evaluator_name="execution")
        
        # Create multiple input sources
        tick = graph.add_node("tick", "omni.graph.action.OnTick")
        timer = graph.add_node("timer", "omni.graph.action.OnTimer")
        
        # Create processing nodes
        counter1 = graph.add_node("counter1", "omni.graph.nodes.Counter")
        counter2 = graph.add_node("counter2", "omni.graph.nodes.Counter")
        
        # Create mathematical operations
        add_node = graph.add_node("add", "omni.graph.nodes.Add")
        multiply_node = graph.add_node("multiply", "omni.graph.nodes.Multiply")
        
        # Create multiple outputs
        print1 = graph.add_node("print1", "omni.graph.ui_nodes.PrintText")
        print2 = graph.add_node("print2", "omni.graph.ui_nodes.PrintText")
        print3 = graph.add_node("print3", "omni.graph.ui_nodes.PrintText")
        
        # Configure nodes
        timer.inputs.period.value = 2.0
        counter1.inputs.step.value = 1
        counter2.inputs.step.value = 2
        multiply_node.inputs.b.value = 3.0
        
        print1.inputs.text.value = "Counter 1 output"
        print2.inputs.text.value = "Counter 2 output"
        print3.inputs.text.value = "Combined result"
        
        # Create complex connections using multiple patterns
        
        # Fan-out: tick drives multiple counters
        graph.connect(
            (tick.outputs.tick, counter1.inputs.execIn),
            (tick.outputs.tick, counter2.inputs.execIn)
        )
        
        # Timer drives second counter as well
        graph.connect(timer.outputs.tick, counter2.inputs.execIn)
        
        # Mathematical operations: combine counter outputs
        graph.connect(
            counter1.outputs.value, add_node.inputs.a,
            counter2.outputs.value, add_node.inputs.b,
            add_node.outputs.sum, multiply_node.inputs.a
        )
        
        # Fan-out: results go to multiple print nodes
        graph.connect(
            counter1.outputs.value, print1.inputs.text,
            counter2.outputs.value, print2.inputs.text,
            multiply_node.outputs.product, print3.inputs.text
        )
        
        # Execution connections
        graph.connect(
            (tick.outputs.tick, print1.inputs.execIn),
            (tick.outputs.tick, print2.inputs.execIn),
            (tick.outputs.tick, print3.inputs.execIn)
        )
        
        logger.info("Complex topology graph created successfully")
        return graph
        
    except Exception as e:
        logger.error(f"Failed to create complex topology: {e}")
        raise OALError(f"Complex topology creation failed: {e}")


if __name__ == "__main__":
    """Run connection examples when script is executed directly."""
    logging.basicConfig(level=logging.INFO)
    
    try:
        # Demonstrate all connection patterns
        pattern_graph = demonstrate_connection_patterns()
        
        # Demonstrate debugging capabilities
        debug_graph = demonstrate_connection_debugging()
        
        # Demonstrate complex topology
        topology_graph = demonstrate_complex_topology()
        
        print("All connection examples completed successfully!")
        
    except Exception as e:
        print(f"Connection example execution failed: {e}")
        raise
