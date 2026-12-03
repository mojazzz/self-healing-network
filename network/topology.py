from mininet.cli import CLI
from mininet.log import setLogLevel
from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.log import setLogLevel
from decision_engine import NetworkCLI, apply_path

def create_network():
    net = Mininet(controller=None, switch=OVSSwitch, autoSetMacs=True)

    try:
        h1 = net.addHost("h1", ip="10.0.0.1/24")
        h2 = net.addHost("h2", ip="10.0.0.2/24")

        s1 = net.addSwitch("s1", failMode="secure", stp=False)
        s2 = net.addSwitch("s2", failMode="secure", stp=False)
        s3 = net.addSwitch("s3", failMode="secure", stp=False)
        s4 = net.addSwitch("s4", failMode="secure", stp=False)

        net.addLink(h1, s1)
        net.addLink(s4, h2)

        # Path through s2
        net.addLink(s1, s2)
        net.addLink(s2, s4)

        # Path through s3
        net.addLink(s1, s3)
        net.addLink(s3, s4)

        net.start()
        apply_path(net)
        NetworkCLI(net)
    finally:
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    create_network()
