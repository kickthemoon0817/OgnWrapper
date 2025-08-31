"""
Core functionality tests for the OmniGraph Abstraction Layer (OAL).

This module contains unit tests for the core classes: Graph, Node, Input, Output, and AttributeContainer.
"""

import unittest
from unittest.mock import Mock, patch
import sys
import os

# Add the parent directory to the path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import Graph, Node, Input, Output, AttributeContainer
from exceptions import OALError, ConnectionError, NodeError, AttributeError as OALAttributeError


class TestGraph(unittest.TestCase):
    """Test cases for the Graph class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.graph = Graph("/World/TestGraph", "execution")
    
    def test_graph_initialization(self):
        """Test graph initialization with correct parameters."""
        self.assertEqual(self.graph.path, "/World/TestGraph")
        self.assertEqual(self.graph.evaluator_name, "execution")
        self.assertEqual(len(self.graph.nodes), 0)
    
    def test_add_node(self):
        """Test adding nodes to the graph."""
        node = self.graph.add_node("test_node", "omni.graph.action.OnTick")
        
        self.assertIsInstance(node, Node)
        self.assertEqual(node.name, "test_node")
        self.assertEqual(node.node_type, "omni.graph.action.OnTick")
        self.assertEqual(len(self.graph.nodes), 1)
        self.assertIn("test_node", self.graph.nodes)
    
    def test_add_duplicate_node(self):
        """Test that adding duplicate node names raises an error."""
        self.graph.add_node("duplicate", "omni.graph.action.OnTick")
        
        with self.assertRaises(NodeError):
            self.graph.add_node("duplicate", "omni.graph.ui_nodes.PrintText")
    
    def test_get_node(self):
        """Test retrieving nodes by name."""
        original_node = self.graph.add_node("test_node", "omni.graph.action.OnTick")
        retrieved_node = self.graph.get_node("test_node")
        
        self.assertEqual(original_node, retrieved_node)
    
    def test_get_nonexistent_node(self):
        """Test that getting a non-existent node raises an error."""
        with self.assertRaises(NodeError):
            self.graph.get_node("nonexistent")
    
    def test_remove_node(self):
        """Test removing nodes from the graph."""
        self.graph.add_node("to_remove", "omni.graph.action.OnTick")
        self.assertEqual(len(self.graph.nodes), 1)
        
        self.graph.remove_node("to_remove")
        self.assertEqual(len(self.graph.nodes), 0)
    
    def test_remove_nonexistent_node(self):
        """Test that removing a non-existent node raises an error."""
        with self.assertRaises(NodeError):
            self.graph.remove_node("nonexistent")
    
    def test_connect_simple(self):
        """Test simple connection between two nodes."""
        node1 = self.graph.add_node("node1", "omni.graph.action.OnTick")
        node2 = self.graph.add_node("node2", "omni.graph.ui_nodes.PrintText")
        
        # This should not raise an exception
        result = self.graph.connect(node1.outputs.tick, node2.inputs.execIn)
        self.assertEqual(result, self.graph)  # Should return self for chaining
    
    def test_connect_chain(self):
        """Test chain connections."""
        node1 = self.graph.add_node("node1", "omni.graph.action.OnTick")
        node2 = self.graph.add_node("node2", "omni.graph.nodes.Counter")
        node3 = self.graph.add_node("node3", "omni.graph.ui_nodes.PrintText")
        
        # Chain connection
        result = self.graph.connect(
            node1.outputs.tick, node2.inputs.execIn,
            node2.outputs.value, node3.inputs.text
        )
        self.assertEqual(result, self.graph)
    
    def test_connect_tuples(self):
        """Test tuple-based connections."""
        node1 = self.graph.add_node("node1", "omni.graph.action.OnTick")
        node2 = self.graph.add_node("node2", "omni.graph.ui_nodes.PrintText")
        node3 = self.graph.add_node("node3", "omni.graph.ui_nodes.PrintText")
        
        # Tuple connections
        result = self.graph.connect(
            (node1.outputs.tick, node2.inputs.execIn),
            (node1.outputs.tick, node3.inputs.execIn)
        )
        self.assertEqual(result, self.graph)
    
    def test_connect_invalid_arguments(self):
        """Test that invalid connection arguments raise errors."""
        node1 = self.graph.add_node("node1", "omni.graph.action.OnTick")
        
        # Odd number of arguments
        with self.assertRaises(ConnectionError):
            self.graph.connect(node1.outputs.tick)
        
        # Invalid types
        with self.assertRaises(ConnectionError):
            self.graph.connect("invalid", "also_invalid")


class TestNode(unittest.TestCase):
    """Test cases for the Node class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.graph = Graph("/World/TestGraph")
        self.node = Node("test_node", "omni.graph.action.OnTick", self.graph)
    
    def test_node_initialization(self):
        """Test node initialization."""
        self.assertEqual(self.node.name, "test_node")
        self.assertEqual(self.node.node_type, "omni.graph.action.OnTick")
        self.assertEqual(self.node.graph, self.graph)
        self.assertIsInstance(self.node.inputs, AttributeContainer)
        self.assertIsInstance(self.node.outputs, AttributeContainer)
    
    def test_node_repr(self):
        """Test node string representation."""
        expected = "Node(name='test_node', type='omni.graph.action.OnTick')"
        self.assertEqual(repr(self.node), expected)


