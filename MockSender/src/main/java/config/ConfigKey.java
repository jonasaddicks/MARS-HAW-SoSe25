package config;


import java.util.Objects;

/**
 * Enumeration representing various configuration keys used in the application.
 * Each configuration key has an associated default value that is used when no
 * explicit value is provided via external configuration sources.
 *
 * <p>This enum is intended to provide a type-safe way of accessing configuration
 * parameters and their respective default values, ensuring consistency and
 * maintainability across the application.</p>
 */
public enum ConfigKey {

    /**
     * The hostname or IP address where the service is expected to run.
     * Default is {@code localhost}.
     */
    HOST("HOST", "localhost"),

    /**
     * The port used for the calibration module communication.
     * Default is {@code 5555}.
     */
    PORT_CALIBRATION("PORT_CALIBRATION", "5555"),

    /**
     * The port used for the skeleton data stream communication.
     * Default is {@code 5556}.
     */
    PORT_SKELETON("PORT_SKELETON", "5556"),

    /**
     * The interval in milliseconds at which messages are sent.
     * Default is {@code 500}.
     */
    SENDING_INTERVAL("SENDING_INTERVAL", "500");


    private final String key;
    private final String defaultValue;

    /**
     * Constructs a new {@code ConfigKey} enum constant with the specified key and default value.
     *
     * @param key the unique identifier for the configuration entry; must not be null
     * @param defaultValue the fallback value if no other configuration is found; must not be null
     * @throws NullPointerException if {@code key} or {@code defaultValue} is {@code null}
     */
    ConfigKey(String key, String defaultValue) {
        this.key = Objects.requireNonNull(key, "Key cannot be null!");
        this.defaultValue = Objects.requireNonNull(defaultValue, "Default value cannot be null!");
    }

    /**
     * This method returns the key as a string.
     * @return corresponding key as a string.
     */
    public String key() {
        return key;
    }

    /**
     * This method returns the default value of a key.
     * @return corresponding default value.
     */
    public String defaultValue() {
        return defaultValue;
    }
}
