import csv
import os
import time

from ryu.app import simple_switch_13
from ryu.controller import ofp_event
from ryu.controller.handler import MAIN_DISPATCHER
from ryu.controller.handler import DEAD_DISPATCHER
from ryu.controller.handler import set_ev_cls
from ryu.lib import hub


class SDNMonitor(simple_switch_13.SimpleSwitch13):

    def __init__(self, *args, **kwargs):
        super(SDNMonitor, self).__init__(*args, **kwargs)

        self.datapaths = {}
        self.previous_stats = {}
        self.dataset = "dataset_sdn.csv"

        # Creation du fichier CSV
        if not os.path.exists(self.dataset):
            with open(self.dataset, "w", newline="") as f:
                writer = csv.writer(f)

                writer.writerow([
                    "timestamp",
                    "switch_id",
                    "port",
                    "packet_count",
                    "byte_count",
                    "duration",
                    "packet_rate",
                    "byte_rate"
                ])

        self.monitor_thread = hub.spawn(self._monitor)

        self.logger.info("SDN MONITOR STARTED")

    # Gestion de la connexion du switch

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

            for key in list(self.previous_stats):
                if key[0] == datapath.id:
                    del self.previous_stats[key]

    # Surveillance toutes les 2 secondes

    def _monitor(self):

        while True:

            for datapath in list(self.datapaths.values()):
                self._request_stats(datapath)

            hub.sleep(2)

    # Demande des statistiques OpenFlow

    def _request_stats(self, datapath):

        parser = datapath.ofproto_parser
        ofproto = datapath.ofproto

        request = parser.OFPPortStatsRequest(
            datapath,
            0,
            ofproto.OFPP_ANY
        )

        datapath.send_msg(request)

    # Reception des statistiques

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

            packet_rate = packet_count / duration
            byte_rate = byte_count / duration

            # Enregistrement dans le fichier CSV

            with open(self.dataset, "a", newline="") as f:

                writer = csv.writer(f)

                writer.writerow([
                    time.strftime("%Y-%m-%d %H:%M:%S"),
                    datapath.id,
                    stat.port_no,
                    packet_count,
                    byte_count,
                    round(duration, 4),
                    round(packet_rate, 4),
                    round(byte_rate, 4)
                ])

            self.logger.info(
                "Switch: %s | Port: %s | Packets: %s | "
                "Bytes: %s | Rate: %.2f pkt/s",
                datapath.id,
                stat.port_no,
                packet_count,
                byte_count,
                packet_rate
            )