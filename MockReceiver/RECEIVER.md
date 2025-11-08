# MockReceiver

The `MockReceiver` module listens for incoming data via a **ZeroMQ (ZMQ) SUB socket** over TCP.
It is responsible for receiving and printing the received data with no further validation.
This component is part of the CameraFusion system in the broader context of the MARS project and
is intended for real-time motion capture data ingestion.

## Features

- Uses ZeroMQ SUB socket over TCP.
- Reads ZeroMQ configuration (host and port) from a centralized `application.properties` file.
- Logs major lifecycle events and errors using a custom **logging** system.


## Setup

### 1. Dependencies 
Ensure your build setup (e.g., Maven or Gradle) includes the following dependency:

- `org.zeromq:jeromq`


### 2. Configuration
Modify your `application.properties` file to define the communication endpoint:

```
HOST=localhost
PORT_FUSION=5557
```

These values determine where the receiver connects to collect data from a corresponding
**ZeroMQ publisher**.

## Output

Received files are printed directly to console.

## Running the Receiver

To run the application simply create a new `Receiver` object and call the
`performTask()` method:

```java
Receiver receiver = new Receiver();
receiver.performTask();
```

## Notes

- The receiver subscribes to all messages on the connected ZeroMQ publisher:
`socket.subscribe("".getBytes(StandardCharsets.UTF_8));`
- Files are written using UTF-8 encoding.
- Logging is handled by the internal Logger utility, scoped via `ModuleSource.RECEIVER.`

## Known Issues

- The receiver assumes all incoming messages are valid. No validation is
performed on the content format. No file size limit or backpressure handling is implemented.
Ensure upstream publishers send data at a manageable rate.

- This application does not implement a clean shutdown protocol and is running in an infinite
loop. Once its running it has to be interrupted forcefully.