"""
SentinelAI - Controlled Defensive Mitigation Subsystem
Manages defensive network restrictions, IP quarantine, and dynamic firewall rules:
- Strictly enforces Inviolable Whitelist (DNS, gateways, loopback).
- Rate-limits automated actions (max 50 blocks per rolling 60-second window).
- Maintains in-memory blocklist and audit history.
- Provides operator override, quarantine expiry, and audit trail logging.
- Strictly defensive: NO offensive attacks, NO arbitrary command execution.
"""

import os
import sys
import time
import logging
from typing import Dict, Any, List, Optional

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# Logger setup
logger = logging.getLogger("SentinelAI.Mitigation")
logger.setLevel(logging.INFO)
if not logger.handlers:
    fh = logging.FileHandler(os.path.join(LOG_DIR, "mitigation.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s"))
    logger.addHandler(fh)

INVIOLABLE_WHITELIST = {
    "127.0.0.1",
    "::1",
    "localhost",
    "192.168.1.1",
    "10.0.0.1",
    "8.8.8.8",
    "8.8.4.4",
    "1.1.1.1",
    "1.0.0.1"
}

class DefensiveFirewallManager:
    def __init__(self, max_blocks_per_minute: int = 50):
        self.max_blocks_per_minute = max_blocks_per_minute
        self.blocked_ips: Dict[str, Dict[str, Any]] = {}
        self.whitelisted_ips: set = set(INVIOLABLE_WHITELIST)
        self.block_timestamps: List[float] = []
        self.action_history: List[Dict[str, Any]] = []

    def _check_velocity_limit(self) -> bool:
        now = time.time()
        # Filter timestamps within last 60 seconds
        self.block_timestamps = [t for t in self.block_timestamps if now - t < 60.0]
        return len(self.block_timestamps) < self.max_blocks_per_minute

    def is_blocked(self, ip: str) -> bool:
        if ip in self.blocked_ips:
            record = self.blocked_ips[ip]
            expiry = record.get("expiry_time")
            if expiry and time.time() > expiry:
                # Quarantine expired
                self.unblock_ip(ip, reason="Quarantine period expired automatically")
                return False
            return True
        return False

    def block_ip(
        self,
        ip: str,
        reason: str,
        risk_tier: str = "HIGH",
        duration_minutes: Optional[int] = None,
        operator: str = "SYSTEM_AUTONOMOUS"
    ) -> Dict[str, Any]:
        """
        Defensive block of an offending IP address.
        """
        # Guard 1: Inviolable Whitelist
        if ip in self.whitelisted_ips:
            msg = f"REFUSED: IP {ip} is in the inviolable whitelist and cannot be blocked."
            logger.warning(msg)
            return {"success": False, "status": "WHITELISTED", "message": msg}

        # Guard 2: Velocity Limiter
        if operator == "SYSTEM_AUTONOMOUS" and not self._check_velocity_limit():
            msg = f"VELOCITY LIMIT EXCEEDED: Rate limit of {self.max_blocks_per_minute} blocks/min reached. Shifting to manual alert."
            logger.error(msg)
            return {"success": False, "status": "RATE_LIMITED", "message": msg}

        now = time.time()
        expiry_time = now + (duration_minutes * 60) if duration_minutes else None
        action_type = "QUARANTINE" if duration_minutes else "PERMANENT_BLOCK"

        record = {
            "ip": ip,
            "action": action_type,
            "risk_tier": risk_tier,
            "reason": reason,
            "operator": operator,
            "blocked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
            "duration_minutes": duration_minutes,
            "expiry_time": expiry_time,
            "status": "ACTIVE"
        }

        self.blocked_ips[ip] = record
        self.block_timestamps.append(now)
        self.action_history.append(record)

        log_msg = f"DEFENSIVE MITIGATION: [{action_type}] IP={ip}, Tier={risk_tier}, Operator={operator}, Reason='{reason}'"
        logger.info(log_msg)

        return {
            "success": True,
            "status": action_type,
            "ip": ip,
            "message": f"Successfully applied {action_type} for IP {ip}."
        }

    def unblock_ip(self, ip: str, reason: str = "Administrator override", operator: str = "ADMIN") -> Dict[str, Any]:
        if ip in self.blocked_ips:
            record = self.blocked_ips.pop(ip)
            unblock_event = {
                "ip": ip,
                "action": "UNBLOCK",
                "reason": reason,
                "operator": operator,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "status": "RELEASED"
            }
            self.action_history.append(unblock_event)
            logger.info(f"UNBLOCK ACTION: IP={ip}, Operator={operator}, Reason='{reason}'")
            return {"success": True, "status": "RELEASED", "ip": ip, "message": f"IP {ip} released from blocklist."}
        return {"success": False, "status": "NOT_FOUND", "ip": ip, "message": f"IP {ip} is not currently blocked."}

    def whitelist_ip(self, ip: str, reason: str = "Authorized infrastructure", operator: str = "ADMIN") -> Dict[str, Any]:
        if ip in self.blocked_ips:
            self.unblock_ip(ip, reason="Whitelisted by operator", operator=operator)
        self.whitelisted_ips.add(ip)
        logger.info(f"WHITELIST ACTION: IP={ip}, Operator={operator}, Reason='{reason}'")
        return {"success": True, "status": "WHITELISTED", "ip": ip, "message": f"IP {ip} added to whitelist."}

    def get_active_blocks(self) -> List[Dict[str, Any]]:
        # Clean expired
        current_time = time.time()
        active = []
        for ip, rec in list(self.blocked_ips.items()):
            expiry = rec.get("expiry_time")
            if expiry and current_time > expiry:
                self.unblock_ip(ip, reason="Quarantine expired")
            else:
                active.append(rec)
        return active

    def get_action_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self.action_history[-limit:]

# Singleton instance
firewall = DefensiveFirewallManager()

if __name__ == "__main__":
    print("Testing Defensive Firewall Manager:")
    res1 = firewall.block_ip("192.168.1.100", "Simulated SYN Flood attack", "HIGH")
    print(" - Block test:", res1)
    res2 = firewall.block_ip("8.8.8.8", "Attempting to block DNS", "HIGH")
    print(" - Whitelist protection test:", res2)
    print(" - Active blocks count:", len(firewall.get_active_blocks()))
    res3 = firewall.unblock_ip("192.168.1.100", "Manual SOC review verified benign")
    print(" - Unblock test:", res3)
