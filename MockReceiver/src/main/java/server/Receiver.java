package server;

import config.ConfigKey;
import logging.Logger;
import logging.ModuleSource;
import org.zeromq.SocketType;
import org.zeromq.ZContext;
import org.zeromq.ZMQ;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Objects;

import static config.ConfigManager.APPLICATION_PROPERTIES;

/**
 * Empfängt Dateien über ZeroMQ SUB-Socket und speichert sie.
 */
public class Receiver {

    private ZContext context;
    private ZMQ.Socket socket;

    /**
     * Konstruktor, der den SUB Socket initialisiert und verbindet.
     */
    public Receiver() {
        initialize();
    }

    /**
     * Initialisiert den SUB Socket und verbindet sich zum Publisher.
     */
    private void initialize() {
        String hostname = APPLICATION_PROPERTIES.getString(ConfigKey.HOST);
        int fusionPort = APPLICATION_PROPERTIES.getInt(ConfigKey.PORT_FUSION);
        String endpoint = String.format("tcp://%s:%d", hostname, fusionPort);

        context = new ZContext();
        socket = context.createSocket(SocketType.SUB);
        socket.setLinger(0);
        socket.connect(endpoint);
        socket.subscribe("".getBytes(StandardCharsets.UTF_8));  // Alle Nachrichten abonnieren

        Logger.logInfo(ModuleSource.RECEIVER, "Receiver verbunden mit " + endpoint);
    }

    /**
     * Empfangsschleife, die Daten empfängt und speichert oder ausgibt.
     */
    public void performTask() {
        try {
            while (!Thread.currentThread().isInterrupted()) {
                byte[] data = socket.recv(0);
                if (data == null) continue;

                String content = new String(data, StandardCharsets.UTF_8);
                Logger.logInfo(ModuleSource.RECEIVER, "Daten empfangen (" + content.length() + " Zeichen)");

                System.out.println("Datei:\n" + content);
            }
        } catch (Exception e) {
            Logger.logError(ModuleSource.RECEIVER, "Fehler im Empfangsprozess: " + e.getMessage());
        } finally {
            shutdown();
        }
    }

    /**
     * Schließt Socket und Kontext.
     */
    public void shutdown() {
        if (Objects.nonNull(socket)) {
            socket.close();
        }
        if (Objects.nonNull(context)) {
            context.close();
        }
        Logger.logInfo(ModuleSource.RECEIVER, "Receiver heruntergefahren.");
    }
}
