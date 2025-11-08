# Camera Triangulation with ZeroMQ

This tool receives 2D image points from two cameras via ZeroMQ, 
triangulates them into 3D points, and sends them back via ZeroMQ or saves them in BVH format.

---

## Features

- ZeroMQ input & output  
- Camera parameters loaded from XML  
- Triangulation using OpenCV  
- Optional BVH export

---

## Installation

Required libraries:
- numpy
- opencv-python (version 4.11.0)
- pyzmq