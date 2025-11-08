package util.logging;

import java.time.format.DateTimeFormatter;

/**
 * {@code Logger} provides a simple, static logging facility that outputs formatted messages
 * to {@code System.out} or {@code System.err} depending on the log level.
 * <p>
 * Each message is timestamped and tagged with the logging module that issued the call.
 * </p>
 *
 * <p>Example output:</p>
 * <pre>
 * [2025-06-14T14:45:23] INFO in {REST_SERVER} - REST server started.
 * [2025-06-14T14:46:01] WARNING in {JOINT_SENDER} - Could not load data.
 * </pre>
 */
public class Logger {

    /**
     * Logs an informational message to {@code System.out}.
     *
     * @param source  the module from which the log originates
     * @param message the message to be logged
     */
    public static void logInfo(ModuleSource source, String message) {
        System.out.printf("[%s] INFO in {%s} - %s%n", getTimeStamp(), source, message);
    }

    /**
     * Logs a warning message to {@code System.err}.
     *
     * @param source  the module from which the log originates
     * @param message the message to be logged
     */
    public static void logWarning(ModuleSource source, String message) {
        System.err.printf("[%s] WARNING in {%s} - %s%n", getTimeStamp(), source, message);
    }

    /**
     * Logs an error message to {@code System.err}.
     *
     * @param source  the module from which the log originates
     * @param message the message to be logged
     */
    public static void logError(ModuleSource source, String message) {
        System.err.printf("[%s] ERROR in {%s} - %s%n", getTimeStamp(), source, message);
    }

    /**
     * Returns the current timestamp in ISO-8601 format without time zone information.
     *
     * @return a timestamp string like {@code 2025-06-14T14:45:23}
     */
    private static String getTimeStamp() {
        return java.time.LocalDateTime.now().format(DateTimeFormatter.ISO_LOCAL_DATE_TIME);
    }
}
