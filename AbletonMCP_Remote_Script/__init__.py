# AbletonMCP/init.py
"""The socket and nothing else. Every command goes to handlers.dispatch, which hot-reloads; this file needs a
Live restart for any change, so it stays small (W0.4, 29.11.2026: 22 hard-wired commands and their own main-thread
path used to live here, ahead of every guard in dispatch).

Bump BUILD_ID with every change to this file: script_info reports the constant Live loaded, not the file on disk,
which deploy.sh may have replaced since (critique D).
"""
from __future__ import absolute_import, print_function, unicode_literals

from _Framework.ControlSurface import ControlSurface
import codecs
import json
import re
import socket
import threading
import time
import traceback

from . import handlers

DEFAULT_PORT = 9877
HOST = "localhost"
BUILD_ID = "2026-11-29.w1"  # w1: reload_handlers refused while a job runs or another connection holds the lease
MAX_COMMAND_BYTES = 16 * 1024 * 1024


def create_instance(c_instance):
    """Create and return the AbletonMCP script instance."""
    # Force-reload handler modules so toggling the control surface picks up code changes
    import importlib
    import traceback as _tb
    for submod_name in sorted(handlers.__dict__):
        submod = getattr(handlers, submod_name, None)
        if hasattr(submod, "__file__"):
            try:
                importlib.reload(submod)
            except Exception as _e:
                # Log reload errors instead of silently swallowing them
                try:
                    c_instance.log_message(
                        "Reload error for {0}: {1}\n{2}".format(
                            submod_name, _e, _tb.format_exc()
                        )
                    )
                except Exception:
                    pass
    return AbletonMCP(c_instance)


class FramingError(ValueError):
    """The bytes are not a stream of JSON commands: the connection cannot be trusted after this, so it closes."""


_OUTSIDE = re.compile(r'[{}\[\]"]')
_INSIDE = re.compile(r'["\\]')


