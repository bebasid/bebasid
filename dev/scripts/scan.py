import ipaddress
import os
import uuid
from socket import gethostbyname_ex
from sys import argv, path
#
# --- INTRODUCTION ---
# BEBASID DOMAIN TO IP
# Based on Python 3
#
# --- HOW TO USE ---
# CLI: python scan.py yourfile.txt [domain.com] or python scan.py
#
# Jika domain diberikan dan domain tersebut memakai wildcard DNS
# (subdomain acak pun ikut resolve), subdomain yang hanya resolve ke IP
# wildcard dibuang, kecuali domain itu sendiri dan www.domain.
# 
# --- NOTE ---
# Domain on yourfile.txt must be above subdomain
#
# Example [Right]:
# domain.com
# n1.domain.com
#
# Example [Wrong]:
# n1.domain.com
# domain.com
# 
# ------------------------
#
# Copyright (c) 2021 Haibara - KINI
# Copyright (c) 2020 Komunitas Internet Netral Indonesia (KINI)  
#
# The copyright holders grant the freedom to copy, modify, convey, adapt, and/or redistribute this work
# under the terms of the Massachusetts Institute of Technology License.
# A copy of that license is available at https://github.com/bebasid/bebasid/blob/master/LICENSE
#
WILDCARD_PROBES = 3


def public_ips(ips):
    """Buang IP privat/internal yang tidak bisa dijangkau pengguna."""
    return [ip for ip in ips if ipaddress.ip_address(ip).is_global]


def resolve_ips(hostname):
    return set(gethostbyname_ex(hostname)[2])


def wildcard_ips(domain):
    """IP yang dipakai wildcard DNS domain, atau set kosong jika tidak ada."""
    ips = set()
    for _ in range(WILDCARD_PROBES):
        try:
            ips |= resolve_ips("bebasid-wc-{0}.{1}".format(uuid.uuid4().hex[:16], domain))
        except OSError:
            pass
    return ips


def is_wildcard_only(hostname, hostname_ips, domain, wildcard):
    if not domain or not wildcard or hostname in (domain, "www." + domain):
        return False
    return hostname.endswith("." + domain) and hostname_ips <= wildcard


def execute(file, domain=None):
    hostnameFile = open(os.path.join(path[0],file),'r')
    resultFile = open(os.path.join(path[0],"hosts-"+file), 'w')
    hostnameList = hostnameFile.read().splitlines()
    lineFile = len(hostnameList)
    lenLiveHostname = lenDieHostname = lenCantWrite = lenWildcard = resultHostname = 0
    domain = domain.strip().rstrip(".").lower() if domain else None
    wildcard = wildcard_ips(domain) if domain else set()
    if wildcard:
        print("Wildcard DNS terdeteksi untuk {0}: {1}".format(domain, ", ".join(sorted(wildcard))))
    print("\nMemulai Proses\n")
    for raw_hostname in hostnameList:
        hostname = raw_hostname.strip().rstrip(".").lower()
        if not hostname:
            continue
        try:
            hasWritten = False
            hostnameIps = gethostbyname_ex(hostname)[2]
            if is_wildcard_only(hostname, set(hostnameIps), domain, wildcard):
                lenWildcard += 1
                print("Domain {0} hanya wildcard, dilewati".format(hostname))
                continue
            hostnameIps = public_ips(hostnameIps)
            if not hostnameIps:
                lenDieHostname += 1
                print("Domain {0} hanya punya IP privat, dilewati".format(hostname))
                continue
            hostnameIp = hostnameIps[0]
            resultFile = open(os.path.join(path[0],"hosts-"+file), 'r')
            resultFileList = resultFile.readlines()
            for result in resultFileList:
                if "# [" in result:
                    group_hostname = result.split('[', 1)[1].split(']', 1)[0].strip().rstrip(".").lower()
                    if group_hostname and (hostname == group_hostname or hostname.endswith("." + group_hostname)):
                        hostnameIndex = resultFileList.index(result)
                        resultFileList[hostnameIndex+1] = "{0} {1}\n{2}".format(hostnameIp, hostname,resultFileList[hostnameIndex+1])
                        resultFile.close()
                        resultFile = open(os.path.join(path[0],"hosts-"+file), 'w')
                        for line in resultFileList:
                            if(resultFile.write(line)):
                                success = True
                            else:
                                success = False
                        if(success):
                            hasWritten = True
                            lenLiveHostname += 1
                            print("Domain: {0}\nIP Address: {1}\n".format(hostname, hostnameIp))
                        else:
                            lenCantWrite +=1
                            print("Gagal Menulis File Result")
                        break
            if not(hasWritten):
                resultFile = open(os.path.join(path[0],"hosts-"+file), 'a')
                hostsText = "\n\n# [{0}]\n{1} {2}\n".format(hostname,hostnameIp, hostname)
                if(resultFile.write(hostsText)):
                    lenLiveHostname += 1
                    print("Domain: {0}\nIP Address: {1}\n".format(hostname, hostnameIp))
                else:
                    lenCantWrite += 1
                    print("Gagal Menulis File Result")
            resultFile.close()
        except:
            lenDieHostname += 1
            print("Domain {0} tidak aktif".format(hostname))
    hostnameFile.close()
    print("Result:\nFile\t\t: {0}\nDomain Aktif\t: {1}\nDomain Mati\t: {2}\nWildcard\t: {3}\nGagal Ditulis\t: {4}".format("hosts-"+file,lenLiveHostname,lenDieHostname,lenWildcard,lenCantWrite))


if __name__ == "__main__":
    if len(argv) > 1:
        execute(argv[1], argv[2] if len(argv) > 2 else None)
    else:
        execute(str(input("Masukkan nama file:")))
