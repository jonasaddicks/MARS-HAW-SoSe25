package app;

import server.JointSender;
import server.rest.RestServer;
import util.logging.Logger;
import util.logging.ModuleSource;

/**
 * This class contain the main-application to manage and initialize all services.
 */
public class Application {

    private static Thread sendingTask;
    private static final Object lock = new Object();

    /**
     * This is the main method of the application initializing all services.
     * @param args no args are used in this application.
     */
    public static void main(String[] args) {
        RestServer.startServer(); // start REST API

        JointSender sender = new JointSender();
        sendingTask = new Thread(sender);
        sendingTask.start(); // start sending service
    }

    /**
     * This static methods initializes a clean shutdown of all services.
     */
    public static void shutdown() {
        synchronized (lock) { // thread safe shutdown process
            Logger.logInfo(ModuleSource.REST_SERVER, "Request Shutdown.");
            RestServer.stopServer();
            sendingTask.interrupt();
        }
    }
}
