import subprocess

from mininet.cli import CLI
from event_store import record_route


PATHS = [
    ("PRIMARY", ["h1", "s1", "s2", "s4", "h2"]),
    ("BACKUP",  ["h1", "s1", "s3", "s4", "h2"]),
]


def choose_path(net):
    for name, path in PATHS:
        for left, right in zip(path, path[1:]):
            links = net[left].connectionsTo(net[right])
            if not any(a.isUp() and b.isUp() for a, b in links):
                break
        else:
            return name, path
    return "NO PATH", []


def port_to(switch, neighbor):
    interface, _ = switch.connectionsTo(neighbor)[0]
    return switch.ports[interface]


def apply_path(net):
    name, path = choose_path(net)
    rules = {switch.name: ["priority=0,actions=drop"] for switch in net.switches}

    for previous, current, following in zip(path, path[1:], path[2:]):
        switch = net[current]
        left = port_to(switch, net[previous])
        right = port_to(switch, net[following])
        rules[current].extend([
            f"priority=100,in_port={left},actions=output:{right}",
            f"priority=100,in_port={right},actions=output:{left}",
        ])

    for switch_name, flows in rules.items():
        subprocess.run(
            ["ovs-ofctl", "replace-flows", switch_name, "-"],
            input="\n".join(flows) + "\n",
            text=True,
            check=True,
        )
    record_route(name, path)
    print(f"Applied: {name}")


class NetworkCLI(CLI):
    def do_routecheck(self, line):
        """Show the preferred available path."""
        name, path = choose_path(self.mn)
        print(f"{name}: {' -> '.join(path)}" if path else "NO PATH")

    def do_link(self, line):
        """Change a Mininet link and update forwarding."""
        super().do_link(line)
        apply_path(self.mn)
