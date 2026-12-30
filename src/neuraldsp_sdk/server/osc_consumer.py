from pathlib import Path

from pythonosc import osc_server
from pythonosc.dispatcher import Dispatcher
from neuraldsp_sdk.utils.io import serialize_to_json

import mido
import logging
import time

DEFAULT_MIDI_OUTPUT_PATH = Path("outputs/osc_midi_session.jsonl")

# Wire schema sent by the Max/DAW-side patch: ("midievent", status, data1, data2)
MIDI_EVENT_TYPE_TAG = "midievent"

class OSCConsumer:
    """OSC Consumer class which ingests OSC data over UDP."""

    def __init__(self, t0=None, ip="127.0.0.1", port=7400, midi_output_path: str | Path = DEFAULT_MIDI_OUTPUT_PATH):
        if not t0:
            raise ValueError(f"Initial time (ns) needs to be recorded for event alignment")

        self.t0 = t0

        self.dispatcher = Dispatcher()
        self.dispatcher.map("/midi", self._ingest_midi)
        self.dispatcher.map("/save_midi", self._save_midi)

        self.ip = ip
        self.port = port
        self.midi_output_path = Path(midi_output_path)

        self.midi_events = []

        self.logger = logging.getLogger(__name__)

    def start_session(self) -> None:
        server = osc_server.ThreadingOSCUDPServer((self.ip, self.port), self.dispatcher)
        self.logger.debug(f"Serving on {server.server_address}")
        server.serve_forever()

    def _ingest_midi(self, address: str, *args) -> None:
        """Handle a `/midi` OSC message.

        Expected args: ("midievent", status, data1, data2), where status,
        data1, and data2 are ints in range 0-255 forming one raw MIDI
        message (e.g. a note-on/note-off triplet). Anything that doesn't
        match this shape is logged and dropped.
        """
        if len(args) != 4 or args[0] != MIDI_EVENT_TYPE_TAG:
            self.logger.debug(
                f"Ignoring malformed /midi message, expected "
                f"('{MIDI_EVENT_TYPE_TAG}', status, data1, data2), got {args}"
            )
            return

        midi_bytes = args[1:]
        if not all(isinstance(b, int) and 0 <= b <= 255 for b in midi_bytes):
            self.logger.debug(f"Ignoring /midi message with out-of-range byte values: {midi_bytes}")
            return

        try:
            message = mido.parser.parse(midi_bytes)
        except (ValueError, IndexError) as e:
            self.logger.debug(f"Failed to parse MIDI bytes {midi_bytes}: {e}")
            return

        if message is None:
            self.logger.debug(f"No complete MIDI message found in bytes {midi_bytes}")
            return

        midi_dict = message.dict()
        midi_dict["time_ns"] = time.perf_counter_ns() - self.t0

        self.midi_events.append(midi_dict)

    def _save_midi(self, address: str, *args) -> None:
        output_path = args[0] if args else self.midi_output_path
        serialize_to_json(events=self.midi_events, output_path=output_path)
        self.logger.debug(f"Saved {len(self.midi_events)} MIDI event(s) to {output_path}")


def main():
    logging.basicConfig(level=logging.DEBUG, format="%(levelname)s: %(message)s")
    MIDI_control_consumer = OSCConsumer(t0=time.perf_counter_ns())
    MIDI_control_consumer.start_session()

if __name__ == "__main__":
    main()