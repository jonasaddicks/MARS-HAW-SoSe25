# FuseComponent

The `FuseComponent` is a central processing unit within the MARS Motion Lab system.
It receives synchronized 2D joint data streams from multiple calibrated cameras and performs
multi-view triangulation to reconstruct a uniform 3D 17-joints human pose in real-time. Communication
is handled via ZeroMQ over TCP, with the component acting as both a subscriber and publisher.
Camera configurations and projection matrices are periodically requested from an external
calibration service and cached for efficient access.


## Features

- Periodically retrieves active camera configurations and associated projection matrices.
- Publishes 3D joint data using a ZeroMQ **Publisher (PUB)** socket over TCP
- Subscribes to 2D joint data using a ZeroMQ **Subscriber (SUB)** socket over TCP
- Loads runtime configuration from a centralized `.env.public` file
- Real-time 3D pose reconstruction via multiview triangulation.


## Setup

First of all it is recommended to install the application and all dependencies in
a virtual environment:
```
python3 -m venv .venv
source .venv/bin/activate
```

The application is utilizing a `pyproject.toml` and can be installed by running the following
command in the root directory `/FuseComponent` containing the `pyproject.toml`:
```
pip install .
```
This will install the project like a regular package by building and copying all source
code files into `site-packages/`. All dependencies will be installed automatically. 
If the software is edited the application has to be build again using `pip install .`.

Note: The installation registers a CLI entry point (`fusecomponent`) if specified in the
`pyproject.toml` under `[project.scripts]`. The `-e` option installs an editable version,
creating a symbolic link (`.egg-link`) in your environment, allowing local code changes
to take effect immediately without reinstalling.

### 1. Dependencies

The application utilizes the following libraries which will be installed automatically by the `pyproject.toml`
```shell
- annotated-types>=0.7.0
- numpy>=2.3.1
- pydantic>=2.11.7
- pydantic_core>=2.33.2
- pydantic-settings>=2.10.1
- python-dotenv>=1.1.1
- pyzmq>=27.0.0
- requests>=2.32.4
- typing_extensions>=4.14.1
- typing-inspection>=0.4.1
```

### 2. Configuration

Customize the `.env.public` file to match your desired runtime parameters:

```dotenv
DEBUG=True

# Update rate of cameras and corresponding matrices
CAMERAS_UPDATE_RATE="300" # 300s -> 5min

# Data encoding
ENCODING="utf-8"

# Addresses of dependent components
ADDRESS_CALIBRATION="localhost:5555"
ADDRESS_SKELETON="localhost:5556"
ADDRESS_VISUALIZATION="localhost:5558" # Not used since data is published via ZeroMQ

# Address this software is running under
HOSTNAME="localhost"
PORT="5557"
```
If the `.env.public` cannot be found the application will use default values.


## Running

Use the CLI entry point to launch the application: 
```fusecomponent```
This command is registered automatically via the pyproject.toml under `[project.scripts]`.


## Interfaces

The `FuseComponent` extends previous modules e.g. the skeletonization module and the calibration
module and represents a part of the project pipeline. Therefore the software
is highly dependent on previous modules to implement the correct data formats. In the following
all necessary data formats are described.

### Calibration

The Calibration module offers a REST API with multiple endpoints to request necessary data
for available cameras and corresponding projection matrices:

#### Cameras

To access available cameras use the `GET /clients` endpoint. The response should have the
following format:
```json
{
  "4": {
    "registeredAt": 1749560720000,
    "ip": "172.18.18.104",
    "id": 4,
    "sensors": [
      {
        "type": "Camera2D",
        "id": 0,
        "name": "uvcvideo DFK 37BUR0521"
      }
    ]
  },
  "5": {
    "registeredAt": 1749560720000,
    "ip": "172.18.18.105",
    "id": 5,
    "sensors": [
      {
        "type": "Camera2D",
        "id": 0,
        "name": "uvcvideo DFK 37BUR0521"
      }
    ]
  },
  "6": {
    "registeredAt": 1749560720000,
    "ip": "172.18.18.106",
    "id": 6,
    "sensors": [
      {
        "type": "Camera2D",
        "id": 0,
        "name": "uvcvideo DFK 37BUR0521"
      }
    ]
  },
  "7": {
    "registeredAt": 1749560720000,
    "ip": "172.18.18.107",
    "id": 7,
    "sensors": [
      {
        "type": "Camera2D",
        "id": 0,
        "name": "uvcvideo DFK 37BUR0521"
      }
    ]
  }
}
```

#### Projection matrices

To access a projection matrix for a specific camera use the
`GET /client/{client_id}/sensor/{sensor_id}/projection-matrix` endpoint. The response should
have the following format:
```json
{
  "status": "success",
  "message": "Operation completed successfully",
  "data": {
    "clientId": 4,
    "sensorId": 0,
    "matrix": [
      [
        0.0,
        0.0,
        0.0,
        0.0
      ],
      [
        0.0,
        0.0,
        0.0,
        0.0
      ],
      [
        0.0,
        0.0,
        0.0,
        0.0
      ]
    ]
  }
}

```

### Skeletonization

The skeletonization module sends synchronized joint data in a continuous data flow to be processed and
forwarded in the `FuseComponent`. One data package should have the following format:
```json
{
  "timeStamp": 0,
  "version": "1.0",
  "frames": [
    {
      "clientId": 4,
      "sensorId": 0,
      "skeletons": [
        {
          "skeletonId": "pers0",
          "joints": {
            "nose": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "left_eye": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "right_eye": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "left_ear": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "right_ear": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "left_shoulder": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "right_shoulder": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "left_elbow": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "right_elbow": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "left_wrist": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "right_wrist": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "left_hip": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "right_hip": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "left_knee": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "right_knee": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "left_ankle": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "right_ankle": {"x": 0.0, "y": 0.0, "confidence": 0.0}
          }
        }
      ]
    },
    {
      "clientId": 5,
      "sensorId": 0,
      "skeletons": [
        {
          "skeletonId": "pers0",
          "joints": {
            "nose": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            "left_eye": {"x": 0.0, "y": 0.0, "confidence": 0.0},
            ...
          }
        }
      ]
    },
    ...
  ]
}
```

### Visualization

The component exports triangulated 3D joint data to the Visualization module via ZeroMQ PUB,
but no final data format has been established yet. The original plan to use `.BVH` was rejected
due to complexity.


## Notes

- This software implements a basic and still pretty unflexible first version for the camera fusion.
- The source code as well as the repository contain several issues/`TODO`s requiring resolution.


## Known Issues

1. No timestamp-based ordering of packages (race conditions possible)
2. Assumes exactly one skeleton per frame which is the same for all frames
(not robust for multiple persons)
3. No handling of missing or unreliable joints (low confidence)
4. technically a camera object can have multiple sensors with different ids, but in the
current setup we can assume that every camera has one sensor with the id 0
5. Additionally the exported skeleton should include the timestamp of the JointDataPackage