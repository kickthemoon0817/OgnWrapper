"""
Basic examples demonstrating the OmniGraph Abstraction Layer (OAL) framework.

These examples show fundamental usage patterns for creating simple OmniGraphs
using the declarative OAL API.
"""

import logging
from ..core import Graph
from ..exceptions import OALError, ConnectionError, NodeError

logger = logging.getLogger(__name__)


def create_hello_world_graph(graph_path: str = "/World/HelloWorldGraph") -> Graph:
    """
    Create a simple "Hello World" graph that prints a message on every tick.
    
    This is the canonical example showing the basic OAL workflow:
    1. Create a graph
    2. Add nodes
    3. Set values
    4. Connect nodes
    5. Execute
    
    Args:
        graph_path: USD path where the graph will be created
        
    Returns:
        Graph: The created and executed graph
        
    Raises:
        OALError: If graph creation or execution fails
    """
    try:
        logger.info(f"Creating Hello World graph at {graph_path}")
        
        # 1. Create a graph object
        graph = Graph(path=graph_path, evaluator_name="execution")
        
        # 2. Add nodes in an object-oriented way
        tick_node = graph.add_node("tick", "omni.graph.action.OnTick")
        print_node = graph.add_node("print", "omni.graph.ui_nodes.PrintText")
        
        # 3. Set values on node attributes directly
        print_node.inputs.text.value = "Hello World from OAL!"
        
        # 4. Create connections using object references
        print_node.inputs.execIn.connect(tick_node.outputs.tick)
        
        # 5. Compile and execute the graph definition
        graph.execute()
        
        logger.info("Hello World graph created successfully")
        return graph
        
    except Exception as e:
        logger.error(f"Failed to create Hello World graph: {e}")
        raise OALError(f"Hello World graph creation failed: {e}")


def create_counter_graph(graph_path: str = "/World/CounterGraph", max_count: int = 10) -> Graph:
    """
    Create a counter graph that increments a value and prints it.
    
    This example demonstrates:
    - Multiple node types
    - Setting numeric values
    - Chain connections
    - Using the enhanced connect method
    
    Args:
        graph_path: USD path where the graph will be created
        max_count: Maximum count value before reset
        
    Returns:
        Graph: The created and executed graph
        
    Raises:
        OALError: If graph creation or execution fails
    """
    try:
        logger.info(f"Creating counter graph at {graph_path} with max count {max_count}")
        
        # Create graph
        graph = Graph(path=graph_path, evaluator_name="execution")
        
        # Add nodes
        tick_node = graph.add_node("tick", "omni.graph.action.OnTick")
        counter_node = graph.add_node("counter", "omni.graph.nodes.Counter")
        print_node = graph.add_node("print_counter", "omni.graph.ui_nodes.PrintText")
        
        # Configure counter
        counter_node.inputs.step.value = 1
        counter_node.inputs.resetValue.value = 0
        
        # Use enhanced connect method for chain connections
        graph.connect(
            tick_node.outputs.tick, counter_node.inputs.execIn,
            counter_node.outputs.value, print_node.inputs.text,
            tick_node.outputs.tick, print_node.inputs.execIn
        )
        
        # Execute the graph
        graph.execute()
        
        logger.info("Counter graph created successfully")
        return graph
        
    except Exception as e:
        logger.error(f"Failed to create counter graph: {e}")
        raise OALError(f"Counter graph creation failed: {e}")


def create_timer_graph(graph_path: str = "/World/TimerGraph", interval: float = 1.0) -> Graph:
    """
    Create a timer-based graph that triggers actions at regular intervals.
    
    This example demonstrates:
    - Timer nodes
    - Float value configuration
    - Conditional execution
    
    Args:
        graph_path: USD path where the graph will be created
        interval: Timer interval in seconds
        
    Returns:
        Graph: The created and executed graph
        
    Raises:
        OALError: If graph creation or execution fails
    """
    try:
        logger.info(f"Creating timer graph at {graph_path} with {interval}s interval")
        
        # Create graph
        graph = Graph(path=graph_path, evaluator_name="execution")
        
        # Add nodes
        timer_node = graph.add_node("timer", "omni.graph.action.OnTimer")
        print_node = graph.add_node("print_time", "omni.graph.ui_nodes.PrintText")
        
        # Configure timer
        timer_node.inputs.period.value = interval
        print_node.inputs.text.value = f"Timer triggered every {interval} seconds!"
        
        # Connect nodes
        graph.connect(timer_node.outputs.tick, print_node.inputs.execIn)
        
        # Execute the graph
        graph.execute()
        
        logger.info("Timer graph created successfully")
        return graph
        
    except Exception as e:
        logger.error(f"Failed to create timer graph: {e}")
        raise OALError(f"Timer graph creation failed: {e}")


def demonstrate_error_handling():
    """
    Demonstrate comprehensive error handling in the OAL framework.
    
    This example shows how to handle various error conditions:
    - Invalid node types
    - Connection errors
    - Missing attributes
    - Compilation errors
    """
    logger.info("Demonstrating error handling capabilities")
    
    try:
        # Create a graph for testing
        graph = Graph("/World/ErrorTestGraph")
        
        # Test 1: Invalid node type
        try:
            invalid_node = graph.add_node("invalid", "non.existent.NodeType")
        except NodeError as e:
            logger.info(f"Caught expected NodeError: {e}")
        
        # Test 2: Duplicate node names
        try:
            node1 = graph.add_node("duplicate", "omni.graph.action.OnTick")
            node2 = graph.add_node("duplicate", "omni.graph.ui_nodes.PrintText")
        except NodeError as e:
            logger.info(f"Caught expected duplicate name error: {e}")
        
        # Test 3: Connection errors
        try:
            valid_node = graph.add_node("valid", "omni.graph.action.OnTick")
            # Try to connect incompatible types (this would be caught at runtime)
            graph.connect("invalid_output", "invalid_input")
        except ConnectionError as e:
            logger.info(f"Caught expected ConnectionError: {e}")
        
        logger.info("Error handling demonstration completed")
        
    except Exception as e:
        logger.error(f"Unexpected error in error handling demo: {e}")


if __name__ == "__main__":
    """Run basic examples when script is executed directly."""
    logging.basicConfig(level=logging.INFO)
    
    try:
        # Run basic examples
        hello_graph = create_hello_world_graph()
        counter_graph = create_counter_graph()
        timer_graph = create_timer_graph()
        
        # Demonstrate error handling
        demonstrate_error_handling()
        
        print("All basic examples completed successfully!")
        
    except Exception as e:
        print(f"Example execution failed: {e}")
        raise
