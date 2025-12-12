"""CARLA connection and world management module.

This module provides the CarlaConnector class for managing connections to the
CARLA simulator, loading maps, enabling synchronous mode, and providing access
to the CARLA world and blueprint library.
"""

import logging
from typing import Optional

try:
    import carla
except ImportError:
    raise ImportError(
        "CARLA Python API not found. Please install it following the "
        "instructions at https://carla.readthedocs.io/"
    )


logger = logging.getLogger(__name__)


class CarlaConnector:
    """Manages connection to CARLA simulator and world state.
    
    This class handles the connection to a CARLA server, loads maps, enables
    synchronous simulation mode, and provides access to the CARLA world and
    blueprint library. It tracks frame numbers and manages cleanup of resources.
    
    Attributes:
        host: CARLA server host address.
        port: CARLA server port number.
        map_name: Name of the map to load.
        client: CARLA client instance.
        world: CARLA world instance.
        frame_number: Current simulation frame number.
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 2000,
        map_name: str = "Town03",
        timeout: float = 10.0
    ) -> None:
        """Initialize CARLA connection and load map.
        
        Args:
            host: CARLA server host address. Defaults to "localhost".
            port: CARLA server port number. Defaults to 2000.
            map_name: Name of the map to load. Defaults to "Town03".
            timeout: Connection timeout in seconds. Defaults to 10.0.
        
        Raises:
            RuntimeError: If connection to CARLA server fails.
            RuntimeError: If map loading fails.
            RuntimeError: If synchronous mode setup fails.
        """
        self.host = host
        self.port = port
        self.map_name = map_name
        self.client: Optional[carla.Client] = None
        self.world: Optional[carla.World] = None
        self.frame_number: int = 0
        
        try:
            logger.info(f"Connecting to CARLA server at {host}:{port}")
            self.client = carla.Client(host, port)
            self.client.set_timeout(timeout)
            
            # Verify connection by getting world
            self.world = self.client.get_world()
            logger.info(f"Connected to CARLA server. Current map: {self.world.get_map().name}")
            
        except Exception as e:
            error_msg = (
                f"Failed to connect to CARLA server at {host}:{port}. "
                f"Make sure the CARLA server is running. Error: {str(e)}"
            )
            logger.error(error_msg)
            raise RuntimeError(error_msg) from e
        
        # Load the specified map if different from current
        try:
            self._load_map(map_name)
        except Exception as e:
            error_msg = f"Failed to load map '{map_name}'. Error: {str(e)}"
            logger.error(error_msg)
            raise RuntimeError(error_msg) from e
        
        # Enable synchronous mode
        try:
            self._enable_synchronous_mode()
        except Exception as e:
            error_msg = f"Failed to enable synchronous mode. Error: {str(e)}"
            logger.error(error_msg)
            raise RuntimeError(error_msg) from e
        
        logger.info("CarlaConnector initialized successfully")
    
    def _load_map(self, map_name: str) -> None:
        """Load the specified map in CARLA.
        
        Args:
            map_name: Name of the map to load.
        
        Raises:
            RuntimeError: If map loading fails.
        """
        if self.world is None:
            raise RuntimeError("World not initialized. Cannot load map.")
        
        current_map = self.world.get_map().name
        if current_map == map_name:
            logger.info(f"Map '{map_name}' is already loaded")
            return
        
        logger.info(f"Loading map: {map_name}")
        try:
            self.world = self.client.load_world(map_name)
            logger.info(f"Successfully loaded map: {map_name}")
        except Exception as e:
            raise RuntimeError(
                f"Failed to load map '{map_name}'. "
                f"Available maps can be listed using carla.Map.get_available_maps(). "
                f"Error: {str(e)}"
            ) from e
    
    def _enable_synchronous_mode(self, fixed_delta_seconds: float = 0.05) -> None:
        """Enable synchronous mode with fixed delta time.
        
        Args:
            fixed_delta_seconds: Fixed time step in seconds. Defaults to 0.05.
        
        Raises:
            RuntimeError: If synchronous mode setup fails.
        """
        if self.world is None:
            raise RuntimeError("World not initialized. Cannot enable synchronous mode.")
        
        try:
            settings = self.world.get_settings()
            settings.synchronous_mode = True
            settings.fixed_delta_seconds = fixed_delta_seconds
            self.world.apply_settings(settings)
            logger.info(
                f"Synchronous mode enabled with fixed_delta_seconds={fixed_delta_seconds}"
            )
        except Exception as e:
            raise RuntimeError(
                f"Failed to enable synchronous mode. Error: {str(e)}"
            ) from e
    
    def get_world(self) -> carla.World:
        """Get the CARLA world object.
        
        Returns:
            The CARLA world instance.
        
        Raises:
            RuntimeError: If world is not initialized.
        """
        if self.world is None:
            raise RuntimeError(
                "World not initialized. Connection may have been lost."
            )
        return self.world
    
    def get_blueprint_library(self) -> carla.BlueprintLibrary:
        """Get the CARLA blueprint library.
        
        Returns:
            The CARLA blueprint library instance.
        
        Raises:
            RuntimeError: If world is not initialized.
        """
        if self.world is None:
            raise RuntimeError(
                "World not initialized. Connection may have been lost."
            )
        return self.world.get_blueprint_library()
    
    def tick(self) -> int:
        """Advance the simulation by one step.
        
        In synchronous mode, this method waits for the server to process the
        current frame before returning. The frame number is incremented and
        returned.
        
        Returns:
            The current frame number after the tick.
        
        Raises:
            RuntimeError: If world is not initialized or tick fails.
        """
        if self.world is None:
            raise RuntimeError(
                "World not initialized. Cannot tick simulation."
            )
        
        try:
            self.frame_number = self.world.tick()
            return self.frame_number
        except Exception as e:
            error_msg = f"Failed to tick simulation. Error: {str(e)}"
            logger.error(error_msg)
            raise RuntimeError(error_msg) from e
    
    def cleanup(self) -> None:
        """Reset world settings and clean up resources.
        
        This method disables synchronous mode, resets world settings to defaults,
        and cleans up the connection. It should be called when the simulation
        is complete to ensure proper resource cleanup.
        """
        if self.world is None:
            logger.warning("World not initialized. Nothing to clean up.")
            return
        
        try:
            # Disable synchronous mode and reset settings
            settings = self.world.get_settings()
            settings.synchronous_mode = False
            settings.fixed_delta_seconds = None
            self.world.apply_settings(settings)
            logger.info("Synchronous mode disabled and world settings reset")
        except Exception as e:
            logger.warning(f"Error during cleanup: {str(e)}")
        
        # Reset references
        self.world = None
        self.client = None
        self.frame_number = 0
        logger.info("CarlaConnector cleanup completed")

