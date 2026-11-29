"""AbletonConnection: socket client for the Ableton Remote Script."""

import json
import logging
import socket
from dataclasses import dataclass
from typing import Any, Dict

LEASE_WAIT_S = 45.0   # the lease frees after 30 s without a command
LEASE_RETRY_S = 3.0

logger = logging.getLogger("AbletonMCPServer")


class AbletonError(Exception):
    """Live answered, with an error: its message, word for word. The connection stays up."""


class NotSent(ConnectionError):
    """The command never reached Live: no socket, the send failed, or Live closed the socket before a single byte
    of an answer (a stale socket after Live restarted). Safe to send again on a fresh connection."""


class NotFinished(TimeoutError):
    """Live sent part of an answer and then nothing until the wait ran out: the job is not finished (29.11.2026:
    this read as "Incomplete JSON" and then "Is Live open…", while Live was busy writing a big reply)."""


@dataclass
class AbletonConnection:
    host: str
    port: int
    sock: socket.socket = None
    info: dict = None  # script_info from the handshake; {} when the Remote Script predates it

    def connect(self) -> bool:
        """Connect to the Ableton Remote Script socket server."""
        if self.sock:
            return True
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            logger.info(f"Connected to Ableton at {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Ableton: {str(e)}")
            self.sock = None
            return False

    def disconnect(self) -> None:
        """Disconnect from the Ableton Remote Script."""
        if self.sock:
            try:
                self.sock.close()
            except Exception as e:
                logger.error(f"Error disconnecting from Ableton: {str(e)}")
            finally:
                self.sock = None

    def receive_full_response(self, sock: socket.socket, buffer_size: int = 8192, timeout: float = 15.0) -> bytes:
        """Receive the complete response, potentially in multiple chunks. A timeout raises: socket.timeout with
        nothing read, NotFinished with part of an answer read (never a half reply passed on as an answer)."""
        chunks = []
        sock.settimeout(timeout)
        while True:
            try:
                chunk = sock.recv(buffer_size)
            except socket.timeout:
                if not chunks:
                    raise
                got = sum(len(c) for c in chunks)
                logger.warning(f"Socket timeout after {got} bytes of a reply")
                raise NotFinished(got)
            if not chunk:
                if not chunks:
                    raise NotSent("Live closed the connection before answering")
                raise ConnectionError("Live closed the connection in the middle of its answer")
            chunks.append(chunk)
            data = b"".join(chunks)
            try:
                json.loads(data.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue  # a reply split mid-object or mid-character: read on
            logger.info(f"Received complete response ({len(data)} bytes)")
            return data

    def handshake(self) -> dict:
        """Ask the Remote Script what it runs (script_info: build, its timeout table, ...) and keep it as info.
        A script from before the handshake answers "Unknown command": info is {} and callers fall back."""
        try:
            self.info = self.send_command("script_info", {}, timeout=5.0) or {}
        except AbletonError:
            self.info = {}
        return self.info

    def send_command(self, command_type: str, params: Dict[str, Any] = None, timeout: float = None) -> Dict[str, Any]:
        """Send one command. A refusal because another connection holds the write lease is waited out (29.11.2026:
        `dj produce record` and `checklist` died on it while the MCP server held the lease, which frees after 30 s
        idle). The refusal guarantees nothing was done, so resending is safe; other errors raise at once."""
        import time
        deadline = time.time() + LEASE_WAIT_S
        while True:
            try:
                return self._send_once(command_type, params, timeout)
            except AbletonError as e:
                if "holds the write lease" not in str(e) or time.time() >= deadline:
                    raise
                logger.info("Live is busy (write lease held elsewhere); retrying in %.0f s", LEASE_RETRY_S)
                time.sleep(LEASE_RETRY_S)

    def _send_once(self, command_type: str, params: Dict[str, Any] = None, timeout: float = None) -> Dict[str, Any]:
        """Send a command to Ableton and return the response; wait up to ``timeout`` seconds for it."""
        if not self.sock and not self.connect():
            raise NotSent("Not connected to Ableton")
        command = {"type": command_type, "params": params or {}}
        is_modifying_command = command_type in [
            "create_midi_track", "create_audio_track", "set_track_name",
            "create_clip", "add_notes_to_clip", "set_clip_name",
            "set_tempo", "fire_clip", "stop_clip", "set_device_parameter",
            "start_playback", "stop_playback", "load_instrument_or_effect",
            "arm_track", "disarm_track", "set_arrangement_overdub",
            "start_arrangement_recording", "stop_arrangement_recording",
            "set_loop_start", "set_loop_end", "set_loop_length", "set_playback_position",
            "create_scene", "delete_scene", "duplicate_scene", "trigger_scene", "set_scene_name",
            "set_track_color", "set_clip_color",
            "quantize_clip", "transpose_clip", "duplicate_clip",
            "group_tracks", "set_track_volume", "set_track_pan", "set_track_mute", "set_track_solo",
            "load_audio_sample", "set_warp_mode", "set_clip_warp", "set_clip_source_bpm",
            "crop_clip", "reverse_clip",
            "set_clip_loop_points", "set_clip_start_marker", "set_clip_end_marker", "set_track_send",
            "copy_clip_to_arrangement", "create_automation", "clear_automation",
            "delete_time", "duplicate_time", "insert_silence", "create_locator",
            "delete_clip", "set_metronome", "tap_tempo", "set_macro_value", "capture_midi", "apply_groove",
            "freeze_track", "unfreeze_track", "export_track_audio",
            "create_return_track", "delete_track", "duplicate_track", "set_track_arm",
            "set_chain_device_parameter",
            "delete_device", "delete_chain_device",
            "set_return_track_name", "load_on_return_track",
            "switch_to_view", "record_arrangement_clip",
        ]
        wait = timeout or 15.0  # what receive_full_response always waited
        logger.info(f"Sending command: {command_type} with params: {str(params)[:300]}")
        try:
            self.sock.sendall(json.dumps(command).encode("utf-8"))
        except OSError as e:
            logger.error(f"Send failed: {str(e)}")
            self.disconnect()
            raise NotSent(f"sending {command_type} failed: {e}") from e
        try:
            logger.info("Command sent, waiting for response...")
            if is_modifying_command:
                import time
                time.sleep(0.1)
            self.sock.settimeout(wait)
            response_data = self.receive_full_response(self.sock, timeout=wait)
            logger.info(f"Received {len(response_data)} bytes of data")
            response = json.loads(response_data.decode("utf-8"))
            logger.info(f"Response parsed, status: {response.get('status', 'unknown')}")
            if response.get("status") == "error":
                logger.error(f"Ableton error: {response.get('message')}")
                raise AbletonError(response.get("message", "Unknown error from Ableton"))
            if is_modifying_command:
                import time
                time.sleep(0.1)
            return response.get("result", {})
        except AbletonError:
            raise
        except NotSent:
            self.disconnect()
            raise
        except NotFinished as e:
            self.disconnect()  # a late reply must not be read as the next command's
            raise NotFinished(f"{command_type} not finished: Live sent {e.args[0]} bytes of its answer, then nothing "
                              f"for {wait:g} s. It may still be finishing it; read the state before retrying.") from e
        except socket.timeout:
            logger.error("Socket timeout while waiting for response from Ableton")
            self.disconnect()  # a late reply must not be read as the next command's
            raise TimeoutError(f"{command_type} not finished: Live did not answer within {wait:g} s. It may still be "
                               "finishing it; read the state before retrying.")
        except (ConnectionError, BrokenPipeError, ConnectionResetError) as e:
            logger.error(f"Socket connection error: {str(e)}")
            self.disconnect()
            raise ConnectionError(f"Connection to Ableton lost: {str(e)}") from e
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response from Ableton: {str(e)}")
            self.disconnect()
            raise Exception(f"Invalid response from Ableton: {str(e)}")
        except Exception as e:
            logger.error(f"Error communicating with Ableton: {str(e)}")
            self.disconnect()
            raise Exception(f"Communication error with Ableton: {str(e)}")


def open_connection(host: str = "localhost", port: int = 9877) -> AbletonConnection:
    """A fresh, proven connection: connect, read the tempo on Live's main thread, then the handshake.

    29.11.2026 (W1.2f): the health check was a 0-byte send and the proof a get_session_info, which the Remote
    Script answers on its socket thread. Neither shows that Live's main thread, where every job runs, answers.
    Raises NotSent when Live is not there."""
    conn = AbletonConnection(host=host, port=port)
    if not conn.connect():
        raise NotSent(f"nothing listens on {host}:{port}")
    try:
        conn.send_command("lom_get", {"path": "tempo"})
        conn.handshake()
    except Exception:
        conn.disconnect()
        raise
    return conn
