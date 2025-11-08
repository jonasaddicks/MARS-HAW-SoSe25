package server.rest;

import app.Application;
import config.ConfigKey;
import io.javalin.Javalin;
import util.files.JsonCache;
import util.logging.Logger;
import util.logging.ModuleSource;

import java.nio.file.Paths;
import java.util.Objects;

import static config.ConfigManager.APPLICATION_PROPERTIES;

/**
 * REST server that exposes endpoints for accessing camera projection matrices,
 * available camera configurations, and triggering application shutdown.
 *
 * <p>The server is implemented using the Javalin framework and reads the
 * listening port from the configuration system.</p>
 *
 * <p>All REST calls are logged and return cached JSON responses,
 * served via {@link JsonCache}.</p>
 */
public class RestServer {

    /** Singleton instance of the Javalin app. */
    private static Javalin app;



    /**
     * Starts the REST server using the port defined in {@link ConfigKey#PORT_CALIBRATION}.
     * All endpoints are registered during initialization.
     */
    public static void startServer() {
        app = Javalin.create(javalinConfig -> {
            // Optionally configure Javalin here (e.g. CORS, error handlers, etc.)
        });

        registerRoutes();
        app.start(APPLICATION_PROPERTIES.getInt(ConfigKey.PORT_CALIBRATION));
        Logger.logInfo(ModuleSource.REST_SERVER, "REST server started.");
    }

    /**
     * Stops the REST server if it is running.
     */
    public static void stopServer() {
        if (app != null) {
            app.stop();
        }
        Logger.logInfo(ModuleSource.REST_SERVER, "REST server shutdown.");
    }



    /**
     * Registers all available REST routes.
     *
     * <ul>
     *     <li>{@code GET /client/{clientId}/sensor/{sensorId}/projection-matrix} – Returns projection matrix JSON for a specific client and sensor.</li>
     *     <li>{@code GET /clients} – Returns a list of available cameras.</li>
     *     <li>{@code POST /shutdown} – Triggers application shutdown.</li>
     * </ul>
     */
    private static void registerRoutes() {

        // GET projection matrices for a given client and sensor
        app.get("/client/{clientId}/sensor/{sensorId}/projection-matrix", ctx -> {
            String clientId = ctx.pathParam("clientId");
            String sensorId = ctx.pathParam("sensorId");
            Logger.logInfo(ModuleSource.REST_SERVER, String.format("Registered REST call to '%s' with parameter clientId:'%s' and sensorId:'%s'.", ctx.fullUrl(), clientId, sensorId));

            String json = JsonCache.getJson(String.format("camera%sJsonKey", clientId), Paths.get("cameras", "projectionMatrices", String.format("camera%s.json", clientId)).toString());
            if (Objects.isNull(json)) {
                Logger.logWarning(ModuleSource.REST_SERVER, "Could not load projection matrix -> Returning 404.");
                ctx.status(404).result("Object not found.");
                return;
            }
            ctx.contentType("application/json");
            ctx.result(json);
        });

        // GET list of all available cameras
        app.get("/clients", ctx -> {
            Logger.logInfo(ModuleSource.REST_SERVER, String.format("Registered REST call to '%s'.", ctx.fullUrl()));

            String json = JsonCache.getJson("camerasJsonKey", Paths.get("cameras", "cameras.json").toString());
            if (Objects.isNull(json)) {
                Logger.logWarning(ModuleSource.REST_SERVER, "Could not load available cameras -> Returning 404.");
                ctx.status(404).result("Object not found.");
                return;
            }
            ctx.contentType("application/json");
            ctx.result(json);
        });

        // POST to gracefully shut down the application
        app.post("/shutdown", ctx -> {
            Logger.logInfo(ModuleSource.REST_SERVER, String.format("Registered REST call to '%s'.", ctx.fullUrl()));

            Application.shutdown();
        });
    }
}
