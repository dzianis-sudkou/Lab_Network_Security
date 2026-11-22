from scapy.all import Raw, rdpcap
from scapy.layers.inet import TCP
from scapy.layers.l2 import Ether


class Analyzer:
    def __init__(self, filename):
        self.packets: list[Ether] = rdpcap(filename)
        self.admin_ports = []
        self.flag = ""

    def find_admin_host(self):
        """Search for the Admin Host Source Port;
        Anchor
        """
        for p in self.packets:
            if p.haslayer(Raw) and p.haslayer(TCP):
                payload = p[Raw].load
                if b"POST /admin/login" in payload:
                    self.admin_sport = p[TCP].sport
                    break

    def extract_options(self):
        """Find the SYN packet of the admin host and extract
        its options"""
        for p in self.packets:
            if p[TCP].sport == self.admin_sport and p[TCP].flags == "S":
                self.options = p[TCP].options
                break

    def compare_all_packets(self):
        """Compares the options of all the stream to dissect
        the Admin Host streams
        """
        for p in self.packets:
            if Analyzer._compare_options(self.options, p[TCP].options):
                self.admin_ports.append(p[TCP].sport)

    def construct_flag(self):
        flags = {}
        for p in self.packets:
            if p.haslayer(Raw) and p[TCP].sport in self.admin_ports:
                payload: bytes = p[Raw].load
                for line in payload.split(b"\r\n"):
                    if b"X-Trace" in line:
                        flag = line.split(b" ")[1].split(b"-")
                        flags[int(flag[0])] = flag[1].decode()

        flag = "".join(flags[i] for i in range(1, 9))
        self.flag = "netsec{" + flag + "}"

    @staticmethod
    def _compare_options(opt1, opt2) -> bool:
        """Compare both lists of Options
        Ignores the Timestamp
        """
        if len(opt1) != len(opt2):
            return False
        for i in range(len(opt1)):
            if opt1[i][0] == "Timestamp":
                continue
            else:
                if opt1[i] != opt2[i]:
                    return False
                else:
                    continue
        return True


if __name__ == "__main__":
    analyzer = Analyzer("lab-02/capture-8.pcap")

    analyzer.find_admin_host()
    analyzer.extract_options()
    analyzer.compare_all_packets()
    analyzer.construct_flag()

    print("Flag: ", analyzer.flag)
