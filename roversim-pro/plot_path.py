#!/usr/bin/env python3
"""
RoverSim Pro - Path Visualization Script
Optional visualization tool for plotting rover paths and obstacles.

Note: This script requires matplotlib, which is not part of the standard library.
Install with: pip install matplotlib

Usage:
    python plot_path.py outputs/sim_log.csv
    python plot_path.py outputs/sim_log.csv --config configs/basic.json
"""

import csv
import json
import argparse
from pathlib import Path
from typing import List, Tuple, Optional

try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as patches
except ImportError:
    print("Error: matplotlib is required for visualization.")
    print("Install with: pip install matplotlib")
    exit(1)


def load_config(config_path: Optional[str] = None) -> List[List[float]]:
    """
    Load obstacles from configuration file.
    
    Args:
        config_path: Path to configuration JSON file
        
    Returns:
        List of obstacle positions
    """
    if config_path is None:
        return []
        
    config_file = Path(config_path)
    if not config_file.exists():
        print(f"Warning: Config file not found: {config_path}")
        return []
        
    try:
        with config_file.open('r') as f:
            config = json.load(f)
        return config.get('obstacles', [])
    except json.JSONDecodeError as e:
        print(f"Warning: Invalid JSON in config file: {e}")
        return []


def plot_rover_path(csv_path: str, config_path: Optional[str] = None, 
                   output_path: Optional[str] = None, show_plot: bool = True) -> None:
    """
    Plot the rover's path from CSV telemetry data.
    
    Args:
        csv_path: Path to CSV telemetry file
        config_path: Path to configuration file for obstacles
        output_path: Path to save plot image (optional)
        show_plot: Whether to display the plot window
    """
    # Load obstacles from config
    obstacles = load_config(config_path)
    
    # Read CSV data
    csv_file = Path(csv_path)
    if not csv_file.exists():
        print(f"Error: CSV file not found: {csv_path}")
        return
        
    x_coords = []
    y_coords = []
    actions = []
    
    try:
        with csv_file.open('r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                x_coords.append(float(row['x']))
                y_coords.append(float(row['y']))
                actions.append(row['action'])
    except (KeyError, ValueError) as e:
        print(f"Error reading CSV file: {e}")
        return
    
    # Create the plot
    plt.figure(figsize=(12, 8))
    
    # Plot rover path
    plt.plot(x_coords, y_coords, 'b-', linewidth=2, alpha=0.7, label='Rover Path')
    
    # Mark start and end points
    plt.plot(x_coords[0], y_coords[0], 'go', markersize=10, label='Start')
    plt.plot(x_coords[-1], y_coords[-1], 'ro', markersize=10, label='End')
    
    # Mark detour points
    detour_x = []
    detour_y = []
    for i, action in enumerate(actions):
        if action.startswith('detour_'):
            detour_x.append(x_coords[i])
            detour_y.append(y_coords[i])
    
    if detour_x:
        plt.plot(detour_x, detour_y, 'rx', markersize=8, label='Detour Points')
    
    # Plot obstacles
    if obstacles:
        obs_x = [obs[0] for obs in obstacles]
        obs_y = [obs[1] for obs in obstacles]
        plt.plot(obs_x, obs_y, 'ks', markersize=10, label='Obstacles')
        
        # Add obstacle circles to show detection range
        for obs in obstacles:
            circle = plt.Circle((obs[0], obs[1]), 5.0, color='red', alpha=0.2)
            plt.gca().add_patch(circle)
    
    # Customize plot
    plt.grid(True, alpha=0.3)
    plt.xlabel('X Position (units)')
    plt.ylabel('Y Position (units)')
    plt.title('RoverSim Pro - Rover Path Visualization')
    plt.legend()
    plt.axis('equal')
    
    # Add some padding around the plot
    margin = 2
    plt.xlim(min(x_coords) - margin, max(x_coords) + margin)
    plt.ylim(min(y_coords) - margin, max(y_coords) + margin)
    
    # Save plot if output path specified
    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Plot saved to: {output_path}")
    
    # Show plot
    if show_plot:
        plt.show()


def main():
    """Main CLI interface for the visualization script."""
    parser = argparse.ArgumentParser(
        description="RoverSim Pro - Path Visualization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python plot_path.py outputs/sim_log.csv
  python plot_path.py outputs/sim_log.csv --config configs/basic.json
  python plot_path.py outputs/sim_log.csv --output rover_path.png
        """
    )
    
    parser.add_argument('csv_file', help='Path to CSV telemetry file')
    parser.add_argument('--config', type=str, help='Path to configuration file for obstacles')
    parser.add_argument('--output', type=str, help='Path to save plot image')
    parser.add_argument('--no-show', action='store_true', 
                       help='Do not display plot window (useful for headless environments)')
    
    args = parser.parse_args()
    
    # Plot the rover path
    plot_rover_path(
        csv_path=args.csv_file,
        config_path=args.config,
        output_path=args.output,
        show_plot=not args.no_show
    )


if __name__ == "__main__":
    main()
