"""
SentinelAI - Realistic Multi-Vector Traffic & Attack Generator
Simulates realistic network packet telemetry and replays empirical flows for all 15 CIC-IDS2017 classes:
1.  BENIGN
2.  DDoS
3.  PortScan
4.  Bot
5.  Infiltration
6.  Web Attack - Brute Force
7.  Web Attack - XSS
8.  Web Attack - SQL Injection
9.  DoS Slowloris
10. DoS SlowHTTPTest
11. DoS Hulk
12. DoS GoldenEye
13. FTP-Patator
14. SSH-Patator
15. Heartbleed
"""

import os
import sys
import json
import random
import copy
from typing import Dict, Any, List, Optional, Tuple

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SAVED_MODELS_DIR = os.path.join(BASE_DIR, "ml", "saved_models")
PROCESSED_DATA_DIR = os.path.join(BASE_DIR, "ml", "dataset", "processed")

# Canonical class list
CANONICAL_CLASSES = [
    "BENIGN",
    "Bot",
    "DDoS",
    "DoS GoldenEye",
    "DoS Hulk",
    "DoS SlowHTTPTest",
    "DoS Slowloris",
    "FTP-Patator",
    "Heartbleed",
    "Infiltration",
    "PortScan",
    "SSH-Patator",
    "Web Attack - Brute Force",
    "Web Attack - SQL Injection",
    "Web Attack - XSS"
]

# Alias map for normalized class matching
CLASS_ALIASES = {
    "benign": "BENIGN",
    "bot": "Bot",
    "ddos": "DDoS",
    "dos goldeneye": "DoS GoldenEye",
    "dos hulk": "DoS Hulk",
    "dos slowhttptest": "DoS SlowHTTPTest",
    "dos slowloris": "DoS Slowloris",
    "ftp-patator": "FTP-Patator",
    "ftppatator": "FTP-Patator",
    "heartbleed": "Heartbleed",
    "infiltration": "Infiltration",
    "portscan": "PortScan",
    "ssh-patator": "SSH-Patator",
    "sshpatator": "SSH-Patator",
    "web attack - brute force": "Web Attack - Brute Force",
    "web attack brute force": "Web Attack - Brute Force",
    "web attack - sql injection": "Web Attack - SQL Injection",
    "web attack - sqli": "Web Attack - SQL Injection",
    "web attack sql injection": "Web Attack - SQL Injection",
    "web attack - xss": "Web Attack - XSS",
    "web attack xss": "Web Attack - XSS"
}

