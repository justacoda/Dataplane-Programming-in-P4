# Simple ECMP (Equal Cost Multi-Path) in P4

A P4-based data plane and Python-based control plane implementation of Equal
Cost Multi-Path (ECMP) forwarding on the BMv2 `simple_switch` model. This
project extends a basic exact-match IPv4 forwarding exercise so that TCP
connections between two hosts are load-balanced across multiple equal-cost
paths, with the path selected per-connection using a hash of the packet's
5-tuple.

## Overview

Each **TCP connection** independently picks one of the available paths, based on a hash of:

- Source IP address
- Destination IP address
- Source L4 port
- Destination L4 port
- L4 protocol

Because the hash is computed per-connection (not per-packet), all packets
belonging to the same TCP connection follow the same path, while different
connections (e.g. repeated `iperf` runs with different client ports) can be
routed over different links.

## Topology

The network consists of 4 switches and 4 hosts, with two parallel paths
between the `s1` and `s2` "leaf" switches via the `s3` and `s4` "spine"
switches:

| Host | Connects to | Switch port |
| ---- | ----------- | ----------- |
| h1   | s1          | p1          |
| h2   | s1          | p2          |
| h3   | s2          | p1          |
| h4   | s2          | p2          |

| Link         | s1 port | other switch | other port |
| ------------ | ------- | ------------ | ---------- |
| s1 &harr; s3 | p3      | s3           | p1         |
| s1 &harr; s4 | p4      | s4           | p2         |
| s2 &harr; s4 | p3      | s4           | p1         |
| s2 &harr; s3 | p4      | s3           | p2         |

This gives traffic between `h1`/`h2` (behind `s1`) and `h3`/`h4` (behind
`s2`) two equal-cost paths to choose from: `s1 - s3 - s2` or `s1 - s4 - s2`.
