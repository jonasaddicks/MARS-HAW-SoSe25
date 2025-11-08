package server;

import config.ConfigKey;
import io.github.classgraph.ClassGraph;
import io.github.classgraph.ResourceList;
import io.github.classgraph.ScanResult;
import org.zeromq.SocketType;
import org.zeromq.ZContext;
import org.zeromq.ZMQ;
import util.files.JsonCache;
import util.logging.Logger;
import util.logging.ModuleSource;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.util.Objects;

import static config.ConfigManager.APPLICATION_PROPERTIES;

/**
 * {@code JointSender} periodically publishes joint data packages over a ZeroMQ PUB socket.
 *
 * <p> The data is retrieved from the classpath directory {@code jointData/} and published as JSON
 * messages. The sending interval and socket configuration are loaded from application properties.</p>
 *
 * <p> This class implements {@link Runnable} and is designed to be executed in a separate thread.
 * The thread can be safely interrupted to stop the transmission and release resources.</p>
 */
public class JointSender implements Runnable {

    private ZContext context;
    private ZMQ.Socket socket;



    /**
     * Constructs a new JointSender and initializes the ZeroMQ socket.
     */
    public JointSender() {
        this.initialize();
    }

    /**
     * Initializes the PUB socket for sending joint data over TCP.
     * The address is constructed using {@link ConfigKey#HOST} and {@link ConfigKey#PORT_SKELETON}.
     */
    private void initialize() {
        String hostname = APPLICATION_PROPERTIES.getString(ConfigKey.HOST);
        int skeletonPort = APPLICATION_PROPERTIES.getInt(ConfigKey.PORT_SKELETON);

        context = new ZContext();
        socket = context.createSocket(SocketType.PUB);
        socket.setLinger(0);
        socket.bind(String.format("tcp://%s:%d",
                hostname,
                skeletonPort
        ));

        Logger.logInfo(ModuleSource.JOINT_SENDER, String.format("Joint sender initialized under '%s:%d'.", hostname, skeletonPort));
    }

    /**
     * Executes the joint data sending loop. Will continue until the thread is interrupted.
     */
    @Override
    public void run() {
        performTask();
    }

    /**
     * Performs the periodic reading and publishing of joint data packages.
     * Files are read from the {@code jointData/} directory and sent in a round-robin loop.
     */
    private void performTask() {
        long numberOfJointDataPackages = countFilesInFolder("jointData");
        if (numberOfJointDataPackages <= -1) {
            Logger.logError(ModuleSource.JOINT_SENDER, "Unable to access data packages!");
            throw new RuntimeException("Unable to access data packages!");
        }
        int iterateDataPackages = 0;

        Logger.logInfo(ModuleSource.JOINT_SENDER, String.format("Starting sending process. Identified data packages: '%d'.", numberOfJointDataPackages));
        while (!Thread.currentThread().isInterrupted()) {
            String dataPackageLocation = Paths.get("jointData", String.format("jointData_dataPackage%d.json", iterateDataPackages)).toString();
            String dataPackage = JsonCache.getJson(
                    String.format("jointData%dJsonKey", iterateDataPackages++),
                    dataPackageLocation);
            Logger.logInfo(ModuleSource.JOINT_SENDER, String.format("Sending package %s", dataPackageLocation));
            try {
                socket.send(dataPackage.getBytes(StandardCharsets.UTF_8));
            } catch (NullPointerException e) {
                Logger.logWarning(ModuleSource.JOINT_SENDER, String.format("DataPackage at '%s' is null!",  dataPackageLocation));
            }

            if (iterateDataPackages >= numberOfJointDataPackages) {
                iterateDataPackages = 0; // set counter back to first data package
            }

            try {
                // Wait the by the properties specified amount of time before sending the next package
                Thread.sleep(APPLICATION_PROPERTIES.getInt(ConfigKey.SENDING_INTERVAL));
            } catch (InterruptedException e) {
                Logger.logInfo(ModuleSource.JOINT_SENDER, "Interruption requested.");
                Thread.currentThread().interrupt();
            }
        }
        Logger.logInfo(ModuleSource.JOINT_SENDER, "Cleaning up resources.");
        try {
            // Give ZeroMQ time to flush queues
            // Otherwise ZeroMQ might throw an exception for shutting down before sending process could terminate
            Thread.sleep(200); // wait for the message queue to empty before closing socket and context
        } catch (InterruptedException ignored) {
            //ignore
        }
        this.shutdown();
        Logger.logInfo(ModuleSource.JOINT_SENDER, "Joint sender shutdown.");
    }

    /**
     * Counts the number of files in a given classpath folder.
     *
     * @param folderName the name of the classpath folder to scan
     * @return the number of non-empty resources found, or -1 if the folder is inaccessible
     */
    private static long countFilesInFolder(String folderName) {
        try (ScanResult scanResult = new ClassGraph()
                .acceptPaths(folderName)
                .scan()) {

            ResourceList resources = scanResult.getAllResources();
            return resources.stream()
                    .filter(resource -> resource.getLength() > 0) //Filter directories
                    .count();
        } catch (IllegalArgumentException e) {
            Logger.logError(ModuleSource.JOINT_SENDER, String.format("Can't resolve folder '%s'.", folderName));
            return -1;
        } catch (SecurityException e) {
            Logger.logError(ModuleSource.JOINT_SENDER, String.format("Can't access folder '%s'.", folderName));
            return -1;
        }
    }

    /**
     * Closes the ZeroMQ socket and context.
     */
    private void shutdown() {
        if (Objects.nonNull(socket)) {
            socket.close();
        }
        if (Objects.nonNull(context)) {
            context.close();
        }
    }
}
