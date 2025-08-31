#!/usr/bin/env python3
"""
Comprehensive demonstration of the OmniGraph Abstraction Layer (OAL) framework.

This script showcases all the key features of the OAL framework including:
- Object-oriented graph construction
- Enhanced connect method with multiple patterns
- Error handling and debugging
- Complex graph topologies
- Integration with Omniverse and IsaacSim

Run this script in Omniverse Kit or IsaacSim to see the OAL framework in action.
"""

import logging
import sys
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def main():
    """Main demonstration function."""
    logger.info("=" * 60)
    logger.info("OmniGraph Abstraction Layer (OAL) Framework Demo")
    logger.info("=" * 60)
    
    try:
        # Import the OAL framework
        from khemoo.nodes.ogn_wrapper import Graph, OALError, ConnectionError
        from khemoo.nodes.ogn_wrapper.example import (
            create_hello_world_graph,
            create_counter_graph,
            create_complex_graph,
            demonstrate_connection_patterns
        )
        
        logger.info("✅ OAL Framework imported successfully")
        
        # Demonstration 1: Basic Hello World Graph
        logger.info("\n" + "=" * 40)
        logger.info("Demo 1: Hello World Graph")
        logger.info("=" * 40)
        
        hello_graph = create_hello_world_graph("/World/Demo1_HelloWorld")
        logger.info(f"Created: {hello_graph}")
        
        # Demonstration 2: Enhanced Connect Method
        logger.info("\n" + "=" * 40)
        logger.info("Demo 2: Enhanced Connect Method")
        logger.info("=" * 40)
        
        # Create a graph to demonstrate the enhanced connect method
        demo_graph = Graph("/World/Demo2_EnhancedConnect")
        
        # Add nodes
        tick = demo_graph.add_node("tick", "omni.graph.action.OnTick")
        counter1 = demo_graph.add_node("counter1", "omni.graph.nodes.Counter")
        counter2 = demo_graph.add_node("counter2", "omni.graph.nodes.Counter")
        multiply = demo_graph.add_node("multiply", "omni.graph.nodes.Multiply")
        print1 = demo_graph.add_node("print1", "omni.graph.ui_nodes.PrintText")
        print2 = demo_graph.add_node("print2", "omni.graph.ui_nodes.PrintText")
        
        # Configure nodes
        counter1.inputs.step.value = 1
        counter2.inputs.step.value = 2
        multiply.inputs.b.value = 10.0
        print1.inputs.text.value = "Counter 1 result"
        print2.inputs.text.value = "Multiplied result"
        
        logger.info("Demonstrating multiple connection patterns...")
        
        # Pattern 1: Chain connections
        demo_graph.connect(
            tick.outputs.tick, counter1.inputs.execIn,
            counter1.outputs.value, multiply.inputs.a,
            multiply.outputs.product, print2.inputs.text
        )
        
        # Pattern 2: Tuple connections
        demo_graph.connect(
            (tick.outputs.tick, counter2.inputs.execIn),
            (tick.outputs.tick, print1.inputs.execIn),
            (tick.outputs.tick, print2.inputs.execIn)
        )
        
        # Pattern 3: Simple connections
        demo_graph.connect(counter2.outputs.value, print1.inputs.text)
        
        logger.info("✅ All connection patterns demonstrated successfully")
        
        # Execute the demo graph
        demo_graph.execute()
        logger.info(f"✅ Demo graph executed: {demo_graph}")
        
        # Demonstration 3: Complex Graph
        logger.info("\n" + "=" * 40)
        logger.info("Demo 3: Complex Mathematical Graph")
        logger.info("=" * 40)
        
        complex_graph = create_complex_graph("/World/Demo3_ComplexGraph")
        logger.info(f"✅ Complex graph created: {complex_graph}")
        
        # Demonstration 4: Connection Patterns
        logger.info("\n" + "=" * 40)
        logger.info("Demo 4: Connection Pattern Showcase")
        logger.info("=" * 40)
        
        pattern_graph = demonstrate_connection_patterns("/World/Demo4_ConnectionPatterns")
        logger.info(f"✅ Connection patterns demonstrated: {pattern_graph}")
        
        # Demonstration 5: Error Handling
        logger.info("\n" + "=" * 40)
        logger.info("Demo 5: Error Handling and Debugging")
        logger.info("=" * 40)
        
        demonstrate_error_handling()
        
        # Final Summary
        logger.info("\n" + "=" * 60)
        logger.info("🎉 OAL Framework Demo Completed Successfully!")
        logger.info("=" * 60)
        logger.info("Key Features Demonstrated:")
        logger.info("✅ Object-oriented graph construction")
        logger.info("✅ Enhanced connect method with multiple patterns")
        logger.info("✅ Type-safe attribute access")
        logger.info("✅ Comprehensive error handling")
        logger.info("✅ Complex graph topologies")
        logger.info("✅ Debugging and validation")
        logger.info("=" * 60)
        
        return True
        
    except ImportError as e:
        logger.error(f"❌ Failed to import OAL framework: {e}")
        logger.error("Make sure the extension is properly installed and enabled")
        return False
        
    except Exception as e:
        logger.error(f"❌ Demo failed with error: {e}")
        logger.exception("Full traceback:")
        return False


def demonstrate_error_handling():
    """Demonstrate the error handling capabilities of the OAL framework."""
    from khemoo.nodes.ogn_wrapper import Graph, ConnectionError, NodeError
    
    logger.info("Testing error handling capabilities...")
    
    try:
        # Create test graph
        test_graph = Graph("/World/ErrorTestGraph")
        
        # Test 1: Duplicate node names
        try:
            node1 = test_graph.add_node("duplicate", "omni.graph.action.OnTick")
            node2 = test_graph.add_node("duplicate", "omni.graph.ui_nodes.PrintText")
        except NodeError as e:
            logger.info(f"✅ Caught expected NodeError: {e}")
        
        # Test 2: Invalid connection arguments
        try:
            valid_node = test_graph.add_node("valid", "omni.graph.action.OnTick")
            test_graph.connect(valid_node.outputs.tick)  # Odd number of args
        except ConnectionError as e:
            logger.info(f"✅ Caught expected ConnectionError: {e}")
        
        # Test 3: Invalid connection types
        try:
            test_graph.connect("invalid_string", "another_invalid_string")
        except ConnectionError as e:
            logger.info(f"✅ Caught expected type error: {e}")
        
        logger.info("✅ Error handling demonstration completed")
        
    except Exception as e:
        logger.error(f"❌ Unexpected error in error handling demo: {e}")


def print_framework_info():
    """Print information about the OAL framework."""
    try:
        from khemoo.nodes.ogn_wrapper import __version__, __author__
        
        print("\n" + "=" * 60)
        print("OmniGraph Abstraction Layer (OAL) Framework")
        print("=" * 60)
        print(f"Version: {__version__}")
        print(f"Author: {__author__}")
        print("Description: A Pythonic abstraction framework for declarative")
        print("             OmniGraph authoring and parsing in NVIDIA Omniverse")
        print("=" * 60)
        
    except ImportError:
        print("OAL Framework not available")


if __name__ == "__main__":
    """Run the demonstration when script is executed directly."""
    print_framework_info()
    
    success = main()
    
    if success:
        print("\n🎉 All demonstrations completed successfully!")
        print("The OAL framework is ready for use in your Omniverse projects.")
    else:
        print("\n❌ Demo failed. Please check the logs for details.")
        sys.exit(1)
