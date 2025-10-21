# RoverSim Pro 🤖 | Zero Dependencies

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-green.svg)](https://github.com/roversim-pro/roversim-pro)

A lightweight Python CLI tool for simulating a Mars rover navigating 2D terrain with obstacle avoidance. Built with **zero external dependencies** using only Python standard library modules.

## Table of Contents

- [Quick Start](#quick-start)
- [Features](#features)
- [Installation](#installation)
- [Usage Examples](#usage-examples)
- [Configuration Guide](#configuration-guide)
- [Output Format](#output-format)
- [Visualization](#visualization)
- [Extending RoverSim Pro](#extending-roversim-pro)
- [Troubleshooting](#troubleshooting)
- [License](#license)
- [Contributing](#contributing)

## Quick Start

```bash
# Clone or download the project
cd roversim-pro

# Run basic simulation
python rover_sim.py

# View results
python plot_path.py outputs/sim_log.csv
```

## Features

- 🚀 **Pure Standard Library**: No external dependencies required
- 📊 **CSV Telemetry Export**: Detailed logging of rover state and actions
- ⚙️ **Configurable Scenarios**: JSON-based obstacle and sensor configuration
- 🎯 **Obstacle Avoidance**: Intelligent detour calculation and execution
- 📈 **Sensor Noise Simulation**: Realistic Gaussian noise modeling
- 🔄 **Reproducible Results**: Random seed support for consistent testing
- 📱 **Cross-Platform**: Works on Windows, macOS, and Linux
- 🎨 **Optional Visualization**: Matplotlib-based path plotting (requires `pip install matplotlib`)

## Installation

RoverSim Pro requires **Python 3.8 or higher** and uses only standard library modules.

1. **Download the project**:
   ```bash
   git clone https://github.com/roversim-pro/roversim-pro.git
   cd roversim-pro
   ```

2. **Verify Python version**:
   ```bash
   python --version  # Should be 3.8 or higher
   ```

3. **Optional: Install visualization dependencies**:
   ```bash
   pip install matplotlib  # Only needed for plot_path.py
   ```

That's it! No other dependencies required.

## Usage Examples

### Basic Simulation
```bash
# Run with default settings (50 steps, basic.json config)
python rover_sim.py
```

### Custom Configuration
```bash
# Use crowded obstacle scenario
python rover_sim.py --config configs/crowded.json --steps 100

# High sensor noise simulation
python rover_sim.py --config configs/noisy.json --steps 75
```

### Advanced Options
```bash
# Custom output file with verbose logging
python rover_sim.py --output my_simulation.csv --verbose

# Reproducible simulation with seed
python rover_sim.py --seed 42 --steps 200

# Override sensor noise
python rover_sim.py --noise 1.5 --config configs/basic.json
```

### Command Line Help
```bash
python rover_sim.py --help
```

## Configuration Guide

RoverSim Pro uses JSON configuration files to define simulation parameters.

### Configuration Schema

```json
{
  "obstacles": [[x1, y1], [x2, y2], ...],
  "sensor_range": 10,
  "noise_std": 0.3,
  "rover_speed": 1.0,
  "detection_threshold": 5.0
}
```

### Parameter Descriptions

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `obstacles` | Array | List of obstacle positions `[x, y]` | `[]` |
| `sensor_range` | Number | Maximum sensor detection range | `10` |
| `noise_std` | Number | Standard deviation for sensor noise | `0.3` |
| `rover_speed` | Number | Movement speed per step | `1.0` |
| `detection_threshold` | Number | Distance threshold for obstacle avoidance | `5.0` |

### Pre-configured Scenarios

- **`configs/basic.json`**: Simple scenario with 3 obstacles
- **`configs/crowded.json`**: Complex scenario with 30 obstacles
- **`configs/noisy.json`**: High sensor noise (std=1.5) with 5 obstacles

### Creating Custom Configurations

```json
{
  "obstacles": [
    [5, 3], [8, 7], [12, 4], [15, 8], [18, 2],
    [3, 12], [7, 15], [11, 11], [16, 14]
  ],
  "sensor_range": 15,
  "noise_std": 0.5,
  "rover_speed": 1.5,
  "detection_threshold": 6.0
}
```

## Output Format

RoverSim Pro generates CSV telemetry files with the following columns:

| Column | Type | Description |
|--------|------|-------------|
| `timestamp` | Float | Unix timestamp of the step |
| `step` | Integer | Simulation step number (0-based) |
| `x` | Float | Rover X position |
| `y` | Float | Rover Y position |
| `heading` | Float | Rover heading in degrees (0° = East) |
| `sensor_front` | Float | Front ultrasonic sensor reading |
| `sensor_left` | Float | Left IMU sensor reading |
| `action` | String | Action taken: `forward`, `detour_left`, `detour_right` |
| `obstacle_distance` | Float | Distance to nearest obstacle (0 if none) |

### Sample Output
```csv
timestamp,step,x,y,heading,sensor_front,sensor_left,action,obstacle_distance
1703123456.789,0,0.00,0.00,0.00,10.23,9.87,forward,0.00
1703123456.799,1,1.00,0.00,0.00,9.45,10.12,forward,0.00
1703123456.809,2,2.00,0.00,0.00,10.67,9.34,forward,0.00
```

## Visualization

The optional `plot_path.py` script creates visual representations of rover paths:

```bash
# Basic path visualization
python plot_path.py outputs/sim_log.csv

# Include obstacles from config
python plot_path.py outputs/sim_log.csv --config configs/basic.json

# Save plot to file
python plot_path.py outputs/sim_log.csv --output rover_path.png

# Headless mode (no display window)
python plot_path.py outputs/sim_log.csv --no-show --output path.png
```

### Visualization Features

- **Rover Path**: Blue line showing complete trajectory
- **Start/End Points**: Green circle (start), red circle (end)
- **Detour Points**: Red X markers where detours occurred
- **Obstacles**: Black squares with red detection circles
- **Grid**: Background grid for easy distance estimation

## Extending RoverSim Pro

RoverSim Pro is designed to be easily extensible. Here are some enhancement ideas:

### Multi-Sensor Support
```python
# Add new sensor types in Rover.read_sensor()
def read_sensor(self, sensor_type='ultrasonic'):
    if sensor_type == 'camera':
        return self._read_camera_sensor()
    elif sensor_type == 'lidar':
        return self._read_lidar_sensor()
    # ... existing code
```

### Threading for Parallel Sensors
```python
import threading
from concurrent.futures import ThreadPoolExecutor

def read_all_sensors(self):
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {
            executor.submit(self.read_sensor, 'ultrasonic'): 'front',
            executor.submit(self.read_sensor, 'imu'): 'left',
            executor.submit(self.read_sensor, 'camera'): 'vision'
        }
        return {name: future.result() for future, name in futures.items()}
```

### Socket Interface for Remote Control
```python
import socket
import json

class RemoteRover(Rover):
    def __init__(self, host='localhost', port=8080):
        super().__init__()
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((host, port))
    
    def send_telemetry(self, data):
        self.socket.send(json.dumps(data).encode())
```

### ROS2 Integration
```python
# Add ROS2 publisher for real hardware integration
import rclpy
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class ROS2Rover(Rover):
    def __init__(self):
        super().__init__()
        rclpy.init()
        self.node = rclpy.create_node('roversim_pro')
        self.publisher = self.node.create_publisher(Twist, '/cmd_vel', 10)
```

### Machine Learning Path Optimization
```python
# Integrate with scikit-learn for intelligent path planning
from sklearn.neural_network import MLPRegressor
import numpy as np

class MLRover(Rover):
    def __init__(self):
        super().__init__()
        self.path_planner = MLPRegressor(hidden_layer_sizes=(100, 50))
        self.training_data = []
    
    def optimize_path(self, obstacles):
        # Use ML model to predict optimal detour direction
        features = self._extract_features(obstacles)
        prediction = self.path_planner.predict([features])
        return self._convert_prediction_to_action(prediction)
```

## Troubleshooting

### Common Issues

**Q: "Configuration file not found" error**
```bash
# Ensure you're in the correct directory
cd roversim-pro
python rover_sim.py --config configs/basic.json
```

**Q: "Invalid JSON in config file" error**
- Check JSON syntax with an online validator
- Ensure all brackets and quotes are properly closed
- Verify numeric values don't have quotes

**Q: CSV file won't open in Excel**
- Ensure the file is properly closed before opening
- Check that the output directory exists: `mkdir outputs`

**Q: Visualization script fails**
```bash
# Install matplotlib
pip install matplotlib

# Or run without visualization
python rover_sim.py --output results.csv
```

**Q: High noise values produce unrealistic results**
- Keep `noise_std` values reasonable (0.1 to 2.0)
- Very high noise (>5.0) can cause sensor readings to become negative

### Performance Tips

- **Large obstacle lists**: Consider reducing obstacle count for faster simulation
- **Long simulations**: Use `--steps` parameter to limit simulation length
- **Memory usage**: Position history is limited to 100 points automatically

### Debugging

Enable verbose output to see detailed simulation progress:
```bash
python rover_sim.py --verbose --steps 10
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

We welcome contributions to RoverSim Pro! Here's how you can help:

### Reporting Issues
- Use GitHub Issues to report bugs or request features
- Include Python version, operating system, and error messages
- Provide minimal reproduction steps

### Code Contributions
1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes with appropriate tests
4. Ensure code follows PEP 8 style guidelines
5. Submit a pull request with a clear description

### Documentation
- Improve README sections
- Add code comments and docstrings
- Create example configurations
- Write tutorials or guides

### Testing
- Test on different Python versions (3.8+)
- Verify cross-platform compatibility
- Test edge cases (empty obstacles, zero steps, etc.)

---

**RoverSim Pro** - Simulating Mars exploration, one step at a time! 🚀

For questions, suggestions, or contributions, please open an issue on GitHub.
