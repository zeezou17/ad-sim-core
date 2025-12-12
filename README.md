# AD Simulation Core

Simulation backbone for an autonomous driving research stack. This repository provides a modular framework for generating structured driving data from CARLA simulations, supporting end-to-end learning (waypoints output) with auxiliary perception and control tasks.

## Features

- **Modular Architecture**: Clean separation of concerns across CARLA connection, vehicle management, sensor handling, and data recording
- **Deterministic Simulation**: Synchronous mode with fixed delta time for reproducible training data
- **Docker-Based Development**: Consistent development environment using Dev Containers
- **Type-Safe**: Full type hints and comprehensive documentation

## Project Structure

```
sim-core/
├── carla_client/     # CARLA connection and world management
├── vehicles/         # Vehicle spawning and physics management
├── sensors/          # Sensor mounting and callback management
├── recorder/         # Data logging and storage
├── config/           # Configuration files (JSON, YAML)
└── examples/         # Entry scripts and usage examples
```

## Prerequisites

- **CARLA Simulator**: CARLA server must be running (see [CARLA Documentation](https://carla.readthedocs.io/))
- **Docker**: For development container support
- **Cursor/VS Code**: With Dev Containers extension (recommended)

## Development Setup

### Using Dev Container (Recommended)

1. **Open in Dev Container**:
   - In Cursor/VS Code, use the command palette (Ctrl+Shift+P / Cmd+Shift+P)
   - Select "Dev Containers: Reopen in Container"
   - The container will build automatically on first use

2. **Container Features**:
   - Python 3.10 with CARLA Python API pre-installed
   - Development tools (git, build-essential)
   - Port forwarding for CARLA server (ports 2000, 2001)
   - Python extensions and linting tools configured

3. **Install Dependencies** (automatic on container creation):
   ```bash
   pip install -r requirements.txt
   ```

### Manual Setup (Host)

If you prefer to develop on the host (not recommended due to environment drift):

1. **Install Python 3.10**:
   ```bash
   python3.10 --version
   ```

2. **Install CARLA Python API**:
   ```bash
   pip install carla
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running CARLA Server

The CARLA server should run on your host machine (or in a separate container):

1. **Start CARLA Server**:
   ```bash
   # On Linux
   ./CarlaUE4.sh
   
   # Or with specific settings
   ./CarlaUE4.sh -quality-level=Low
   ```

2. **Connection**:
   - Default host: `localhost`
   - Default port: `2000`
   - If running in Dev Container, ports are automatically forwarded

## Usage Example

```python
from sim_core.carla_client import CarlaConnector

# Connect to CARLA
connector = CarlaConnector(host="localhost", port=2000, map_name="Town03")

# Get world and blueprint library
world = connector.get_world()
blueprint_lib = connector.get_blueprint_library()

# Run simulation loop
for _ in range(100):
    frame = connector.tick()
    # Your simulation logic here

# Cleanup
connector.cleanup()
```

## Testing

Run tests inside the Docker container:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=sim_core

# Run specific test file
pytest tests/test_carla_connector.py
```

## Development Guidelines

See [`.cursorrules`](.cursorrules) for comprehensive development guidelines including:
- Code style and type hints
- Documentation standards
- Architecture patterns
- Docker best practices

## Future Work

- [ ] VehicleManager implementation
- [ ] SensorManager implementation
- [ ] DataRecorder implementation
- [ ] GPU acceleration support in Docker
- [ ] Multi-container setup (CARLA server in container)
- [ ] CI/CD pipeline integration

## License

See [LICENSE](LICENSE) file for details.