class TestAttributes(unittest.TestCase):
    """Test cases for Input and Output attributes."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.graph = Graph("/World/TestGraph")
        self.node = Node("test_node", "omni.graph.action.OnTick", self.graph)
        self.input_attr = Input("test_input", self.node)
        self.output_attr = Output("test_output", self.node)
    
    def test_input_initialization(self):
        """Test input attribute initialization."""
        self.assertEqual(self.input_attr.name, "test_input")
        self.assertEqual(self.input_attr.node, self.node)
        self.assertIsNone(self.input_attr.value)
        self.assertIsNone(self.input_attr.connection)
        self.assertFalse(self.input_attr.is_connected)
    
    def test_output_initialization(self):
        """Test output attribute initialization."""
        self.assertEqual(self.output_attr.name, "test_output")
        self.assertEqual(self.output_attr.node, self.node)
    
    def test_full_path(self):
        """Test full path generation for attributes."""
        expected_input_path = "test_node.inputs:test_input"
        expected_output_path = "test_node.outputs:test_output"
        
        self.assertEqual(self.input_attr.full_path, expected_input_path)
        self.assertEqual(self.output_attr.full_path, expected_output_path)
    
    def test_input_connect(self):
        """Test connecting an input to an output."""
        result = self.input_attr.connect(self.output_attr)
        
        self.assertEqual(self.input_attr.connection, self.output_attr)
        self.assertTrue(self.input_attr.is_connected)
        self.assertEqual(result, self.input_attr)  # Should return self for chaining
    
    def test_input_connect_invalid(self):
        """Test that connecting to invalid types raises an error."""
        with self.assertRaises(ConnectionError):
            self.input_attr.connect("invalid_output")
    
    def test_input_disconnect(self):
        """Test disconnecting an input."""
        self.input_attr.connect(self.output_attr)
        self.assertTrue(self.input_attr.is_connected)
        
        result = self.input_attr.disconnect()
        self.assertIsNone(self.input_attr.connection)
        self.assertFalse(self.input_attr.is_connected)
        self.assertEqual(result, self.input_attr)  # Should return self for chaining
    
    def test_input_value_cleared_on_connect(self):
        """Test that input value is cleared when connecting."""
        self.input_attr.value = "test_value"
        self.input_attr.connect(self.output_attr)
        
        self.assertIsNone(self.input_attr.value)


class TestAttributeContainer(unittest.TestCase):
    """Test cases for the AttributeContainer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.graph = Graph("/World/TestGraph")
        self.node = Node("test_node", "omni.graph.action.OnTick", self.graph)
    
    def test_dynamic_attribute_access(self):
        """Test dynamic attribute access via dot notation."""
        # Access should create attributes on demand
        input_attr = self.node.inputs.test_input
        output_attr = self.node.outputs.test_output
        
        self.assertIsInstance(input_attr, Input)
        self.assertIsInstance(output_attr, Output)
        self.assertEqual(input_attr.name, "test_input")
        self.assertEqual(output_attr.name, "test_output")
    
    def test_attribute_persistence(self):
        """Test that attributes are persistent across accesses."""
        attr1 = self.node.inputs.test_input
        attr2 = self.node.inputs.test_input
        
        self.assertEqual(attr1, attr2)  # Should be the same object
    
    def test_container_iteration(self):
        """Test iterating over attribute containers."""
        # Access some attributes to create them
        self.node.inputs.input1
        self.node.inputs.input2
        self.node.outputs.output1
        
        input_names = [attr.name for attr in self.node.inputs]
        output_names = [attr.name for attr in self.node.outputs]
        
        self.assertIn("input1", input_names)
        self.assertIn("input2", input_names)
        self.assertIn("output1", output_names)
    
    def test_container_contains(self):
        """Test the 'in' operator for attribute containers."""
        self.node.inputs.test_input  # Create the attribute
        
        self.assertIn("test_input", self.node.inputs)
        self.assertNotIn("nonexistent", self.node.inputs)


if __name__ == "__main__":
    unittest.main()
