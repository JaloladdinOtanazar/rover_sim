#!/usr/bin/env python3
"""
RoverSim Pro - Mars Rover Simulator
A lightweight Python CLI tool for simulating a Mars rover navigating 2D terrain
with obstacle avoidance. Pure standard library implementation with zero dependencies.

Author: RoverSim Pro Team
License: MIT
"""

import math
import random
import json
import csv
import time
import argparse
from pathlib import Path
from collections import deque
from typing import List, Tuple, Optional, Dict, Any


# Constants
MAX_HISTORY = 100
DEFAULT_SPEED = 1.0
DEFAULT_NOISE_STD = 0.3
DEFAULT_THRESHOLD = 5.0
DEFAULT_TURN_DEGREES = 90


class Rover:
    """
    Mars rover simulation class that maintains position, heading, and sensor state.
    
    The rover can move forward, detect obstacles, and perform detour maneuvers
    using ultrasonic sensors with configurable noise characteristics.
    """
    
    def __init__(self, speed: float = DEFAULT_SPEED, noise_std: float = DEFAULT_NOISE_STD):
        """
        Initialize the rover with starting position and parameters.
        
        Args:
            speed: Movement speed in units per step (default: 1.0)
            noise_std: Standard deviation for sensor noise (default: 0.3)
        """
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0  # Degrees, 0 = facing right/east
        self.speed = speed
        self.noise_std = noise_std
        self.position_history = deque(maxlen=MAX_HISTORY)
        self.position_history.append((self.x, self.y))
        
    def move_forward(self) -> None:
        """
        Move the rover forward in the current heading direction.
        
        Updates position based on current heading and speed, then adds
        the new position to the history deque.
        """
        # Convert heading to radians for trigonometric calculations
        heading_radians = math.radians(self.heading)
        
        # Calculate movement components
        dx = self.speed * math.cos(heading_radians)
        dy = self.speed * math.sin(heading_radians)
        
        # Update position
        self.x += dx
        self.y += dy
        
        # Add to position history (deque automatically maintains maxlen)
        self.position_history.append((self.x, self.y))
        
    def read_sensor(self, sensor_type: str = 'ultrasonic') -> Dict[str, Any]:
        """
        Simulate sensor reading with Gaussian noise.
        
        Args:
            sensor_type: Type of sensor ('ultrasonic', 'imu', etc.)
            
        Returns:
            Dictionary containing sensor reading and timestamp
        """
        # For now, return a simulated distance reading
        # In a real implementation, this would interface with actual sensors
        base_distance = 10.0  # Base reading when no obstacles
        
        # Add Gaussian noise
        noisy_distance = base_distance + random.gauss(0, self.noise_std)
        
        # Prevent negative distances
        noisy_distance = max(0.0, noisy_distance)
        
        return {
            'sensor_type': sensor_type,
            'distance': noisy_distance,
            'timestamp': time.time()
        }
        
    def detect_obstacle(self, obstacles: List[List[float]], threshold: float = DEFAULT_THRESHOLD) -> Tuple[bool, Optional[List[float]], Optional[float]]:
        """
        Detect if any obstacles are within the specified threshold distance.
        
        Args:
            obstacles: List of obstacle positions [[x1, y1], [x2, y2], ...]
            threshold: Detection threshold distance
            
        Returns:
            Tuple of (detected, closest_obstacle, distance)
        """
        if not obstacles:
            return False, None, None
            
        min_distance = float('inf')
        closest_obstacle = None
        
        for obstacle in obstacles:
            ox, oy = obstacle[0], obstacle[1]
            
            # Calculate Euclidean distance
            distance = math.sqrt((self.x - ox)**2 + (self.y - oy)**2)
            
            if distance < min_distance:
                min_distance = distance
                closest_obstacle = obstacle
                
        # Check if closest obstacle is within threshold
        if min_distance <= threshold:
            return True, closest_obstacle, min_distance
        else:
            return False, None, None
            
    def calculate_detour(self, obstacle_pos: List[float]) -> str:
        """
        Calculate which direction to turn to avoid an obstacle.
        
        Args:
            obstacle_pos: Position of the obstacle [x, y]
            
        Returns:
            Direction string: "detour_left" or "detour_right"
        """
        ox, oy = obstacle_pos[0], obstacle_pos[1]
        
        # Calculate angle to obstacle
        angle_to_obstacle = math.degrees(math.atan2(oy - self.y, ox - self.x))
        
        # Normalize angle to [0, 360)
        angle_to_obstacle = angle_to_obstacle % 360
        
        # Calculate relative angle (obstacle angle - rover heading)
        relative_angle = (angle_to_obstacle - self.heading) % 360
        
        # Determine detour direction based on obstacle position
        # If obstacle is to the left (90-270 degrees), turn right
        # If obstacle is to the right (270-90 degrees), turn left
        if 90 <= relative_angle <= 270:
            return "detour_right"
        else:
            return "detour_left"
            
    def turn(self, direction: str, degrees: float = DEFAULT_TURN_DEGREES) -> None:
        """
        Turn the rover left or right by specified degrees.
        
        Args:
            direction: "left" or "right"
            degrees: Amount to turn in degrees (default: 90)
        """
        if direction == "left":
            self.heading -= degrees
        elif direction == "right":
            self.heading += degrees
        else:
            raise ValueError(f"Invalid direction: {direction}. Must be 'left' or 'right'")
            
        # Normalize heading to [0, 360) range
        self.heading = self.heading % 360


