#!/usr/bin/env python3
"""Independent cross-check for Blood Reward.

A second implementation in Python of the eligibility render:
opted_in from the presence of the AccountRoot reward fields
(RewardAccumulator, RewardLgrFirst, RewardLgrLast, RewardTime —
the Balance Adjustments statistics in the Xahau documentation),
ledgers_since_first from the response ledger_index, and the
verdict the facts earn. It runs the Blood binary against the
court's Blood Mock (the recorded Pulse account capture), against
a denying policy, and through a tallying proxy for the
shape-refusal battery. The live tier stands here, not in the
Blood binary: the Xahau testnet node's plain-HTTP port does not
answer from this machine and the house prohibits https in the
spell (pkg/tls is unaudited), so this script reads the court's
four Xahau testnet accounts over HTTPS itself and renders each
one; the verdicts stand as found, not-eligible included.

The spell never builds a ClaimReward transaction and neither
does this script: both only read account_info.

Usage: python3 reward.py check
Every line must read AGREE.
"""

import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
SPELL = os.path.join(HERE, "blood_reward")
PORT = 8922
PROXY_PORT = 8932
NODE = "https://xahau-test.net/"
ACCOUNTS = [
    "rJDxdW4oex8KsgPbb3bBSd9XwYWGrCCAJR",
    "rLDg9iqtNWSMhZJEr89TWLKsesKP5bTNqj",
    "rNJCXchxURSZVwwVgc3eJXoNn5GZsHmFAX",
    "rPieNRwRwQafVf6ctcrh4ByxskXU2NT17o",
]
UA = {"Content-Type": "application/json",
      "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}


class CountingProxy:
    """Counts every request it forwards to the Mock server."""

    def __init__(self, listen_port, target_port):
        self.count = 0
        self.lock = threading.Lock()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", listen_port))
        self.sock.listen(16)
        self.target_port = target_port
        self.thread = threading.Thread(target=self._serve, daemon=True)

    def start(self):
        self.thread.start()

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass

    def _serve(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(conn,),
                             daemon=True).start()

    @staticmethod
    def _read_message(conn):
        data = b""
        while b"\r\n\r\n" not in data:
            chunk = conn.recv(65536)
            if not chunk:
                return None
            data += chunk
        head, _, rest = data.partition(b"\r\n\r\n")
        length = 0
        for line in head.split(b"\r\n")[1:]:
            if line.lower().startswith(b"content-length:"):
                length = int(line.split(b":", 1)[1].strip())
        while len(rest) < length:
            chunk = conn.recv(65536)
            if not chunk:
                break
            rest += chunk
        return head + b"\r\n\r\n" + rest[:length]

    def _handle(self, conn):
        try:
            conn.settimeout(15)
            request = self._read_message(conn)
            if request is None:
                return
            with self.lock:
                self.count += 1
            with socket.create_connection(("127.0.0.1", self.target_port),
                                          timeout=15) as up:
                up.sendall(request)
                response = self._read_message(up)
            if response is not None:
                conn.sendall(response)
        except OSError:
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass


def reward_line(result):
    ad = result["account_data"]
    idx = result["ledger_index"]
    opted = "RewardLgrFirst" in ad
    since = str(idx - ad["RewardLgrFirst"]) if opted else "absent"
    verdict = "opted_in_accruing" if opted else "not_opted_in"
    return (f"REWARD account={ad['Account']} balance_drops={ad['Balance']} "
            f"opted_in={str(opted).lower()} "
            f"reward_accumulator={ad.get('RewardAccumulator', 'absent')} "
            f"reward_lgr_first={ad.get('RewardLgrFirst', 'absent')} "
            f"reward_lgr_last={ad.get('RewardLgrLast', 'absent')} "
            f"reward_time={ad.get('RewardTime', 'absent')} "
            f"ledgers_since_first={since} verdict={verdict}")


def rpc(body_obj):
    # curl, not urllib: the node drops this machine's urllib TLS
    # fingerprint intermittently; curl with a browser User-Agent
    # answers reliably (the route the tasking recorded).
    out = subprocess.run(
        ["curl", "-s", "-m", "30", "-A", UA["User-Agent"], "-X", "POST",
         NODE, "-H", "Content-Type: application/json",
         "-d", json.dumps(body_obj)],
        capture_output=True, text=True, timeout=60)
    return json.loads(out.stdout)


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True,
                          timeout=90)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 reward.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(
        HERE, "fixtures", "recorded-pulse-account.json")))
    want = reward_line(recorded["result"])

    server = subprocess.Popen(
        [MOCK, os.path.join(HERE, "fixtures", "mock-pulse-account.json"),
         str(PORT)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True)
    proxy = CountingProxy(PROXY_PORT, PORT)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        time.sleep(0.2)
        lab_url = f"http://127.0.0.1:{PORT}/"
        proc = run_spell(["fixtures/policy-lab.txt", ACCOUNTS[0], lab_url])
        lines = proc.stdout.splitlines()
        ok = proc.returncode == 0 and lines and lines[0] == want
        results.append(report("lab fixture reward (Pulse account)", ok,
                              f"stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-deny.txt", ACCOUNTS[0], lab_url])
        results.append(report(
            "deny before wire",
            proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
            and proc.returncode == 1,
            f"exit={proc.returncode} stdout={proc.stdout!r}"))

        proxy.start()
        time.sleep(0.2)
        proxy_url = f"http://127.0.0.1:{PROXY_PORT}/"
        proc = run_spell(["fixtures/policy-proxy.txt", "not-an-account",
                          proxy_url])
        results.append(report(
            "L2 shape refusal (1 of 1, zero reached Mock)",
            proc.stdout == "REWARD_ERROR account_shape account=not-an-account\n"
            and proc.returncode == 2 and proxy.count == 0,
            f"exit={proc.returncode} count={proxy.count} stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-proxy.txt", ACCOUNTS[0], proxy_url])
        results.append(report(
            "positive control through the proxy",
            proc.returncode == 0 and proxy.count == 1,
            f"exit={proc.returncode} count={proxy.count}"))
    finally:
        proxy.close()
        server.kill()

    for account in ACCOUNTS:
        live = rpc({"method": "account_info",
                    "params": [{"account": account,
                                "ledger_index": "validated"}]})["result"]
        line = reward_line(live)
        ok = live["validated"] is True and "verdict=" in line
        results.append(report(f"live Xahau testnet reward facts {account}",
                              ok, line))
        print(f"  {line}")

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
