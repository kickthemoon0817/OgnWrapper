# Changelog

All notable changes to the OmniGraph Abstraction Layer (OAL) extension will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2024-08-31

### Added

#### Core Framework
- **Graph Class**: Main container for OmniGraph definitions with declarative API
- **Node Class**: Object-oriented representation of OmniGraph nodes
- **Attribute Classes**: Input and Output classes with type-safe connections
- **AttributeContainer**: Dynamic attribute access via dot notation
- **Enhanced Connect Method**: Comprehensive connection handling with multiple patterns:
  - Simple connections: `graph.connect(output, input)`
  - Chain connections: `graph.connect(out1, in1, out2, in2, ...)`
  - Tuple connections: `graph.connect((out1, in1), (out2, in2))`
  - Mixed patterns with full debugging support

#### Compilation Engine
- **Generative Engine**: Compiles object model to `og.Controller.edit()` commands
- **Node Serialization**: Automatic CREATE_NODES command generation
- **Value Serialization**: Automatic SET_VALUES command generation for unconnected inputs
- **Connection Serialization**: Automatic CONNECT command generation
- **Error Handling**: Comprehensive compilation error reporting

#### Extension Integration
- **Omniverse Kit Extension**: Full integration with Omniverse Kit extension system
- **IsaacSim Support**: Compatible with NVIDIA IsaacSim environments
- **UI Integration**: Extension window with example graph creation
- **Menu Integration**: Added to Omniverse Kit main menu

#### Error Handling & Debugging
- **Custom Exception Hierarchy**:
  - `OALError`: Base exception class
  - `ConnectionError`: Connection-specific errors with source/target info
  - `NodeError`: Node operation errors
  - `AttributeError`: Attribute access errors
  - `ParseError`: Graph parsing errors
  - `CompilationError`: Compilation errors
- **Comprehensive Logging**: Debug logging throughout the framework
- **Connection Validation**: Type checking and graph membership validation
- **Detailed Error Messages**: Context-aware error reporting

#### API Features
- **Object-Oriented Design**: Clean, Pythonic API replacing dictionary-based commands
- **Type Safety**: Static analysis friendly with object references
- **Method Chaining**: Fluent interface for graph construction
- **Dynamic Attribute Access**: `node.inputs.attribute_name` syntax
- **Bidirectional Support**: Framework ready for parsing existing graphs

### Technical Implementation

#### Architecture
- **Modular Design**: Separated core, exceptions, and extension modules
- **Forward Compatibility**: Generic node representation works with any OmniGraph node type
- **Graceful Degradation**: Mock mode when Omniverse modules unavailable
- **Extension Standards**: Follows Omniverse Kit extension best practices

#### Dependencies
- **Core Dependencies**: `omni.graph.core`, `omni.graph.action`, `omni.graph.ui_nodes`
- **UI Dependencies**: `omni.kit.ui`, `omni.ui`
- **USD Dependencies**: `omni.usd`
- **Optional Dependencies**: `omni.isaac.core`, `omni.isaac.ui` for IsaacSim integration

#### Configuration
- **Extension Metadata**: Proper categorization and keywords for discovery
- **Dependency Management**: Explicit dependency declarations
- **Settings**: Configurable timeout and debug logging
- **Test Configuration**: Headless testing support

### Documentation
- **Comprehensive README**: Installation, usage examples, API reference
- **API Documentation**: Complete class and method documentation
- **Usage Examples**: From basic to advanced graph creation patterns
- **Best Practices**: Guidelines for effective OAL usage
- **Error Handling Guide**: Exception types and handling strategies

### Examples
- **Hello World Graph**: Basic tick -> print example
- **Complex Graph**: Multi-node with mathematical operations
- **Enhanced Connections**: Demonstrating various connection patterns
- **Error Handling**: Exception handling examples

### Known Limitations
- **Parsing Engine**: `Graph.from_prim()` is placeholder (full implementation pending)
- **Node Introspection**: No automatic attribute discovery (manual attribute access required)
- **Validation**: Limited runtime validation of node types and attribute names

### Future Roadmap
- **Full Parsing Engine**: Complete implementation of USD prim parsing
- **Node Introspection**: Automatic discovery of node attributes
- **Visual Graph Editor**: GUI for graph construction
- **Template System**: Pre-built graph templates
- **Performance Optimization**: Batch operations and caching
- **Extended Validation**: Runtime validation of connections and types

---

## Development Notes

### Version 0.1.0 Focus
This initial release focuses on establishing the core architecture and providing a solid foundation for declarative OmniGraph authoring. The emphasis is on:

1. **API Design**: Creating an intuitive, Pythonic interface
2. **Error Handling**: Comprehensive debugging and error reporting
3. **Extension Integration**: Seamless Omniverse Kit integration
4. **Documentation**: Complete usage and API documentation

### Testing Strategy
- Unit tests for core functionality
- Integration tests with Omniverse Kit
- Example-based testing for common use cases
- Error condition testing for robustness

### Performance Considerations
- Lazy attribute creation for memory efficiency
- Efficient compilation algorithm
- Minimal overhead over native `og.Controller.edit()`
- Graceful handling of large graphs

---

*For detailed API documentation and examples, see the [README.md](README.md) file.*