"""
Extension entry point for the OmniGraph Abstraction Layer (OAL).

This module provides the main extension class that integrates the OAL framework
with NVIDIA Omniverse Kit and IsaacSim.
"""

import logging
import omni.ext
import omni.ui as ui
from typing import Optional

from .core import Graph
from . import __version__


class OgnWrapperExtension(omni.ext.IExt):
    """Main extension class for the OmniGraph Abstraction Layer."""
    
    def __init__(self):
        super().__init__()
        self._logger = logging.getLogger(__name__)
        self._window: Optional[ui.Window] = None
        self._menu_items = []
    
    def on_startup(self, ext_id: str):
        """Called when the extension is starting up."""
        self._logger.info(f"OgnWrapper Extension {__version__} starting up...")
        
        try:
            # Register the extension
            self._ext_id = ext_id
            
            # Create UI elements
            self._create_menu_items()
            self._create_window()
            
            # Log successful startup
            self._logger.info("OgnWrapper Extension started successfully")
            
        except Exception as e:
            self._logger.error(f"Failed to start OgnWrapper Extension: {e}")
            raise
    
    def on_shutdown(self):
        """Called when the extension is shutting down."""
        self._logger.info("OgnWrapper Extension shutting down...")
        
        try:
            # Clean up UI elements
            self._cleanup_menu_items()
            self._cleanup_window()
            
            self._logger.info("OgnWrapper Extension shut down successfully")
            
        except Exception as e:
            self._logger.error(f"Error during OgnWrapper Extension shutdown: {e}")
    
    def _create_menu_items(self):
        """Create menu items for the extension."""
        try:
            # Add menu items to the main menu
            editor_menu = omni.kit.ui.get_editor_menu()
            if editor_menu:
                self._menu_items.append(
                    editor_menu.add_item("OgnWrapper/Open OAL Window", self._show_window, True)
                )
                self._menu_items.append(
                    editor_menu.add_item("OgnWrapper/About", self._show_about, True)
                )
        except Exception as e:
            self._logger.warning(f"Could not create menu items: {e}")
    
    def _cleanup_menu_items(self):
        """Clean up menu items."""
        for item in self._menu_items:
            try:
                item.remove()
            except:
                pass
        self._menu_items.clear()
    
    def _create_window(self):
        """Create the main extension window."""
        try:
            self._window = ui.Window(
                "OmniGraph Abstraction Layer",
                width=400,
                height=300,
                visible=False
            )
            
            with self._window.frame:
                with ui.VStack(spacing=10):
                    ui.Label("OmniGraph Abstraction Layer (OAL)", 
                            style={"font_size": 18, "font_weight": "bold"})
                    
                    ui.Separator()
                    
                    ui.Label(f"Version: {__version__}")
                    ui.Label("A Pythonic framework for declarative OmniGraph authoring")
                    
                    ui.Spacer(height=10)
                    
                    with ui.HStack():
                        ui.Button("Create Example Graph", clicked_fn=self._create_example_graph)
                        ui.Button("Documentation", clicked_fn=self._open_documentation)
                    
                    ui.Spacer()
                    
                    # Status area
                    with ui.CollapsableFrame("Status", collapsed=False):
                        self._status_label = ui.Label("Ready")
                        
        except Exception as e:
            self._logger.error(f"Failed to create window: {e}")
    
    def _cleanup_window(self):
        """Clean up the main window."""
        if self._window:
            try:
                self._window.destroy()
                self._window = None
            except:
                pass
    
    def _show_window(self):
        """Show the main extension window."""
        if self._window:
            self._window.visible = True
    
    def _show_about(self):
        """Show about dialog."""
        try:
            about_window = ui.Window("About OgnWrapper", width=300, height=200)
            with about_window.frame:
                with ui.VStack(spacing=10):
                    ui.Label("OmniGraph Abstraction Layer", 
                            style={"font_size": 16, "font_weight": "bold"})
                    ui.Label(f"Version: {__version__}")
                    ui.Label("Author: kickthemoon0817")
                    ui.Separator()
                    ui.Label("A high-level Python framework for creating")
                    ui.Label("and managing OmniGraphs in NVIDIA Omniverse")
                    ui.Spacer()
                    ui.Button("Close", clicked_fn=lambda: about_window.destroy())
        except Exception as e:
            self._logger.error(f"Failed to show about dialog: {e}")
    
    def _create_example_graph(self):
        """Create an example graph to demonstrate the OAL framework."""
        try:
            self._update_status("Creating example graph...")
            
            # Create a simple "Hello World" graph using OAL
            graph = Graph(path="/World/ExampleActionGraph", evaluator_name="execution")
            
            # Add nodes
            tick_node = graph.add_node("tick", "omni.graph.action.OnTick")
            print_node = graph.add_node("print", "omni.graph.ui_nodes.PrintText")
            
            # Set values
            print_node.inputs.text.value = "Hello from OAL!"
            
            # Connect nodes using the enhanced connect method
            graph.connect(tick_node.outputs.tick, print_node.inputs.execIn)
            
            # Execute the graph
            graph.execute()
            
            self._update_status("Example graph created successfully!")
            self._logger.info("Example graph created and executed")
            
        except Exception as e:
            error_msg = f"Failed to create example graph: {e}"
            self._update_status(error_msg)
            self._logger.error(error_msg)
    
    def _open_documentation(self):
        """Open documentation."""
        try:
            import webbrowser
            webbrowser.open("https://github.com/kickthemoon0817/OgnWrapper")
        except Exception as e:
            self._logger.error(f"Failed to open documentation: {e}")
    
    def _update_status(self, message: str):
        """Update the status label."""
        if hasattr(self, '_status_label') and self._status_label:
            self._status_label.text = message
