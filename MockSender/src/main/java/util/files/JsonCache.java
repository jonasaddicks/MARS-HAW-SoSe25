package util.files;

import org.jetbrains.annotations.NotNull;
import util.logging.Logger;
import util.logging.ModuleSource;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;

/**
 * {@code JsonCache} provides a simple in-memory cache for loading and reusing JSON resources
 * from the application's classpath.
 * <p>
 * It avoids redundant reads from disk by caching JSON content after the first access under a
 * unique key provided by the caller. All resources are expected to be encoded in UTF-8.
 * </p>
 *
 * <p>
 * Typical usage:
 * <pre>{@code
 * String json = JsonCache.getJson("myKey", "data/config.json");
 * }</pre>
 * </p>
 */
public class JsonCache {

    /** Internal cache mapping unique keys to their loaded JSON strings. */
    private static final Map<String, String> cache = new HashMap<>();



    /**
     * Retrieves a JSON string from the cache or loads it from the given classpath resource if not yet cached.
     *
     * @param key          a unique identifier under which the JSON should be cached
     * @param resourcePath the relative path to the resource on the classpath (e.g., {@code config/settings.json})
     * @return the JSON content as a string, or {@code null} if the resource could not be loaded
     * @throws NullPointerException if {@code key} is {@code null}
     */
    public static String getJson(@NotNull String key, String resourcePath) {
        if (cache.containsKey(key)) {
            return cache.get(key);
        } else {
            return loadJson(key, resourcePath);
        }
    }

    /**
     * Loads a JSON file from the classpath, stores it in the internal cache, and returns its content.
     *
     * @param key          the key under which the loaded JSON will be stored
     * @param resourcePath the path to the resource file relative to the classpath root
     * @return the loaded JSON content, or {@code null} if loading failed
     */
    private static String loadJson(String key, String resourcePath) {

        try (InputStream inputStream = JsonCache.class.getClassLoader().getResourceAsStream(resourcePath)) {

            if (Objects.isNull(inputStream)) {
                Logger.logError(ModuleSource.JSON_CACHE, String.format("Resource '%s' not found!", resourcePath));
                return null;
            }

            // Read the resource contents fully into a UTF-8 string
            String json = new String(inputStream.readAllBytes(), StandardCharsets.UTF_8);
            cache.put(key, json); // Cache the result
            return json;

        } catch (IOException e) {
            Logger.logError(ModuleSource.JSON_CACHE, String.format("Could not read from resource '%s'!", resourcePath));
            return null;
        }
    }
}
