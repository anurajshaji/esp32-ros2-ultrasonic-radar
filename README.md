# Hand-Swept Ultrasonic Radar System

An ultrasonic radar visualization project developed using ESP32, HC-SR04, Python, ROS 2 Humble, and RViz2.

## Project Overview

This project demonstrates real-time distance measurement and radar-style visualization using an ultrasonic sensor.

The HC-SR04 measures object distance, while the ESP32 processes the sensor readings and transmits the data to a ROS 2 system over USB serial. ROS 2 nodes handle communication, angle input, and visualization in RViz2.

## Technology Stack

- ESP32
- HC-SR04 Ultrasonic Sensor
- Python
- ROS 2 Humble
- RViz2
- Ubuntu
- Serial Communication

## System Architecture

HC-SR04 → ESP32 → USB Serial → Python → ROS 2 → RViz2

## Features

- Real-time ultrasonic distance measurement
- Serial communication between ESP32 and Ubuntu
- ROS 2 publisher and subscriber architecture
- Keyboard-based manual angle control
- Radar-style visualization in RViz2
- Colour-coded obstacle detection:
  - Green: Distance greater than 10 cm
  - Orange: Distance between 5 and 10 cm
  - Red: Distance below 5 cm

## Important Implementation Note

The sensor angle is manually controlled using keyboard inputs. The system does not currently use a servo motor or rotary encoder for automatic scanning.

## Future Improvements

- Servo-based automatic scanning
- Improved radar visualization
- Multi-sensor integration
- Intelligent obstacle avoidance

## Project Status

Core sensor communication, ROS 2 integration, and RViz2 radar visualization have been implemented and tested.
