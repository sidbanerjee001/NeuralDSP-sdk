import logging
import time

from neuraldsp_sdk.server.osc_consumer import OSCConsumer


class Session:
    """Top-level orchestrator that owns the SDK's data-ingest consumers."""

    def __init__(self, osc_ip="127.0.0.1", osc_port=7400):
        self.logger = logging.getLogger(__name__)
        self.t0 = time.perf_counter_ns()
        self.osc_consumer = OSCConsumer(t0=self.t0, ip=osc_ip, port=osc_port)

    def start_osc_ingest(self):
        print(f"Starting OSC Consumer; listening on ip: {self.osc_consumer.ip} on port: {self.osc_consumer.port}")
        self.osc_consumer.start_session()

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(levelname)s: %(message)s")
    session = Session()

    session.start_osc_ingest()