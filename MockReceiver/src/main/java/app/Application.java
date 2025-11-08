package app;

import server.Receiver;

/**
 * This class contain the main-application to manage and initialize all services.
 */
public class Application {
    private static Thread receivingTask;
    private static final Object lock = new Object();

    /**
     * This is the main method of the application initializing all services.
     * @param args no args are used in this application.
     */
    public static void main(String[] args) {
        Receiver receiver = new Receiver();
        receiver.performTask();
    }
}
