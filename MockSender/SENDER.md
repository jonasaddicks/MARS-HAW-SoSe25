# MockSender

The `MockSender` module simulates periodic transmission of joint data packages using
**ZeroMQ (ZMQ)** over TCP and provides multiple fundamental REST endpoints to simulate
outer access to available cameras and corresponding projection matrices using Javalin.
It is designed to mock external joint input data and a REST API for testing and development
purposes in the CameraFusion Component in the greater context of the MARS-project.


## Features

- Periodically sends JSON-formatted joint data packages.
- Uses ZeroMQ **Publisher (PUB)** socket over **TCP**.
- Automatically loops over data packages once the end is reached.
- Clean shutdown via thread interruption (`Thread.interrupt()`).
- Reads configuration from a centralized `application.properties` file.
- Provides multiple REST endpoints to:
  - access available cameras
  - access corresponding projection matrices
  - shutdown the application


## Setup


### 1. Dependencies

Ensure your build setup (e.g., Gradle or Maven) includes the following dependencies:

- `org.zeromq:jeromq`
- `io.javalin:javalin`
- `org.slf4j:slf4j-simple`
- `io.github.classgraph:classgraph`


### 2. Configuration

Adjust the `application.properties` file to match your desired runtime parameters:

```properties
HOST=localhost
PORT_CALIBRATION=5555
PORT_SKELETON=5556
SENDING_INTERVAL=1000
```

### 3. Data Files

Place your joint data packages in a `jointData/` directory within the `resources/`
folder. Files must follow the naming convention:

```
jointData_dataPackage0.json
jointData_dataPackage1.json
...
```

Camera data is located in the `cameras/cameras.json` directory formatted according
to the specified data transfer formats.

Projection matrices are stored in the `cameras/projectionMatrices/` directory and must
follow the naming convention: `camera<x>.json` with x being any integer. Optimally x
and the contained data should correspond to the formerly declared available cameras in `cameras.json`.

**The files are expected to be in valid JSON format and will be loaded and cached as needed.**


## Running...

### ...the Sender
The `JointSender` class implements Runnable. Start it in its own thread like this:

```java
JointSender sender = new JointSender();
Thread senderThread = new Thread(sender);
senderThread.start();

// Trigger a graceful shutdown later:
senderThread.interrupt();
```

Upon receiving an interrupt, the sender will stop its loop, close the ZeroMQ socket,
release the ZContext, and log the shutdown process.


### ...the REST server

The REST API was built using `Javalin` and can be started and shutdown the following way:

```java
RestServer.startServer();

// Trigger a graceful shutdown later:
RestServer.stopServer();
```


### Shutdown

The REST server exposes a REST endpoint to shut itself down gracefully

```
POST /shutdown
```

Sending a POST request to this endpoint will call the `Application.shutdiwn()` method
initiating the shutdown process of the application, shutting down both the REST server
and the `JointSender`.

Note that the `JointSender` thread is interrupted using `Thread.interrupt()`.
Since the `JointServer` is usually in a blocking state—sleeping for a configured
duration between sending packets (as defined in `application.properties`)—calling
`Thread.interrupt()` will cause an `InterruptedException` to be thrown.

This exception is caught internally, and `Thread.interrupt()` is called again to reassert
the interrupt status, as it is cleared when the exception is thrown.

Before shutting down the `ZMQ.Context` and `ZMQ.Socket`, the thread sleeps for an additional
200 milliseconds to allow ZeroMQ to flush its internal message queues. This precaution
helps avoid potential exceptions caused by closing sockets or contexts before the message
queues have been fully processed.


## Notes

- The previous UDP-based transmission approach has been replaced by ZeroMQ over TCP for more structured and scalable messaging.
- The module leverages ClassGraph to locate and count JSON files in the resource directory.
- JSON files are cached via a local JsonCache mechanism to avoid redundant I/O operations.
- Make sure the TCP port specified in the config is available and not blocked by firewalls.


## Known Issues

- ClassGraph Warnings: Some Java versions may trigger warnings about deprecated internal APIs (sun.misc.Unsafe).
These do not affect runtime behavior but may appear during scanning. If they persist despite updating ClassGraph,
suppress them via JVM arguments or monitor the project’s dependency updates.