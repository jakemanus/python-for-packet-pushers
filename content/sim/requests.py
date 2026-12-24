"""A pretend `requests`, so lessons can call network APIs from a phone with no network.

It copies the small part of the real library the course teaches: same names, same arguments, same
exceptions. Behind it are three pretend services: a network controller with paged JSON, Arista eAPI on
the leaves, and RESTCONF on core1. Every run starts fresh, and changes last until the run ends.
Standard library only: this file also runs in the browser's Python.
"""
import json as _json
import types as _types
from urllib.parse import parse_qs as _parse_qs
from urllib.parse import urlencode as _urlencode
from urllib.parse import urlsplit as _urlsplit

TOKEN = "lab-token"
LOGIN = ("netops", "lab123")


class RequestException(OSError):
    """Anything that goes wrong in a request."""

    def __init__(self, *args, response=None):
        super().__init__(*args)
        self.response = response


class HTTPError(RequestException):
    """raise_for_status() found a 4xx or 5xx answer."""


class ConnectionError(RequestException):
    """No connection could be made."""


class Timeout(RequestException):
    """No answer in time."""


class ConnectTimeout(ConnectionError, Timeout):
    """No connection in time."""


class ReadTimeout(Timeout):
    """Connected, but no answer in time."""


class JSONDecodeError(RequestException, ValueError):
    """The answer isn't JSON."""


exceptions = _types.SimpleNamespace(
    RequestException=RequestException, HTTPError=HTTPError, ConnectionError=ConnectionError, Timeout=Timeout,
    ConnectTimeout=ConnectTimeout, ReadTimeout=ReadTimeout, JSONDecodeError=JSONDecodeError,
)

_REASONS = {200: "OK", 204: "No Content", 400: "Bad Request", 401: "Unauthorized", 404: "Not Found", 405: "Method Not Allowed",
            415: "Unsupported Media Type", 503: "Service Unavailable"}


class Response:
    def __init__(self, status_code, body, url, content_type="application/json"):
        self.status_code, self.url = status_code, url
        self.reason = _REASONS[status_code]
        self.text = body if isinstance(body, str) else _json.dumps(body)
        self.headers = {"Content-Type": content_type}

    @property
    def ok(self):
        return self.status_code < 400

    def json(self):
        try:
            return _json.loads(self.text)
        except ValueError as exc:
            raise JSONDecodeError(str(exc), response=self) from None

    def raise_for_status(self):
        if not self.ok:
            kind = "Client" if self.status_code < 500 else "Server"
            raise HTTPError(f"{self.status_code} {kind} Error: {self.reason} for url: {self.url}", response=self)

    def __repr__(self):
        return f"<Response [{self.status_code}]>"


# ------------------------------------------------------------------ the pretend network
def _device(name, role, site, status, mgmt_ip):
    return {"name": name, "role": role, "site": site, "status": status, "mgmt_ip": mgmt_ip, "os_version": "4.32.1F"}


_DEVICES = [
    _device("spine1", "spine", "dc1", "active", "10.0.0.1"),
    _device("leaf1", "leaf", "dc1", "active", "10.0.0.11"),
    _device("leaf2", "leaf", "dc1", "active", "10.0.0.12"),
    _device("leaf3", "leaf", "dc1", "active", "10.0.0.13"),
    _device("leaf4", "leaf", "dc2", "planned", None),
    _device("oob1", "oob", "dc2", "active", "10.2.0.5"),
    _device("spine2", "spine", "dc2", "active", "10.2.0.1"),
]
_EAPI = {
    "leaf1": {"version": "4.32.1F", "ports": {"Ethernet1": ("spine1-uplink", "connected"), "Ethernet2": ("spine2-uplink", "connected"),
                                              "Ethernet3": ("server-a", "connected"), "Ethernet4": ("server-b", "notconnect")}},
    "leaf2": {"version": "4.30.5M", "ports": {"Ethernet1": ("spine1-uplink", "connected"), "Ethernet2": ("spine2-uplink", "notconnect"),
                                              "Ethernet3": ("server-c", "connected"), "Ethernet4": ("printer", "connected")}},
}
_RESTCONF = {
    "GigabitEthernet1": {"description": "to spine1", "enabled": True},
    "GigabitEthernet2": {"description": "", "enabled": True},
    "GigabitEthernet3": {"description": "old lab link", "enabled": False},
}


def _controller(method, url, parts, headers, auth, body):
    if parts.path == "/api/status":
        return Response(200, {"status": "ok", "version": "2.4.1", "devices": {"total": len(_DEVICES), "active": sum(d["status"] == "active" for d in _DEVICES)}}, url)
    if parts.path == "/api/reports":
        return Response(503, {"detail": "Reports are being rebuilt."}, url)
    if headers.get("authorization") != f"Token {TOKEN}":
        return Response(401, {"detail": "Authentication credentials were not provided or are wrong."}, url)
    if method != "GET":
        return Response(405, {"detail": f"Method {method} not allowed."}, url)
    if parts.path == "/api/devices":
        query = {k: v[0] for k, v in _parse_qs(parts.query).items()}
        found = [d for d in _DEVICES if all(d[k] == query[k] for k in ("name", "role", "site", "status") if k in query)]
        limit, offset = int(query.get("limit", 3)), int(query.get("offset", 0))
        more = offset + limit < len(found)
        next_url = f"https://{parts.netloc}{parts.path}?" + _urlencode({**query, "limit": limit, "offset": offset + limit})
        return Response(200, {"count": len(found), "next": next_url if more else None, "results": found[offset:offset + limit]}, url)
    if parts.path.startswith("/api/devices/"):
        for d in _DEVICES:
            if d["name"] == parts.path.rsplit("/", 1)[1]:
                return Response(200, d, url)
    return Response(404, {"detail": "Not found."}, url)


