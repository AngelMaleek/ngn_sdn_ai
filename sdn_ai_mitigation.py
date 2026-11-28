import csv
import os
import time
import joblib
import pandas as pd

from ryu.app import simple_switch_13
from ryu.controller import ofp_event
from ryu.controller.handler import MAIN_DISPATCHER
from ryu.controller.handler import DEAD_DISPATCHER
from ryu.controller.handler import set_ev_cls
from ryu.lib import hub


class SDNAIController(simple_switch_13.SimpleSwitch13):

    def __init__(self, *args, **kwargs):

        super(SDNAIController, self).__init__(
            *args, **kwargs
        )

        self.datapaths = {}
        self.previous_stats = {}
        self.block_until = {}

        # =========================================
        # 1. Chargement du modele Random Forest
        # =========================================

        self.model = joblib.load("sdn_ai_model.pkl")

        self.features = [
            "packet_count",
            "byte_count",
            "duration",
            "packet_rate",
            "byte_rate"
        ]

        self.logger.info("MODELE RANDOM FOREST CHARGE")

        self.logger.info(
            "CONTROLEUR SDN INTELLIGENT AVEC MITIGATION DEMARRE"
        )

        # =========================================
        # 2. Creation du fichier des predictions
        # =========================================

        self.result_file = "predictions_mitigation.csv"

        if not os.path.exists(self.result_file):

            with open(
                self.result_file, "w", newline=""
            ) as f:

                writer = csv.writer(f)

                writer.writerow([
                    "timestamp",
                    "switch_id",
                    "port",
                    "packet_count",
                    "byte_count",
                    "duration",
                    "packet_rate",
                    "byte_rate",
                    "prediction",
                    "status"
                ])

        self.monitor_thread = hub.spawn(self._monitor)

    # =========================================
    # 3. Gestion de la connexion des switches
    # =========================================

    @set_ev_cls(
        ofp_event.EventOFPStateChange,
        [MAIN_DISPATCHER, DEAD_DISPATCHER]
    )
    def state_change_handler(self, ev):

        datapath = ev.datapath

        if ev.state == MAIN_DISPATCHER:

            self.datapaths[datapath.id] = datapath

            self.logger.info(
                "Switch connected: %s",
                datapath.id
            )

        elif ev.state == DEAD_DISPATCHER:

            self.datapaths.pop(datapath.id, None)

            self.block_until.pop(datapath.id, None)

            for key in list(self.previous_stats):

                if key[0] == datapath.id:

                    del self.previous_stats[key]

    # =========================================
    # 4. Surveillance toutes les 2 secondes
    # =========================================

    def _monitor(self):

        while True:

            for datapath in list(
                self.datapaths.values()
            ):

                parser = datapath.ofproto_parser

                request = parser.OFPPortStatsRequest(
                    datapath,
                    0,
                    datapath.ofproto.OFPP_ANY
                )

                datapath.send_msg(request)

            hub.sleep(2)

    # =========================================
    # 5. Reception des statistiques OpenFlow
    # =========================================

    @set_ev_cls(
        ofp_event.EventOFPPortStatsReply,
        MAIN_DISPATCHER
    )
    def port_stats_reply_handler(self, ev):

        datapath = ev.msg.datapath

        current_time = time.monotonic()

        for stat in ev.msg.body:

            # Ignorer les ports reserves

            if stat.port_no >= datapath.ofproto.OFPP_MAX:

                continue

            key = (datapath.id, stat.port_no)

            packets = stat.rx_packets

            bytes_count = stat.rx_bytes

            previous = self.previous_stats.get(key)

            self.previous_stats[key] = (
                packets,
                bytes_count,
                current_time
            )

            if previous is None:

                continue

            old_packets, old_bytes, old_time = previous

            packet_count = packets - old_packets

            byte_count = bytes_count - old_bytes

            duration = current_time - old_time

            if duration <= 0:

                continue

            if packet_count < 0 or byte_count < 0:

                continue

            # Ignorer les ports sans trafic

            if packet_count == 0:

                continue

            packet_rate = packet_count / duration

            byte_rate = byte_count / duration

            # =====================================
            # 6. Preparation des caracteristiques
            # =====================================

            data = pd.DataFrame([[

                packet_count,
                byte_count,
                round(duration, 4),
                round(packet_rate, 4),
                round(byte_rate, 4)

            ]], columns=self.features)

            # =====================================
            # 7. Prediction Random Forest
            # =====================================

            prediction = int(
                self.model.predict(data)[0]
            )

            # =====================================
            # 8. Interpretation des predictions
            # =====================================

            if prediction == 0:

                status = "NORMAL"

                self.logger.info(
                    "[NORMAL] Port %s | %.2f pkt/s",
                    stat.port_no,
                    packet_rate
                )

            else:

                status = "ANOMALIE"

                self.logger.warning(
                    "[ALERTE IA] Anomalie detectee "
                    "sur le port %s | %.2f pkt/s",
                    stat.port_no,
                    packet_rate
                )

                # Mitigation limitee a h3
                # dans notre topologie experimentale

                if datapath.id == 1 and stat.port_no == 3:

                    if self.block_traffic(datapath):

                        status = "DROP_REQUESTED"

                    else:

                        status = "DROP_REQUEST_ACTIVE"

            # =====================================
            # 9. Sauvegarde des predictions
            # =====================================

            with open(
                self.result_file, "a", newline=""
            ) as f:

                writer = csv.writer(f)

                writer.writerow([

                    time.strftime("%Y-%m-%d %H:%M:%S"),
                    datapath.id,
                    stat.port_no,
                    packet_count,
                    byte_count,
                    round(duration, 4),
                    round(packet_rate, 4),
                    round(byte_rate, 4),
                    prediction,
                    status

                ])

    # =========================================
    # 10. Mitigation automatique avec OpenFlow
    # =========================================

    def block_traffic(self, datapath):

        now = time.monotonic()

        # Eviter l'envoi repetitif de la regle

        if now < self.block_until.get(datapath.id, 0):

            return False

        parser = datapath.ofproto_parser

        ofproto = datapath.ofproto

        # Identification du trafic a filtrer
        # Requetes ICMP de h3 vers h2

        match = parser.OFPMatch(

            in_port=3,
            eth_type=0x0800,
            ipv4_src="10.0.0.3",
            ipv4_dst="10.0.0.2",
            ip_proto=1,
            icmpv4_type=8

        )

        # Creation de la regle DROP temporaire

        flow_mod = parser.OFPFlowMod(

            datapath=datapath,
            command=ofproto.OFPFC_ADD,
            priority=100,
            match=match,
            idle_timeout=0,
            hard_timeout=60,
            instructions=[]

        )

        # Envoi de la regle au commutateur

        datapath.send_msg(flow_mod)

        self.block_until[datapath.id] = now + 60

        self.logger.warning(
            "[MITIGATION] Regle DROP envoyee "
            "pour h3 pendant 60 secondes"
        )

        return True