# Attack Signatures and Profile Characteristics
ATTACK_SIGNATURES = {
    "BENIGN": {
        "category": "Baseline",
        "severity": "SAFE",
        "description": "Legitimate enterprise network traffic spanning HTTP/HTTPS, DNS, and internal microservice communication.",
        "target_port": 80,
        "protocol": "TCP",
        "simulated_source_ip": "192.168.1.105",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Standard Poisson packet arrival, balanced bidirectional byte exchange, normal window sizes."
    },
    "DDoS": {
        "category": "Volumetric Denial of Service",
        "severity": "CRITICAL",
        "description": "Massive distributed UDP/TCP packet flood targeting network egress saturation and resource exhaustion.",
        "target_port": 80,
        "protocol": "TCP",
        "simulated_source_ip": "10.0.4.150",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Extreme packet velocity (>2000 pps), microscopic inter-arrival times, massive forward packet counts."
    },
    "PortScan": {
        "category": "Reconnaissance",
        "severity": "WARNING",
        "description": "Systematic TCP SYN/FIN sweeps across destination port ranges to identify vulnerable exposed listening services.",
        "target_port": 8080,
        "protocol": "TCP",
        "simulated_source_ip": "172.16.0.44",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Zero flow duration, 1-2 packets per flow, zero backward response packets, SYN flag set, no ACK completion."
    },
    "Bot": {
        "category": "Malware & Command and Control",
        "severity": "HIGH",
        "description": "Ares botnet endpoint executing periodic beaconing, command-and-control synchronization, and automated task execution.",
        "target_port": 8080,
        "protocol": "TCP",
        "simulated_source_ip": "192.168.10.15",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Rhythmic heartbeats, rigid IAT standard deviation, moderate uniform payload transmissions."
    },
    "Infiltration": {
        "category": "Advanced Persistent Threat",
        "severity": "CRITICAL",
        "description": "Lateral network penetration following initial privilege escalation (Metasploit payload transfer and Dropbear backdoor).",
        "target_port": 443,
        "protocol": "TCP",
        "simulated_source_ip": "192.168.10.25",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Asymmetric data transfer, elongated forward flow lengths, high segment variance on internal subnets."
    },
    "Web Attack - Brute Force": {
        "category": "Authentication Attack",
        "severity": "HIGH",
        "description": "High-velocity credential stuffing against web application login forms and HTTP basic authentication gateways.",
        "target_port": 80,
        "protocol": "TCP",
        "simulated_source_ip": "192.168.10.50",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Repetitive HTTP POST requests with identical payload lengths, rapid sequential handshakes, low flow duration."
    },
    "Web Attack - XSS": {
        "category": "Web Exploitation",
        "severity": "HIGH",
        "description": "Cross-Site Scripting injection embedding malicious JavaScript payloads via HTTP GET/POST parameters.",
        "target_port": 80,
        "protocol": "TCP",
        "simulated_source_ip": "192.168.10.51",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Anomalous forward segment lengths with encoded script tags, non-standard parameter lengths, variable ACK ratios."
    },
    "Web Attack - SQL Injection": {
        "category": "Database Exploitation",
        "severity": "CRITICAL",
        "description": "Relational query manipulation via structured SQL statements (' OR 1=1 --, UNION SELECT) injected into web inputs.",
        "target_port": 80,
        "protocol": "TCP",
        "simulated_source_ip": "192.168.10.52",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Distinctive SQL token payload lengths, moderate flow duration, elevated forward packet length means."
    },
    "DoS Slowloris": {
        "category": "Application Layer DoS",
        "severity": "HIGH",
        "description": "Starves web server thread pools by opening numerous HTTP connections and sending incomplete headers at agonizingly slow intervals.",
        "target_port": 80,
        "protocol": "TCP",
        "simulated_source_ip": "172.16.0.10",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Enormous flow durations (>100s), tiny packet rate (<0.1 pps), huge idle intervals (Idle Mean > 5s), minimal byte throughput."
    },
    "DoS SlowHTTPTest": {
        "category": "Application Layer DoS",
        "severity": "HIGH",
        "description": "Slow HTTP POST body transmissions designed to keep web server workers tied up indefinitely waiting for chunked data.",
        "target_port": 80,
        "protocol": "TCP",
        "simulated_source_ip": "172.16.0.11",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Long flow duration, elevated active/idle intervals, minimal segment forward sizes, low packet volume."
    },
    "DoS Hulk": {
        "category": "Volumetric Web DoS",
        "severity": "CRITICAL",
        "description": "Floods web servers with high volumes of dynamically obfuscated, un-cacheable HTTP GET requests to bypass reverse proxies.",
        "target_port": 80,
        "protocol": "TCP",
        "simulated_source_ip": "172.16.0.12",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Heavy continuous forward packet volume, high packets/second, dynamic request payload sizes."
    },
    "DoS GoldenEye": {
        "category": "Application Layer DoS",
        "severity": "HIGH",
        "description": "Multi-threaded HTTP Keep-Alive denial of service using randomized Cache-Control headers to exhaust server sockets.",
        "target_port": 80,
        "protocol": "TCP",
        "simulated_source_ip": "172.16.0.13",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Repeated GET cycles within persistent TCP connections, characteristic window size settings, high flow byte rates."
    },
    "FTP-Patator": {
        "category": "Brute Force",
        "severity": "HIGH",
        "description": "Multi-threaded dictionary brute force against FTP daemon (port 21) cycling through credential combinations.",
        "target_port": 21,
        "protocol": "TCP",
        "simulated_source_ip": "172.16.0.21",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Target destination port 21, uniform authentication packet lengths, short connection durations with 530 error responses."
    },
    "SSH-Patator": {
        "category": "Brute Force",
        "severity": "HIGH",
        "description": "Automated SSH credential brute force (port 22) attempting password dictionaries against secure shell gateways.",
        "target_port": 22,
        "protocol": "TCP",
        "simulated_source_ip": "172.16.0.22",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Target destination port 22, SSH banner exchange packet sizes (~1000-1400 bytes), repeated cipher negotiation handshakes."
    },
    "Heartbleed": {
        "category": "Memory Disclosure Vulnerability",
        "severity": "CRITICAL",
        "description": "Exploitation of OpenSSL TLS heartbeat extension (CVE-2014-0160) leaking up to 64KB of server process memory per request.",
        "target_port": 443,
        "protocol": "TCP",
        "simulated_source_ip": "192.168.10.88",
        "simulated_dest_ip": "192.168.1.1",
        "profile_summary": "Destination port 443 (TLS), extreme disparity between tiny forward request and huge backward response payload size."
    }
}

