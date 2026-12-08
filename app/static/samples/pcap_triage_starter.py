"""Starter subnet overlap & packet flag inspector (SWE-NET-501)."""
import ipaddress


def find_overlapping_subnets(cidrs: list[str]) -> list[tuple[str, str]]:
    nets = [ipaddress.ip_network(c, strict=False) for c in cidrs]
    overlaps = []
    for i in range(len(nets)):
        for j in range(i + 1, len(nets)):
            if nets[i].overlaps(nets[j]):
                overlaps.append((str(nets[i]), str(nets[j])))
    return overlaps


if __name__ == "__main__":
    campus_vlans = ["10.20.1.0/24", "10.20.1.128/25", "10.20.2.0/24"]
    print("Overlapping campus VLANs found:", find_overlapping_subnets(campus_vlans))