def load_config(config_path: str) -> Dict[str, Any]:
    """
    Load simulation configuration from JSON file.
    
    Args:
        config_path: Path to configuration JSON file
        
    Returns:
        Configuration dictionary
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        json.JSONDecodeError: If config file has invalid JSON
    """
    config_file = Path(config_path)
    
    if not config_file.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
    try:
        with config_file.open('r') as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(f"Invalid JSON in config file: {e}")
        
    return config


def run_simulation(config_path: str, num_steps: int, output_path: str, verbose: bool = False) -> None:
    """
    Run the main rover simulation loop.
    
    Args:
        config_path: Path to configuration JSON file
        num_steps: Number of simulation steps to run
        output_path: Path for output CSV file
        verbose: Whether to print detailed progress information
    """
    # Load configuration
    try:
        config = load_config(config_path)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading configuration: {e}")
        return
        
    # Extract configuration parameters
    obstacles = config.get('obstacles', [])
    sensor_range = config.get('sensor_range', 10)
    noise_std = config.get('noise_std', DEFAULT_NOISE_STD)
    rover_speed = config.get('rover_speed', DEFAULT_SPEED)
    detection_threshold = config.get('detection_threshold', DEFAULT_THRESHOLD)
    
    # Initialize rover
    rover = Rover(speed=rover_speed, noise_std=noise_std)
    
    # Prepare output file
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Initialize CSV writer
    fieldnames = ['timestamp', 'step', 'x', 'y', 'heading', 'sensor_front', 
                  'sensor_left', 'action', 'obstacle_distance']
    
    with output_file.open('w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        # Main simulation loop
        for step in range(num_steps):
            # Read sensors
            front_sensor = rover.read_sensor('ultrasonic')
            left_sensor = rover.read_sensor('imu')
            
            # Check for obstacles
            obstacle_detected, closest_obstacle, obstacle_distance = rover.detect_obstacle(
                obstacles, detection_threshold
            )
            
            # Determine action
            if obstacle_detected and obstacle_distance < detection_threshold:
                # Calculate detour direction
                detour_direction = rover.calculate_detour(closest_obstacle)
                
                # Execute turn
                if detour_direction == "detour_left":
                    rover.turn("left")
                    action = "detour_left"
                else:
                    rover.turn("right")
                    action = "detour_right"
                    
                # Move forward after turning to avoid getting stuck
                rover.move_forward()
                obstacle_distance = obstacle_distance
            else:
                # Move forward
                rover.move_forward()
                action = "forward"
                obstacle_distance = obstacle_distance if obstacle_distance else 0.0
                
            # Write telemetry row
            writer.writerow({
                'timestamp': f"{time.time():.3f}",
                'step': step,
                'x': f"{rover.x:.2f}",
                'y': f"{rover.y:.2f}",
                'heading': f"{rover.heading:.2f}",
                'sensor_front': f"{front_sensor['distance']:.2f}",
                'sensor_left': f"{left_sensor['distance']:.2f}",
                'action': action,
                'obstacle_distance': f"{obstacle_distance:.2f}"
            })
            
            # Print progress if verbose
            if verbose and step % 10 == 0:
                print(f"Step {step}: Position ({rover.x:.2f}, {rover.y:.2f}), "
                      f"Heading {rover.heading:.2f}°, Action: {action}")
                      
    # Print summary
    total_distance = math.sqrt(rover.x**2 + rover.y**2)
    print(f"\nSimulation completed!")
    print(f"Final position: ({rover.x:.2f}, {rover.y:.2f})")
    print(f"Total distance traveled: {total_distance:.2f} units")
    print(f"Output saved to: {output_path}")


def main():
    """Main CLI interface for RoverSim Pro."""
    parser = argparse.ArgumentParser(
        description="RoverSim Pro - Mars Rover Simulator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python rover_sim.py                                    # Basic run with defaults
  python rover_sim.py --steps 100 --config configs/crowded.json
  python rover_sim.py --noise 1.5 --output noisy_run.csv
  python rover_sim.py --verbose --seed 42
        """
    )
    
    parser.add_argument('--steps', type=int, default=50,
                       help='Number of simulation steps (default: 50)')
    parser.add_argument('--config', type=str, default='configs/basic.json',
                       help='Path to configuration file (default: configs/basic.json)')
    parser.add_argument('--output', type=str, default='outputs/sim_log.csv',
                       help='Output CSV file path (default: outputs/sim_log.csv)')
    parser.add_argument('--noise', type=float, default=None,
                       help='Override sensor noise standard deviation')
    parser.add_argument('--verbose', action='store_true',
                       help='Enable verbose output')
    parser.add_argument('--seed', type=int, default=None,
                       help='Random seed for reproducibility')
    
    args = parser.parse_args()
    
    # Set random seed if provided
    if args.seed is not None:
        random.seed(args.seed)
        print(f"Random seed set to: {args.seed}")
    
    # Run simulation
    run_simulation(args.config, args.steps, args.output, args.verbose)


if __name__ == "__main__":
    main()
