package config;

import util.logging.Logger;
import util.logging.ModuleSource;

import java.io.IOException;
import java.io.InputStream;
import java.util.Objects;
import java.util.Properties;

/**
 * Singleton-like configuration manager for reading typed values from a `.properties` file.
 *
 * <p>Configuration keys must be defined using {@link ConfigKey}, which provides
 * both the property key name and a default value. This manager is designed
 * to safely parse configuration values and provide detailed logging in case
 * of invalid or missing entries.</p>
 *
 * <p>Use the static instance {@link #APPLICATION_PROPERTIES} to access the default
 * application configuration loaded from {@code config/application.properties}.</p>
 */
public class ConfigManager {

    /**
     * Global instance of {@code ConfigManager} initialized from {@code config/application.properties}.
     */
    public static final ConfigManager APPLICATION_PROPERTIES;

    static { // static block initializes the global application properties.
        APPLICATION_PROPERTIES = new ConfigManager("config/application.properties");
    }



    private final Properties properties;



    /**
     * Loads a configuration file from the classpath and parses its properties.
     *
     * @param configFile the path to the `.properties` file relative to the classpath root
     * @throws RuntimeException if the file cannot be found or read
     */
    private ConfigManager(String configFile) {
        InputStream configInput = getClass().getClassLoader().getResourceAsStream(configFile);
        if (Objects.isNull(configInput)) {
            Logger.logError(ModuleSource.CONFIG_MANAGER, String.format("Could not find config file at '%s'!", configFile));
            throw new RuntimeException(String.format("Config file not found at '%s'!", configFile));
        }

        properties = new Properties();
        try {
            properties.load(configInput);
        } catch (IOException e) {
            Logger.logError(ModuleSource.CONFIG_MANAGER, String.format("Could not read from config file at '%s'!", configFile));
            throw new RuntimeException(String.format("Error reading config file at '%s'!", configFile), e);
        }
    }



    /**
     * Retrieves the configuration value as a String for the given key.
     *
     * @param key the configuration key
     * @return the string value, or the default if not explicitly set
     */
    public String getString(ConfigKey key) {
        return properties.getProperty(key.key(), key.defaultValue());
    }

    /**
     * Retrieves the configuration value as an int for the given key.
     *
     * @param key the configuration key
     * @return the parsed integer value
     * @throws IllegalArgumentException if the value cannot be parsed as an integer
     */
    public int getInt(ConfigKey key) {
        try {
            return Integer.parseInt(getString(key));
        } catch (NumberFormatException e) {
            Logger.logError(ModuleSource.CONFIG_MANAGER, String.format("Invalid integer value for config key '%s'!", key.key()));
            throw new IllegalArgumentException(String.format("Invalid integer value for config key '%s'!", key.key()), e);
        }
    }

    /**
     * Retrieves the configuration value as a {@code boolean} for the given key.
     * Valid values are case-insensitive {@code "true"} and {@code "false"}.
     *
     * @param key the configuration key
     * @return {@code true} or {@code false} based on the config value
     * @throws IllegalArgumentException if the value is not a valid boolean
     */
    public boolean getBoolean(ConfigKey key) {
        String requestedValue = properties.getProperty(key.key(), key.defaultValue()).toLowerCase().trim();

        if ("true".equals(requestedValue)) {
            return true;
        } else if ("false".equals(requestedValue)) {
            return false;
        } else {
            Logger.logError(ModuleSource.CONFIG_MANAGER, String.format("Invalid boolean value '%s' for config key '%s'!", requestedValue, key.key()));
            throw new IllegalArgumentException(String.format("Invalid boolean value '%s' for config key '%s'!", requestedValue, key.key()));
        }
    }
}