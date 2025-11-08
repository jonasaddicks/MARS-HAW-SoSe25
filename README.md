# Kameradatenfusion

This repository contains a modular framework for processing and fusing joint data from multiple
camera sources. The main goal is to enable reliable multi-camera 3D human pose reconstruction
using a triangulation-based approach. The project includes tools for simulation, data ingestion,
and fusion, with interfaces for further visualization or export.

The system is composed of multiple subprojects and components written in both Python and Java:

- **FuseComponent** (Python): Core logic for fusing multi-view 2D joint observations into 3D poses.
- **MockSender** (Java): A test utility for publishing synthetic joint data via TCP using ZeroMQ and providing a basic REST API for camera data.
- **MockReceiver** (Java): A minimal component that subscribes to joint data streams (optional).
- **KameraFusionSim** (Python): A simple prototype demonstrating triangulation based on example input data.


## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Submodules](#submodules)
  - [FuseComponent](#fusecomponent)
  - [MockSender](#mocksender)
  - [MockReceiver](#mockreceiver)
  - [KameraFusionSim](#kamerafusionsim)
- [Installation](#installation)
- [Running the System](#running-the-system)


## <a name="overview"></a>Overview

The system simulates, transmits, and fuses 2D joint detections from multiple cameras to estimate 3D
positions. A publisher-subscriber architecture is used to decouple components. The core triangulation
logic is implemented in Python and consumes joint data transmitted via TCP socket subscription using
ZeroMQ from the skeletonization component in the agreed format. Further it requests available cameras
and corresponding projection matrices via REST from the calibration component. At last the fused joint
data is published through another ZeroMQ TCP socket to the visualization component. All these components
are running on the same local server.

The [FuseComponent](#FuseComponent) is especially dependent on the calibration and the skeletonization, as well as the
visualization as the receiving component, which is why the repository contains the [MockSender](#Mocksender)
and [MockReceiver](#MockReceiver) simulating:
- constant traffic of joint data from skeletonization
- REST API to request available cameras and corresponding projection matrices
- visualization to receive and check correct data transmission

The design prioritizes modularity and extensibility, with clear separation between data acquisition,
processing, and visualization/export.


## <a name="architecture"></a>Architecture

![KameraFusion Architecture](FuseComponent.drawio.png "Architecture")

* Data is transmitted via ZeroMQ using a publisher/subscriber pattern.
* Calibration and projection matrices are fetched via a REST interface.
* Triangulation is performed within the FuseComponent using corresponding camera parameters.
* Results will be forwarded to visualization modules.


## <a name="submodules"></a>Submodules


### <a name="fusecomponent"></a>FuseComponent

The [FuseComponent](./FuseComponent/FUSE.md) is the core of the application receiving, handling,
triangulating and exporting data in a continuous stream.


### <a name="mocksender"></a>MockSender

The [MockSender](./MockSender/SENDER.md) is part of the test environment and provides the required endpoints and
continuous flow of data.


### <a name="mockreceiver"></a>MockReceiver

The [MockReceiver](./MockReceiver/RECEIVER.md) simulates the visualization module, receiving and displaying data send from
the FuseComponent.


### <a name="kamerafusionsim"></a>KameraFusionSim

The [KameraFusionSim](./KameraFusionSim/FUSE_SIM.md) is a fundamental demonstration of triangulation using `OpenCV`.


## <a name="installation"></a>Installation

The system can be installed and run in two different modes depending on the intended use:

### 1. Embedded (Production) Mode
To integrate the software into the full MARS Motion Lab system, the
[FusionComponent](#FuseComponent) must be deployed in a Docker container on the
central server. Detailed setup instructions can be found in:
- [`FuseComponent/FUSE.md`](./FuseComponent/FUSE.md)

### 2. Simulated (Local Test) Mode
To run the system locally for development or testing purposes, all required submodules must
be set up manually. This includes simulating REST endpoints, publishing joint input data, and
optionally receiving fused data for inspection.

You will need to set up the following components individually as instructed in their
corresponding documentation:
- [`FusionComponent/FUSE.md`](./FuseComponent/FUSE.md)
- [`MockSender/SENDER.md`](./MockSender/SENDER.md)
- [`MockReceiver/RECEIVER.mc`](./MockReceiver/RECEIVER.md)


## <a name="running-the-system"></a>Running the System

* _(In simulated mode)_ Start one instances of MockSender to simulate joint input.
* Start the Python FuseComponent to receive and process the data.
* _(In simulated mode)_ (Optionally, run the MockReceiver to monitor the stream.)
* The FuseComponent will periodically fetch camera parameters via REST and triangulate incoming joint data.
* Processed results will be exported to visualization tools.