def _eapi(host, method, url, parts, headers, auth, body):
    if parts.path != "/command-api":
        return Response(404, "Not found", url, "text/html")
    if auth != LOGIN:
        return Response(401, "Unauthorized", url, "text/html")
    if method != "POST":
        return Response(405, "Method not allowed", url, "text/html")
    cmds = ((body or {}).get("params") or {}).get("cmds")
    if (body or {}).get("method") != "runCmds" or not isinstance(cmds, list):
        return Response(200, {"jsonrpc": "2.0", "id": (body or {}).get("id"), "error": {"code": -32600, "message": "Invalid request"}}, url)
    data, results = _EAPI[host], []
    for i, cmd in enumerate(cmds, 1):
        if cmd == "show version":
            results.append({"modelName": "DCS-7050SX3-48YC8", "version": data["version"], "architecture": "x86_64"})
        elif cmd == "show hostname":
            results.append({"hostname": host, "fqdn": f"{host}.lab.example"})
        elif cmd == "show interfaces status":
            results.append({"interfaceStatuses": {p: {"description": d, "linkStatus": s} for p, (d, s) in data["ports"].items()}})
        else:
            message = f"CLI command {i} of {len(cmds)} '{cmd}' failed: invalid command"
            return Response(200, {"jsonrpc": "2.0", "id": body.get("id"), "error": {"code": 1002, "message": message}}, url)
    return Response(200, {"jsonrpc": "2.0", "id": body.get("id"), "result": results}, url)


def _restconf(method, url, parts, headers, auth, body):
    yang = "application/yang-data+json"
    if auth != LOGIN:
        return Response(401, {"errors": {"error": [{"error-tag": "access-denied"}]}}, url, yang)
    base = "/restconf/data/ietf-interfaces:interfaces"
    name = parts.path[len(base + "/interface="):] if parts.path.startswith(base + "/interface=") else None
    if parts.path != base and name not in _RESTCONF:
        return Response(404, {"errors": {"error": [{"error-tag": "invalid-value"}]}}, url, yang)

    def entry(n):
        return {"name": n, "type": "iana-if-type:ethernetCsmacd", **_RESTCONF[n]}

    if method == "GET":
        if headers.get("accept") != yang:  # without it, this device answers in XML
            return Response(200, "<interfaces xmlns='urn:ietf:params:xml:ns:yang:ietf-interfaces'/>", url, "application/yang-data+xml")
        if name:
            return Response(200, {"ietf-interfaces:interface": entry(name)}, url, yang)
        return Response(200, {"ietf-interfaces:interfaces": {"interface": [entry(n) for n in _RESTCONF]}}, url, yang)
    if method == "PATCH" and name:
        if headers.get("content-type") != yang:
            return Response(415, {"errors": {"error": [{"error-tag": "invalid-value"}]}}, url, yang)
        change = (body or {}).get("ietf-interfaces:interface")
        if not isinstance(change, dict) or not set(change) <= {"name", "type", "description", "enabled"}:
            return Response(400, {"errors": {"error": [{"error-tag": "malformed-message"}]}}, url, yang)
        _RESTCONF[name].update({k: v for k, v in change.items() if k in ("description", "enabled")})
        return Response(204, "", url, yang)
    return Response(405, {"errors": {"error": [{"error-tag": "operation-not-supported"}]}}, url, yang)


def request(method, url, params=None, json=None, headers=None, auth=None, timeout=None, **options):
    if params:
        url += ("&" if "?" in url else "?") + _urlencode(params)
    parts = _urlsplit(url)
    host = parts.hostname or ""
    if parts.scheme not in ("http", "https"):
        raise RequestException(f"Invalid URL {url!r}: No scheme supplied. Perhaps you meant https://{url}?")
    sent = {k.lower(): v for k, v in (headers or {}).items()}
    if json is not None:
        json = _json.loads(_json.dumps(json))  # what arrives is what JSON can carry
        sent.setdefault("content-type", "application/json")
    call = (method.upper(), url, parts, sent, tuple(auth) if auth else None, json)
    if host == "controller.lab.example":
        return _controller(*call)
    if host in _EAPI:
        return _eapi(host, *call)
    if host == "core1":
        return _restconf(*call)
    if host == "leaf3":
        if timeout is None:
            raise RuntimeError("leaf3 never answers. With no timeout, a real script would wait here for a very long time. Add timeout=5.")
        raise ConnectTimeout(f"Connection to leaf3 timed out. (connect timeout={timeout})")
    raise ConnectionError(f"Failed to resolve '{host}'")


def get(url, params=None, **options):
    return request("GET", url, params=params, **options)


def post(url, data=None, json=None, **options):
    return request("POST", url, json=json, **options)


def put(url, data=None, **options):
    return request("PUT", url, **options)


def patch(url, data=None, **options):
    return request("PATCH", url, **options)


def delete(url, **options):
    return request("DELETE", url, **options)


class Session:
    """Remembers headers and auth between requests."""

    def __init__(self):
        self.headers, self.auth = {}, None

    def request(self, method, url, headers=None, auth=None, **options):
        return request(method, url, headers={**self.headers, **(headers or {})}, auth=auth or self.auth, **options)

    def get(self, url, **options):
        return self.request("GET", url, **options)

    def post(self, url, **options):
        return self.request("POST", url, **options)

    def patch(self, url, **options):
        return self.request("PATCH", url, **options)

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
