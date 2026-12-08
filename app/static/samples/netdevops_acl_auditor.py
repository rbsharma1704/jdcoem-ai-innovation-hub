"""Firewall ACL auditor flagging unsafe 0.0.0.0/0 management ports (SWE-NET-601)."""

SAMPLE_ACL_RULES = [
    {"name": "allow-https", "cidr": "0.0.0.0/0", "port": 443, "action": "allow"},
    {"name": "bad-ssh-open", "cidr": "0.0.0.0/0", "port": 22, "action": "allow"},
    {"name": "bad-postgres-open", "cidr": "0.0.0.0/0", "port": 5432, "action": "allow"},
]


def audit_firewall(rules: list[dict]) -> list[str]:
    risky_ports = {22, 3389, 5432, 3306, 6379}
    findings = []
    for r in rules:
        if r.get("action") == "allow" and r.get("cidr") == "0.0.0.0/0" and r.get("port") in risky_ports:
            findings.append(f"HIGH RISK: {r['name']} opens port {r['port']} to the entire internet (0.0.0.0/0)!")
    return findings


if __name__ == "__main__":
    for f in audit_firewall(SAMPLE_ACL_RULES):
        print(f)
