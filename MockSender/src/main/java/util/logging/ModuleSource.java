package util.logging;

/**
 * {@code ModuleSource} enumerates the different logical components of the application
 * that can be used as a source identifier in logging or diagnostic output.
 * <p>
 * Each enum constant maps to a string representation used in log messages.
 * </p>
 */
public enum ModuleSource {
    CONFIG_MANAGER("CONFIG_MANAGER"),
    REST_SERVER("REST_SERVER"),
    JOINT_SENDER("JOINT_SENDER"),
    JSON_CACHE("JSON_CACHE");



    private final String source;

    /**
     * Constructs a new {@code ModuleSource} with its associated string representation.
     *
     * @param source the string representation used in logging output
     */
    ModuleSource(String source) {
        this.source = source;
    }

    /**
     * Returns the string identifier of this {@code ModuleSource}.
     *
     * @return the string representation (e.g. "REST_SERVER")
     */
    public String toString() {
        return source;
    }
}
