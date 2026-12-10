# Arduino Autonomous Dual-Ultrasonic Edge Avoidance Robot

[![Platform: Arduino](https://img.shields.io/badge/Platform-Arduino-00979D?style=flat-square&logo=arduino&logoColor=white)](https://github.com/ALWINTR/Arduino-Edge-Avoidance-Robot)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)

Autonomous 2WD tabletop drop-off and cliff-avoidance mobile robot utilizing **dual downward-facing HC-SR04 ultrasonic sensors** (`9.5 cm` cliff threshold, `15 ms` non-blocking pulse timeout) and **L298N PWM differential drive** to detect table edges, reverse cleanly, and pivot away.

## Hardware Pinout

| Subsystem | Arduino Pins |
| :--- | :--- |
| Left / Right Cliff HC-SR04 | Left `TRIG=9, ECHO=8`; Right `TRIG=7, ECHO=6` |
| L298N Motor Driver | `ENA=10, IN1=12, IN2=11, IN3=3, IN4=4, ENB=5` |

Includes `Edge_Detection_Robot_Student_Guide.pdf` and `generate_pdf.py`.