class TrafficGenerator:
    """
    Unified multi-vector traffic generator that supports:
    1. Direct replay of authentic CIC-IDS2017 dataset exemplar samples for all 15 classes.
    2. Dynamic signature-based packet synthesis with realistic variance for all 15 classes.
    """
    def __init__(self):
        self.feature_columns = self._load_feature_columns()
        self.exemplar_samples = self._load_exemplar_samples()

    def _load_feature_columns(self) -> List[str]:
        feat_path = os.path.join(SAVED_MODELS_DIR, "feature_columns.json")
        if os.path.exists(feat_path):
            with open(feat_path, "r", encoding="utf-8") as f:
                return json.load(f)["features"]
        return []

    def _load_exemplar_samples(self) -> Dict[str, List[Dict[str, Any]]]:
        exemplar_path = os.path.join(PROCESSED_DATA_DIR, "exemplar_samples_15_classes.json")
        if os.path.exists(exemplar_path):
            try:
                with open(exemplar_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"[TrafficGenerator] Warning: Could not load exemplar samples: {e}")
        return {}

    def normalize_class_name(self, name: str) -> str:
        clean = name.strip()
        lower = clean.lower()
        if lower in CLASS_ALIASES:
            return CLASS_ALIASES[lower]
        for canon in CANONICAL_CLASSES:
            if canon.lower() == lower:
                return canon
        return clean

    def get_supported_classes(self) -> List[str]:
        return list(CANONICAL_CLASSES)

    def get_attack_metadata(self, class_name: str) -> Dict[str, Any]:
        norm = self.normalize_class_name(class_name)
        return ATTACK_SIGNATURES.get(norm, {
            "category": "Unknown",
            "severity": "WARNING",
            "description": f"Telemetry vector for {norm}",
            "target_port": 80,
            "protocol": "TCP",
            "simulated_source_ip": "192.168.1.185",
            "simulated_dest_ip": "192.168.1.1",
            "profile_summary": "Standard feature profile."
        })

    def generate_flow(
        self,
        class_name: str,
        mode: str = "auto",
        apply_jitter: bool = False,
        jitter_pct: float = 0.05
    ) -> Dict[str, Any]:
        """
        Generates or replays a feature vector for the given attack class.
        mode: 'auto' (prefers dataset exemplar, falls back to synthetic), 'replay', or 'synthetic'
        """
        norm = self.normalize_class_name(class_name)
        meta = self.get_attack_metadata(norm)

        # 1. Try exemplar replay first if allowed
        if mode in ("auto", "replay") and norm in self.exemplar_samples and len(self.exemplar_samples[norm]) > 0:
            all_samples = self.exemplar_samples[norm]
            # Prefer exemplars that strongly match the attack class
            matching_samples = [s for s in all_samples if s.get("predicted_class") == norm]
            candidate_pool = matching_samples if matching_samples else all_samples
            sample = copy.deepcopy(random.choice(candidate_pool))
            features = sample["features"]

            # Apply slight realistic jitter to non-discrete features if requested
            if apply_jitter:
                discrete_cols = {"Destination Port", "FIN Flag Count", "SYN Flag Count", "RST Flag Count",
                                 "PSH Flag Count", "ACK Flag Count", "URG Flag Count", "ECE Flag Count"}
                for col, val in features.items():
                    if col not in discrete_cols and isinstance(val, (int, float)) and val > 0:
                        factor = 1.0 + random.uniform(-jitter_pct, jitter_pct)
                        features[col] = max(0.0, round(float(val) * factor, 4))

            return {
                "class_name": norm,
                "generation_mode": "DATASET_REPLAY",
                "source_ip": meta.get("simulated_source_ip", "192.168.1.185"),
                "destination_ip": meta.get("simulated_dest_ip", "192.168.1.1"),
                "destination_port": int(features.get("Destination Port", meta.get("target_port", 80))),
                "protocol": meta.get("protocol", "TCP"),
                "features": features,
                "metadata": meta
            }

        # 2. Synthetic signature construction based on attack physics
        features = self._build_synthetic_signature(norm, meta, apply_jitter, jitter_pct)
        return {
            "class_name": norm,
            "generation_mode": "SYNTHETIC_SIGNATURE",
            "source_ip": meta.get("simulated_source_ip", "192.168.1.185"),
            "destination_ip": meta.get("simulated_dest_ip", "192.168.1.1"),
            "destination_port": int(meta.get("target_port", 80)),
            "protocol": meta.get("protocol", "TCP"),
            "features": features,
            "metadata": meta
        }

    def _build_synthetic_signature(
        self,
        class_name: str,
        meta: Dict[str, Any],
        apply_jitter: bool = True,
        jitter_pct: float = 0.05
    ) -> Dict[str, float]:
        """Crafts a feature dictionary adhering to known attack physics."""
        port = meta.get("target_port", 80)
        feats = {col: 0.0 for col in self.feature_columns}
        feats["Destination Port"] = float(port)

        # Baseline benign template
        feats["Flow Duration"] = 120000.0
        feats["Total Fwd Packets"] = 6.0
        feats["Total Backward Packets"] = 5.0
        feats["Total Length of Fwd Packets"] = 450.0
        feats["Total Length of Bwd Packets"] = 2800.0
        feats["Fwd Packet Length Max"] = 350.0
        feats["Fwd Packet Length Min"] = 0.0
        feats["Fwd Packet Length Mean"] = 75.0
        feats["Bwd Packet Length Max"] = 1460.0
        feats["Bwd Packet Length Mean"] = 560.0
        feats["Flow Bytes/s"] = 27083.0
        feats["Flow Packets/s"] = 91.6
        feats["Flow IAT Mean"] = 12000.0
        feats["Flow IAT Max"] = 85000.0
        feats["ACK Flag Count"] = 1.0
        feats["Average Packet Size"] = 295.0
        feats["Init_Win_bytes_forward"] = 29200.0
        feats["Init_Win_bytes_backward"] = 28960.0
        feats["min_seg_size_forward"] = 32.0

        # Class-specific modifications
        if class_name == "DDoS":
            feats["Flow Duration"] = 950000.0
            feats["Total Fwd Packets"] = 120.0
            feats["Total Backward Packets"] = 0.0
            feats["Total Length of Fwd Packets"] = 24000.0
            feats["Flow Packets/s"] = 2200.0
            feats["Flow Bytes/s"] = 440000.0
            feats["Flow IAT Mean"] = 450.0
            feats["Flow IAT Max"] = 2100.0
            feats["SYN Flag Count"] = 1.0
            feats["ACK Flag Count"] = 0.0

        elif class_name == "PortScan":
            feats["Flow Duration"] = 120.0
            feats["Total Fwd Packets"] = 1.0
            feats["Total Backward Packets"] = 0.0
            feats["Total Length of Fwd Packets"] = 0.0
            feats["Total Length of Bwd Packets"] = 0.0
            feats["Flow Packets/s"] = 8333.0
            feats["SYN Flag Count"] = 1.0
            feats["ACK Flag Count"] = 0.0

        elif class_name == "DoS Slowloris":
            feats["Flow Duration"] = 115000000.0 # ~115 seconds
            feats["Total Fwd Packets"] = 4.0
            feats["Total Backward Packets"] = 1.0
            feats["Flow Packets/s"] = 0.043
            feats["Flow Bytes/s"] = 2.1
            feats["Flow IAT Mean"] = 28000000.0
            feats["Flow IAT Max"] = 30000000.0
            feats["Idle Mean"] = 30000000.0
            feats["Idle Max"] = 32000000.0

        elif class_name == "DoS SlowHTTPTest":
            feats["Flow Duration"] = 110000000.0
            feats["Total Fwd Packets"] = 5.0
            feats["Total Backward Packets"] = 1.0
            feats["Flow Packets/s"] = 0.05
            feats["Flow Bytes/s"] = 3.5
            feats["Idle Mean"] = 25000000.0

        elif class_name == "Heartbleed":
            feats["Destination Port"] = 443.0
            feats["Flow Duration"] = 12500000.0
            feats["Total Fwd Packets"] = 12.0
            feats["Total Backward Packets"] = 18.0
            feats["Total Length of Fwd Packets"] = 650.0
            feats["Total Length of Bwd Packets"] = 65535.0 # Up to 64KB memory leaked
            feats["Bwd Packet Length Max"] = 16384.0
            feats["Bwd Packet Length Mean"] = 3640.0
            feats["Average Packet Size"] = 2206.0

        elif class_name == "FTP-Patator":
            feats["Destination Port"] = 21.0
            feats["Flow Duration"] = 45000.0
            feats["Total Fwd Packets"] = 7.0
            feats["Total Backward Packets"] = 9.0
            feats["Fwd Packet Length Mean"] = 45.0
            feats["Bwd Packet Length Mean"] = 68.0

        elif class_name == "SSH-Patator":
            feats["Destination Port"] = 22.0
            feats["Flow Duration"] = 850000.0
            feats["Total Fwd Packets"] = 14.0
            feats["Total Backward Packets"] = 16.0
            feats["Fwd Packet Length Max"] = 1040.0
            feats["Bwd Packet Length Max"] = 1280.0

        elif class_name == "Web Attack - SQL Injection":
            feats["Destination Port"] = 80.0
            feats["Flow Duration"] = 650000.0
            feats["Total Fwd Packets"] = 8.0
            feats["Total Backward Packets"] = 6.0
            feats["Total Length of Fwd Packets"] = 1850.0
            feats["Fwd Packet Length Max"] = 780.0

        elif class_name == "Web Attack - XSS":
            feats["Destination Port"] = 80.0
            feats["Flow Duration"] = 420000.0
            feats["Total Fwd Packets"] = 7.0
            feats["Total Backward Packets"] = 5.0
            feats["Fwd Packet Length Max"] = 640.0

        elif class_name == "Web Attack - Brute Force":
            feats["Destination Port"] = 80.0
            feats["Flow Duration"] = 350000.0
            feats["Total Fwd Packets"] = 6.0
            feats["Total Backward Packets"] = 6.0
            feats["Fwd Packet Length Max"] = 420.0

        elif class_name == "Infiltration":
            feats["Destination Port"] = 443.0
            feats["Flow Duration"] = 25000000.0
            feats["Total Fwd Packets"] = 32.0
            feats["Total Backward Packets"] = 28.0
            feats["Total Length of Fwd Packets"] = 12500.0
            feats["Total Length of Bwd Packets"] = 18900.0

        elif class_name == "Bot":
            feats["Destination Port"] = 8080.0
            feats["Flow Duration"] = 15000000.0
            feats["Total Fwd Packets"] = 18.0
            feats["Total Backward Packets"] = 15.0
            feats["Flow IAT Mean"] = 450000.0
            feats["Flow IAT Std"] = 25000.0

        elif class_name == "DoS Hulk":
            feats["Flow Duration"] = 1800000.0
            feats["Total Fwd Packets"] = 85.0
            feats["Total Backward Packets"] = 12.0
            feats["Total Length of Fwd Packets"] = 28000.0
            feats["Flow Packets/s"] = 850.0

        elif class_name == "DoS GoldenEye":
            feats["Flow Duration"] = 2400000.0
            feats["Total Fwd Packets"] = 45.0
            feats["Total Backward Packets"] = 22.0
            feats["Total Length of Fwd Packets"] = 16000.0

        if apply_jitter:
            for k in list(feats.keys()):
                if "Port" not in k and "Flag" not in k and feats[k] > 0:
                    feats[k] = round(feats[k] * (1.0 + random.uniform(-jitter_pct, jitter_pct)), 4)

        return feats

    def get_all_presets(self) -> List[Dict[str, Any]]:
        """Returns presets for all 15 classes suitable for frontend dropdowns."""
        presets = []
        for cname in CANONICAL_CLASSES:
            meta = self.get_attack_metadata(cname)
            sample_count = len(self.exemplar_samples.get(cname, []))
            presets.append({
                "class_name": cname,
                "category": meta.get("category", "General"),
                "severity": meta.get("severity", "MEDIUM"),
                "description": meta.get("description", ""),
                "target_port": meta.get("target_port", 80),
                "protocol": meta.get("protocol", "TCP"),
                "simulated_source_ip": meta.get("simulated_source_ip", "192.168.1.185"),
                "sample_count": sample_count
            })
        return presets

# Singleton instance
traffic_generator = TrafficGenerator()

if __name__ == "__main__":
    print(f"TrafficGenerator loaded with {len(traffic_generator.get_supported_classes())} classes.")
    for cls in traffic_generator.get_supported_classes():
        flow = traffic_generator.generate_flow(cls)
        print(f" - {cls:<26} (Mode: {flow['generation_mode']}) Port: {flow['destination_port']}")