class Framer(object):
    """Bytes in, whole commands out (W0.1, 29.11.2026).

    Each recv(8192) chunk used to be decoded on its own, so a character of two to four bytes ("—", "é", the 🎸 of
    "🎸 BASS") split at a chunk's end raised, and the error was answered and the loop went on with the buffer
    desynced for good. Two commands in one recv failed json.loads with "Extra data" for ever. Now the bytes go
    through one incremental UTF-8 decoder, and a scanner that keeps its place across chunks (inside a string or
    not, after a backslash or not, how deep in brackets) cuts out each complete top-level object; what follows it
    waits for the next chunk. A command over MAX_COMMAND_BYTES, bytes that are not UTF-8, or text that is not a
    JSON object raise FramingError."""

    def __init__(self, cap=None):
        self._decoder = codecs.getincrementaldecoder("utf-8")()
        self._cap = cap or MAX_COMMAND_BYTES
        self._parts = []      # decoded text of the command being received
        self._bytes = 0       # its size so far, in bytes
        self._started = False
        self._depth, self._in_string, self._escaped = 0, False, False

    def feed(self, data):
        """The commands that data completes, in order (often none, sometimes several)."""
        self._bytes += len(data)
        if self._bytes > self._cap:
            raise FramingError("a command of more than %d MB" % (self._cap // (1024 * 1024)))
        try:
            text = self._decoder.decode(data)
        except UnicodeDecodeError as e:
            raise FramingError("the bytes are not UTF-8 (%s)" % e)
        commands = []
        while text:
            end = self._scan(text)
            if end is None:
                if self._started:
                    self._parts.append(text)
                break
            self._parts.append(text[:end])
            whole = "".join(self._parts)
            try:
                commands.append(json.loads(whole))
            except ValueError as e:
                raise FramingError("not JSON (%s): %s" % (e, whole[:200]))
            text = text[end:]
            self._parts, self._started = [], False
            self._bytes = len(text.encode("utf-8"))
        if not self._started:
            self._parts, self._bytes = [], 0  # only whitespace between commands
        return commands

    def _scan(self, text):
        """The index just after the object that ends in text, or None; the state carries over to the next text."""
        i, n = 0, len(text)
        while i < n:
            if not self._started:
                c = text[i]
                if c in " \t\r\n":
                    i += 1
                    continue
                if c != "{":
                    raise FramingError("a command is a JSON object; got %r" % text[i:i + 40])
                self._started, self._depth = True, 1
                i += 1
            elif self._in_string:
                if self._escaped:
                    self._escaped = False
                    i += 1
                    continue
                m = _INSIDE.search(text, i)
                if m is None:
                    return None
                i = m.end()
                if m.group() == "\\":
                    self._escaped = True
                else:
                    self._in_string = False
            else:
                m = _OUTSIDE.search(text, i)
                if m is None:
                    return None
                i, c = m.end(), m.group()
                if c == '"':
                    self._in_string = True
                elif c in "{[":
                    self._depth += 1
                else:
                    self._depth -= 1
                    if self._depth == 0:
                        return i
        return None


class AbletonMCP(ControlSurface):
    """AbletonMCP Remote Script for Ableton Live."""

    def __init__(self, c_instance):
        ControlSurface.__init__(self, c_instance)
        self.log_message("AbletonMCP Remote Script initializing...")
        self.build_id = BUILD_ID
        self.server = None
        self.client_threads = []
        self.server_thread = None
        self.running = False
        self._clients_seen = 0
        self._song = self.song()
        self.start_server()
        self.log_message("AbletonMCP initialized, build " + BUILD_ID)
        self.show_message("AbletonMCP: Listening for commands on port " + str(DEFAULT_PORT))

    def disconnect(self):
        self.log_message("AbletonMCP disconnecting...")
        self.running = False
        if self.server:
            try:
                self.server.close()
            except Exception:
                pass
        if self.server_thread and self.server_thread.is_alive():
            self.server_thread.join(1.0)
        for client_thread in self.client_threads[:]:
            if client_thread.is_alive():
                self.log_message("Client thread still alive during disconnect")
        ControlSurface.disconnect(self)
        self.log_message("AbletonMCP disconnected")

    def start_server(self):
        try:
            self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server.bind((HOST, DEFAULT_PORT))
            self.server.listen(5)
            self.running = True
            self.server_thread = threading.Thread(target=self._server_thread)
            self.server_thread.daemon = True
            self.server_thread.start()
            self.log_message("Server started on port " + str(DEFAULT_PORT))
        except Exception as e:
            self.log_message("Error starting server: " + str(e))
            self.show_message("AbletonMCP: Error starting server - " + str(e))

    def _server_thread(self):
        try:
            self.log_message("Server thread started")
            self.server.settimeout(1.0)
            while self.running:
                try:
                    client, address = self.server.accept()
                    self._clients_seen += 1
                    client_id = "c%d" % self._clients_seen  # who holds the write lease, in the gate
                    self.log_message("Connection %s accepted from %s" % (client_id, address))
                    self.show_message("AbletonMCP: Client connected")
                    client_thread = threading.Thread(
                        target=self._handle_client, args=(client, client_id)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    self.client_threads.append(client_thread)
                    self.client_threads = [t for t in self.client_threads if t.is_alive()]
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        self.log_message("Server accept error: " + str(e))
                    time.sleep(0.5)
            self.log_message("Server thread stopped")
        except Exception as e:
            self.log_message("Server thread error: " + str(e))

    def _send(self, client, response):
        client.sendall(json.dumps(response).encode("utf-8"))

    def _handle_client(self, client, client_id=None):
        """Read commands off one connection and answer each in order. A framing error is answered, then the
        connection closes: after it nothing on the stream can be trusted to start where a command starts."""
        self.log_message("Client handler %s started" % client_id)
        client.settimeout(None)
        framer = Framer()
        try:
            while self.running:
                data = client.recv(8192)
                if not data:
                    self.log_message("Client %s disconnected" % client_id)
                    break
                try:
                    commands = framer.feed(data)
                except FramingError as e:
                    self.log_message("Framing error from %s: %s" % (client_id, e))
                    self._send(client, {"status": "error", "message": (
                        "framing: %s. Nothing was run; the connection is closed, connect again." % e)})
                    break
                for command in commands:
                    self.log_message("Received command: " + str(command.get("type", "unknown")))
                    self._send(client, self._process_command(command, client_id))
        except Exception as e:
            self.log_message("Error in client handler: " + str(e))
            self.log_message(traceback.format_exc())
        finally:
            try:
                client.close()
            except Exception:
                pass
            try:
                handlers.dispatch.release(client_id, self)  # its write lease goes with it
            except Exception as e:
                self.log_message("Lease release error: " + str(e))
            self.log_message("Client handler %s stopped" % client_id)

    def _reload_handlers(self):
        """Hot-reload all handler modules without restarting."""
        import importlib
        reloaded = []
        errors = []
        for submod_name in sorted(handlers.__dict__):
            submod = getattr(handlers, submod_name, None)
            if hasattr(submod, "__file__"):
                try:
                    importlib.reload(submod)
                    reloaded.append(submod_name)
                except Exception as e:
                    errors.append({"module": submod_name, "error": str(e)})
                    self.log_message("Reload error for {0}: {1}".format(submod_name, e))
        self.log_message("Reloaded {0} handler modules".format(len(reloaded)))
        self.show_message("AbletonMCP: Reloaded {0} modules".format(len(reloaded)))
        return {"reloaded": reloaded, "errors": errors}

    def _reload_refusal(self, client_id):
        """Why a reload must wait, or None. A reload re-runs the handler modules while a meters run or an automate
        pass still ticks, or while another connection is mid-job with the lease (29.11.2026 review: a reload during
        a meters run left the transport playing and the playhead moved). A dispatch too broken to say is reloaded:
        that is what a reload is for."""
        try:
            job = handlers.dispatch._running_job()
            if job:
                return "Not reloading: %s is running in Live; reload once it ends. Nothing was done." % job
            lease = handlers.policy.lease_view(self)
            holder = lease.get("holder")
            idle_s = handlers.policy.load()["lease_idle_s"]
            if holder is not None and holder != client_id and lease["idle_s"] <= idle_s:
                return ("Not reloading: another connection (%s) holds the write lease (%s since %s, last command "
                        "%.0f s ago). Reload when it is done. Nothing was done." % (
                            holder, lease["job"], lease["since"], lease["idle_s"]))
        except Exception:
            return None
        return None

    def _process_command(self, command, client_id=None):
        """One command -> its response. The gate (safety policy, write lease, the command's real name) comes first
        for everything that reaches Live. Only a reload comes before it: it changes no set, and it must still work
        when a bad deploy broke dispatch, or nothing could repair it without a restart."""
        command_type = command.get("type", "") if isinstance(command, dict) else ""
        params = (command.get("params") if isinstance(command, dict) else None) or {}
        try:
            if command_type in ("reload_handlers", "live_reload_handlers"):
                busy = self._reload_refusal(client_id)
                if busy:
                    return {"status": "error", "message": busy}
                return {"status": "success", "result": self._reload_handlers()}
            command_type, params = handlers.dispatch.gate(command_type, params, client_id, self)
            return handlers.dispatch.run(command_type, params, self._song, self, client_id)
        except Exception as e:
            self.log_message("Error processing command: " + str(e))
            self.log_message(traceback.format_exc())
            return {"status": "error", "message": str(e)}
