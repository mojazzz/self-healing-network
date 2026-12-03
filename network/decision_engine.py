from mininet.cli import CLI


def choose_path(net):
    paths = [
        ("PRIMARY", ["h1", "s1", "s2", "s4", "h2"]),
        ("BACKUP",  ["h1", "s1", "s3", "s4", "h2"]),
    ]

    for name, path in paths:
        for left, right in zip(path, path[1:]):
            links = net[left].connectionsTo(net[right])
            if not any(a.isUp() and b.isUp() for a, b in links):
                break
        else:
            return f"{name}: {' -> '.join(path)}"

    return "NO PATH: h1 -> h2"


class NetworkCLI(CLI):
    def do_routecheck(self, line):
        """Show the preferred path whose links are up."""
        print(choose_path(self.mn))
