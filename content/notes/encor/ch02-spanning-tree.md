---
title: "Spanning Tree Protocol (STP and RSTP)"
linkTitle: "Ch 2: STP and RSTP"
description: "How switches pick a root, which ports block, and why RSTP recovers so much faster than classic STP."
weight: 2
date: 2026-12-20T02:00:00-08:00
tags: [ccnp, encor, spanning-tree]
categories: [Networking, CCNP]
blogPost: true
---

*CCNP ENCOR 350-401, Official Cert Guide chapter 2*

## What is STP?

Switches need spare links in case one fails, but spare links make loops. A Layer 2 frame has no TTL, so a looping frame never dies. One broadcast is enough to cause:

- **Broadcast storm:** copies multiply until the links and CPUs are full
- **MAC table instability:** the same MAC keeps jumping between ports
- **Duplicate frames:** hosts get the same frame more than once

**Spanning Tree Protocol** fixes this by leaving one active path between any two switches and blocking the rest. Switches agree on the tree by sending each other **BPDUs**. If an active link fails, a blocked one takes over.

## History and versions

Radia Perlman designed STP at DEC in 1985, and the IEEE made it a standard in 1990. Each later version fixed a problem with the one before.

| Version | From | Trees | What it fixed | What was still missing |
|---|---|---|---|---|
| **802.1D** | IEEE, 1990 | One for every VLAN (CST) | Loops | Slow, and can't share load between links |
| **PVST** | Cisco | One per VLAN | Each VLAN can have its own root, so links share the load | Only works on ISL trunks, still slow |
| **PVST+** | Cisco | One per VLAN | Works on 802.1Q trunks, and with 802.1D switches | Still 30 to 50 seconds |
| **802.1w RSTP** | IEEE, 2001 | One for every VLAN | Recovers in a few seconds or less | Can't share load |
| **Rapid PVST+** | Cisco | One per VLAN | RSTP speed for each VLAN | Many VLANs means many trees and more CPU |
| **802.1s MST** | IEEE, 2002 | One per group of VLANs | Fast, with only a few trees | More to configure, see [chapter 4](/notes/encor/ch04-mst/) |

Catalyst switches run PVST+, Rapid PVST+ or MST. All of them still work with 802.1D.

## Key terms

| Term | Meaning |
|---|---|
| **Root bridge** | Top of the tree. All its ports are designated. |
| **Root port** | The port closest to the root. One per switch, none on the root. |
| **Designated port** | Forwards away from the root. One per link. |
| **Configuration BPDU** | Sent from the root down. Used to build the tree. |
| **TCN BPDU** | Sent up towards the root when a link changes |
| **Bridge ID** | Priority (4 bits) + VLAN (12 bits) + MAC |

Default priority is 32768 and the VLAN number gets added, so VLAN 1 shows **32769** and VLAN 10 shows **32778**. Only 4 bits are left for the priority, so it goes in steps of 4096.

## The four rules

Work through them in this order, every time. Lowest always wins, and you stop at the first difference.

| Rule | Chooses | How many |
|---|---|---|
| **1** | Root bridge | One per tree |
| **2** | Root port | One on every switch except the root |
| **3** | Designated port | One on every link |
| **4** | Blocked ports | Everything left over |

**Rule 1: pick the root.** Every switch starts by saying it's the root, then gives up when it hears a better BPDU. Lowest priority wins, then lowest MAC.

**Rule 2: pick each switch's root port.** Stand on the switch and compare its ports:

1. Path cost to the root
2. Neighbour's priority
3. Neighbour's MAC
4. Neighbour's port priority
5. Neighbour's port number

**Rule 3: pick each link's designated port.** Stand on the link and compare its two ends:

1. The switch's path cost to the root
2. The switch's priority
3. The switch's MAC

On the root, every port is designated.

**Rule 4: block what's left.** A port that is neither root nor designated blocks. It still listens for BPDUs, so it can take over.

## Path cost

The root advertises 0. Each switch adds the cost of the port the BPDU **came in on**, not the one it goes out of.

| Link | Short cost | Long cost |
|---|---|---|
| 10 Mbps | 100 | 2,000,000 |
| 100 Mbps | 19 | 200,000 |
| 1 Gbps | 4 | 20,000 |
| 10 Gbps | 2 | 2,000 |
| 20 Gbps | 1 | 1,000 |
| 100 Gbps | 1 | 200 |

The short method is the usual default, and it can't tell anything from 20 Gbps up apart. If you move to long, change every switch.

## Timers

