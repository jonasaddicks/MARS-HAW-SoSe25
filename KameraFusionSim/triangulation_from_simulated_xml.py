import zmq
import json
import numpy as np
import cv2
from itertools import combinations
import xml.etree.ElementTree as ET

class TriangulationBVHRelay:
    """
    Diese Klasse empfängt 2D-Bildpunktdaten von zwei Kameras über ZeroMQ,
    trianguliert daraus einen 3D-Punkt und sendet das Ergebnis wieder über ZeroMQ.
    Kamera-Parameter werden aus einer XML-Datei geladen.
    """

    def __init__(self, xml_path, recv_port=5556, send_port=5555):
        """
        Initialisiert das Relay-Modul mit Kamera-XML und ZeroMQ-Konfiguration.

        :param xml_path: Pfad zur XML-Datei mit Kameraparametern
        :param recv_port: Port, auf dem 2D-Daten empfangen werden (SUB)
        :param send_port: Port, über den triangulierte 3D-Daten gesendet werden (PUB)
        """
        self.xml_path = xml_path
        self.recv_port = recv_port
        self.send_port = send_port
        self.frames = []

        # ZeroMQ-Setup
        self.context = zmq.Context()
        self.receiver = self.context.socket(zmq.SUB)
        self.receiver.connect(f"tcp://localhost:{recv_port}")
        self.receiver.setsockopt_string(zmq.SUBSCRIBE, "")  # Alle Nachrichten empfangen

        self.publisher = self.context.socket(zmq.PUB)
        self.publisher.bind(f"tcp://*:{send_port}")

        # Kamera-Parameter laden
        self.Ks = {}
        self.Ps = {}
        self.load_camera_parameters()

    def extract_matrix(self, root, tag):
        """
        Extrahiert eine Matrix aus der XML anhand des gegebenen Tags.

        :param root: XML-Wurzelelement
        :param tag: Tag-Name der Matrix (z. B. 'camera_matrix_0')
        :return: NumPy-Array der Matrix
        """
        elem = root.find(tag)
        rows = int(elem.find("rows").text)
        cols = int(elem.find("cols").text)
        raw_data = elem.find("data").text
        cleaned_data = raw_data.replace("\\", "").strip()
        data = list(map(float, cleaned_data.split()))
        return np.array(data).reshape((rows, cols))

    def load_camera_parameters(self):
        """
        Liest alle Kamera-Matrizen und -Posen aus der XML-Datei
        und berechnet die jeweilige Projektionsmatrix P = K * [R | t]
        """
        tree = ET.parse(self.xml_path)
        root = tree.getroot()

        camera_tags = [elem.tag for elem in root if elem.tag.startswith("camera_matrix_")]
        self.n_cameras = len(camera_tags)

        for cam_id in range(self.n_cameras):
            K = self.extract_matrix(root, f"camera_matrix_{cam_id}")
            pose = self.extract_matrix(root, f"camera_pose_{cam_id}")
            R = pose[:3, :3]
            t = pose[:3, 3].reshape((3, 1))
            Rt = np.hstack((R, t))
            P = K @ Rt

            self.Ks[cam_id] = K
            self.Ps[cam_id] = P

    def triangulate_from_two_views(self, x1, x2, cam1, cam2):
        """
        Trianguliert einen 3D-Punkt aus zwei 2D-Bildpunkten mit den gegebenen Kameras.

        :param x1: 2D-Punkt aus Kamera cam1 [u,v]
        :param x2: 2D-Punkt aus Kamera cam2 [u,v]
        :param cam1: Kamera-ID 1
        :param cam2: Kamera-ID 2
        :return: rekonstruierter 3D-Punkt (Liste mit 3 Werten)
        """
        P1 = self.Ps[cam1]
        P2 = self.Ps[cam2]

        x1_cv = np.array(x1).reshape(2, 1)
        x2_cv = np.array(x2).reshape(2, 1)

        X_recon_h = cv2.triangulatePoints(P1, P2, x1_cv, x2_cv)
        X_recon = X_recon_h[:3] / X_recon_h[3]
        return X_recon.flatten().tolist()

    def listen_and_process(self):
        """
        Startet die Hauptschleife: empfängt 2D-Daten über ZeroMQ, trianguliert den 3D-Punkt
        und sendet das Ergebnis zurück an angeschlossene Clients.
        """
        print("[INFO] Warte auf eingehende 2D-Daten...")
        frame_idx = 0

        try:
            while True:
                msg = self.receiver.recv_string()
                data = json.loads(msg)

                # Erwartet: {"frame": 0, "cam1": 0, "cam2": 1, "x1": [u,v], "x2": [u,v]}
                fused_3d = self.triangulate_from_two_views(data["x1"], data["x2"], data["cam1"], data["cam2"])

                print(f"[EINGANG] Frame {data['frame']} von Kamera {data['cam1']}+{data['cam2']} → 3D: {fused_3d}")

                result = {
                    "frame": frame_idx,
                    "fused_point": fused_3d
                }
                self.publisher.send_string(json.dumps(result))
                frame_idx += 1
        except KeyboardInterrupt:
            print("[INFO] Beendet durch Benutzer")
        finally:
            self.receiver.close()
            self.publisher.close()
            self.context.term()