| Timer | Default | What it controls |
|---|---|---|
| **Hello** | 2 s | How often BPDUs go out |
| **Max age** | 20 s | How long old BPDU info is trusted |
| **Forward delay** | 15 s | Time in listening, and again in learning |

## 802.1D port states

| State | Learns MACs | Forwards | Lasts |
|---|---|---|---|
| Disabled | No | No | Port is shut |
| Blocking | No | No | Until it's needed |
| Listening | No | No | 15 s |
| Learning | Yes | No | 15 s |
| Forwarding | Yes | Yes | Normal state |
| Broken | No | No | Until the problem is fixed |

Blocking only receives BPDUs. Listening and later states send them too.

## Recovery time with classic STP

| Failure | What has to run out | Time |
|---|---|---|
| A link that was already blocked | Nothing | No outage |
| Root port down, blocked port on the **same** switch | Listening + learning | 30 s |
| Root port down, blocked port on **another** switch | Max age + listening + learning | 50 s |
| Link stays up but BPDUs stop | Max age + listening + learning | 50 s |

## Topology changes

1. The switch that sees the change sends a TCN out its root port, and it's passed up to the root.
2. The root sends its BPDUs with the topology change flag set.
3. Every switch drops its MAC aging time from **300 to 15 seconds**, so old entries clear out fast.

The cost is extra flooding while the table refills. To trace where changes come from, `show spanning-tree vlan 10 detail` gives the count, the time of the last one and the port it came from. Follow that port.

## RSTP

| State | Learns MACs | Forwards | Replaces |
|---|---|---|---|
| **Discarding** | No | No | Disabled, blocking, listening |
| **Learning** | Yes | No | Learning |
| **Forwarding** | Yes | Yes | Forwarding |

| Role | Meaning |
|---|---|
| **Root** and **designated** | Same as before |
| **Alternate** | Spare path to the root through another switch |
| **Backup** | Spare link onto the same shared segment, like a hub |

| Port type | Meaning |
|---|---|
| **Edge** | A host port, same as PortFast |
| **Non-edge** | Has received a BPDU |
| **Point-to-point** | Full duplex to another switch |

**The handshake:** two switches on a full-duplex link each send a **proposal** to be the designated port. The one with the worse bridge ID makes its port the root port, holds its other non-edge ports in discarding and sends back an **agreement**. Both ends forward, and it repeats with the next switch down.

- Missing BPDUs are noticed after 3 hellos, which is **6 seconds**.
- If the other side doesn't answer, the port falls back to the slow 802.1D timers.

{{< callout type="warning" >}}
That's why a PC port still waits about 30 seconds with RSTP, unless you turn on PortFast. See [chapter 3](/notes/encor/ch03-stp-tuning/).
{{< /callout >}}

## Reading show spanning-tree

| You see | It means |
|---|---|
| This bridge is the root | You're on the root |
| `Altn BLK` | Blocked, a spare path to the root |
| `P2p` | Full-duplex link |
| `P2p Edge` | PortFast is on |
| `*TYPE_Inc` | The two ends don't match, often access on one side and trunk on the other |

To find the root, run `show spanning-tree root`, see what's on the root port with CDP or LLDP, move to that switch and repeat until the cost is 0.

If a VLAN is missing from a trunk, check the allowed VLAN list first.

## In short

- Layer 2 frames have no TTL, so a loop never ends by itself. STP **blocks** the extra links.
- The lowest **bridge ID** becomes the root. Set it yourself, or an old switch may win.
- Classic STP takes **30 to 50 seconds** to recover. RSTP uses a handshake, so it's almost instant.

## Commands

| To do | Command |
|---|---|
| Turn on Rapid PVST+ | `spanning-tree mode rapid-pvst` |
| Use long path cost | `spanning-tree pathcost method long` |
| Change the timers | `spanning-tree vlan 10 hello-time 2`, `forward-time 15`, `max-age 20` |
| See the root and the cost to it | `show spanning-tree root` |
| See one VLAN | `show spanning-tree vlan 10 [detail]` |
| See one port, with BPDU counts | `show spanning-tree interface gi1/0/1 detail` |

## Labs

[root bridge](https://github.com/baltejgiri/project-encor/tree/main/ch02-spanning-tree/root-bridge), [port roles](https://github.com/baltejgiri/project-encor/tree/main/ch02-spanning-tree/port-roles), [building the tree](https://github.com/baltejgiri/project-encor/tree/main/ch02-spanning-tree/building-the-tree), [link failures](https://github.com/baltejgiri/project-encor/tree/main/ch02-spanning-tree/link-failures), [RSTP](https://github.com/baltejgiri/project-encor/tree/main/ch02-spanning-tree/rstp)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 2
