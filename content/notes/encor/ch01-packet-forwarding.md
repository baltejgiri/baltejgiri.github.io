---
title: "Packet Forwarding"
linkTitle: "Ch 1: Packet forwarding"
description: "How a frame crosses a switch, how a packet crosses a router, and what CEF, CAM and TCAM do to make it fast. With lab output to prove it."
weight: 1
date: 2026-12-20T01:00:00-08:00
tags: [ccnp, encor, vlans, cef]
categories: [Networking, CCNP]
blogPost: true
---

*CCNP ENCOR 350-401, Official Cert Guide chapter 1*

## In short

- A **switch** learns from the **source MAC** and forwards on the **destination MAC**.
- A **router** forwards on the **destination IP**. It rewrites the MAC addresses at every hop, and the IP addresses stay the same.
- **CEF** makes routing fast by preparing the answers ahead of time: the **FIB** says where to send the packet, and the **adjacency table** has the Ethernet header ready.

## Four tables to keep apart

Most of this chapter is about knowing which table answers which question.

| Table | Question it answers | Maps | Filled by |
|---|---|---|---|
| **MAC table** | Which port is this MAC on? | MAC and VLAN → port | Source MAC of incoming frames |
| **ARP cache** | Which MAC has this IP? | IP → MAC | ARP requests and replies |
| **FIB** | Where does this IP go next? | Prefix → next hop and interface | The routing table (RIB) |
| **Adjacency table** | What header do I put on it? | Next hop → ready-made Layer 2 header | The ARP cache |

PCs have an ARP cache but no MAC table. A Layer 2 switch forwards with the MAC table alone. A Layer 3 switch uses all four.

## How does a switch learn and forward?

For every frame that comes in, the switch does two things:

1. **Learn.** Save the **source** MAC with the port and VLAN it came in on.
2. **Forward.** Look up the **destination** MAC in that VLAN.

| Destination MAC | What the switch does |
|---|---|
| Known | Sends it out of that one port |
| **Unknown unicast** | Floods it |
| **Broadcast** | Floods it |
| Multicast | Floods it, unless a feature like IGMP snooping knows who wants it |

**Flooding** means every forwarding port in the same VLAN, except the one the frame came in on.

Broadcasts and unknown unicasts are both flooded, but for different reasons. A broadcast is **meant** for everyone. An unknown unicast is meant for one device, and the switch doesn't know where it is.

An entry is removed after **300 seconds** of silence. Every new frame from that MAC restarts the timer, so a dynamic entry tells you the device sent something in the last 5 minutes.

Many MACs on one port means there's another switch, a hub or a virtual switch behind it.

### Seeing it in the lab

Three switches in a triangle, one PC on each. Spanning tree blocks SW2 Gi0/2 and SW3 Gi0/2.

```text
PC1 --- SW1 ===== two links ===== SW2 --- PC2
         |                         |
         +---------- SW3 ----------+
                      |
                     PC3
```

I cleared the MAC tables on all three switches, but PC1 still had PC2's MAC in its ARP cache. Then PC1 pinged PC2 three times, with a capture running on **PC3's** link. Only one packet showed up:

```text
10.1.1.11 → 10.1.1.12   ICMP   Echo (ping) request   seq=0   ttl=64
```

- **Ping 1** was flooded. PC1 skipped ARP because it knew the MAC, but SW1 didn't know the port.
- **The reply** never reached PC3. The switches had just learned where PC1 is.
- **Pings 2 and 3** went straight to PC2. SW1 had learned its port from the reply.

Clearing a switch's MAC table does nothing to a PC's ARP cache. They are separate tables on separate devices.

{{< callout type="info" >}}
A switch learns only from frames it accepts. SW2 and SW3 are cabled together, but SW3 learned PC2 on the port towards SW1, because its direct port was blocked. The MAC table shows the path frames really take, not the cabling.
{{< /callout >}}

## What splits a collision domain and a broadcast domain?

| | What it is | What splits it |
|---|---|---|
| **Collision domain** | Devices that can hear each other transmit. Only one can talk at a time (CSMA/CD, half duplex). | Every switch port |
| **Broadcast domain** | Everyone who gets the same broadcast | VLANs and routers |

A hub repeats everything out of every port, so all its ports share one collision domain. A switch gives each port its own, so each port can run full duplex.

## Why use VLANs?

A VLAN splits one switch into several broadcast domains. That means less flooding, and any port can join any VLAN. Devices in different VLANs need a router or a Layer 3 switch to talk.

On a trunk, the switch adds an **802.1Q tag** so the other end knows which VLAN the frame belongs to. The tag is 32 bits:

| Field | Bits | What it does |
|---|---|---|
| TPID | 16 | Always 0x8100, marks the frame as tagged |
| PCP | 3 | Class of service, for QoS |
| DEI | 1 | Can be dropped if the link is congested |
| VLAN ID | 12 | Which VLAN the frame belongs to |

| VLAN | Use |
|---|---|
| 0 | Reserved for 802.1p |
| 1 | Default, can't be changed or deleted |
| 2 to 1001 | Normal range |
| 1002 to 1005 | Reserved, can't be deleted |
| 1006 to 4094 | Extended range |

## Access port or trunk?

| | Access | Trunk |
|---|---|---|
| Carries | One VLAN | Many VLANs |
| Tags | None | All except the native VLAN |
| Used for | PCs, printers | Switches, routers, firewalls, hypervisors |

```cisco
vlan 10
 name PCs
!
interface gi1/0/15
 switchport mode access
 switchport access vlan 10
!
interface gi1/0/2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,20,99
```

- **Native VLAN:** frames without a tag belong to it. It's VLAN 1 by default and has to match on both ends. Use an unused VLAN.
- **Allowed VLANs:** keeps flooding away from switches that don't need a VLAN, and lets you spread VLANs over different trunks.

{{< callout type="warning" >}}
`switchport trunk allowed vlan 30` replaces the whole list. On a live trunk use `add 30` or `remove 30`.
{{< /callout >}}

## What happens before a host sends a packet?

The host compares the destination IP with its own subnet:

| Destination | What the host does |
|---|---|
| **Same subnet** | ARPs for the destination's MAC and sends straight to it |
| **Another subnet** | Finds the next hop, usually the default gateway, and ARPs for **its** MAC |

**ARP** finds the MAC for an IP. The request is a **broadcast**, because the sender doesn't know the MAC yet. The reply is a **unicast**, because the request carried the sender's MAC.

A router on the way changes the MACs, never the IPs (unless NAT is involved):

| Hop | Source MAC | Destination MAC | Source IP | Destination IP |
|---|---|---|---|---|
| PC-A to R1 | PC-A | R1 | PC-A | PC-B |
| R1 to PC-B | R1 (other port) | PC-B | PC-A | PC-B |

MAC addresses get the frame to the **next device**. IP addresses get the packet to the **final one**.

## Where does the IP address go?

| Type | Use it for | Remember |
|---|---|---|
| **Routed interface** | A router port | A second IPv4 address needs `secondary`. IPv6 doesn't. |
| **Subinterface** | Router on a stick, one per VLAN | Needs `encapsulation dot1Q` |
| **SVI** | The gateway for a VLAN on a Layer 3 switch | The VLAN has to exist with at least one port up in it |
| **Routed port** | Point-to-point links from a switch | `no switchport`, so no VLAN or spanning tree on it |

```cisco
interface gi0/0/1.10
 encapsulation dot1Q 10
 ip address 10.10.10.2 255.255.255.0
!
interface vlan 10
 ip address 10.10.10.1 255.255.255.0
 ipv6 address 2001:db8:10::1/64
 no shutdown
!
interface gi1/0/14
 no switchport
 ip address 10.20.20.1 255.255.255.0
```

When the interface is up/up, its network goes in the routing table as **connected**, with administrative distance 0. Nothing beats that. A Layer 3 switch may also need `ip routing` before it routes between VLANs.

Don't assume an SVI is up. In my lab, `interface vlan 1` came up **administratively down** and needed `no shutdown`.

## How does CEF forward a packet?

| Method | Who does the work |
|---|---|
| **Process switching** | The CPU, for every packet. Also called the slow path. |
| **Software CEF** | The CPU, using tables built ahead of time |
| **Hardware CEF** | ASICs, TCAM and NPUs. Software CEF only programs them. |

With CEF, each packet goes through these steps:

1. Look up the destination IP in the **FIB**. The most specific match wins.
2. Get the ready-made header from the **adjacency table**.
3. Rewrite both MACs, lower the TTL by 1 and recalculate the IP checksum.
4. Send it out.

Some packets are still **punted** to the CPU: traffic to or from the router itself, packets with IP options, and packets whose next hop has no ARP entry yet.

### Seeing it in the lab

SW1 has 10.1.1.1/24 on VLAN 1, and I pinged PC2 (10.1.1.12) for the first time.

**Before the ping,** SW1 knows the network but not the PC. This is a **glean**: it has to ARP first.

```text
SW-1#show ip cef 10.1.1.12
10.1.1.0/24
  attached to Vlan1
```

**The ping.** The first packet is lost while SW1 waits for the ARP reply:

```text
SW-1#ping 10.1.1.12
.!!!!
```

**After the ping,** the FIB has a **/32** for PC2, and the adjacency table has its header:

```text
SW-1#show adjacency vlan 1 detail
IP       Vlan1                     10.1.1.12(7)
                                   Encap length 14
                                   5254007F482E5254001580010800
```

Those 14 bytes are a complete Ethernet header:

| Bytes | Value | What it is |
|---|---|---|
| 6 | `5254007F482E` | Destination MAC: PC2 |
| 6 | `525400158001` | Source MAC: SW1's VLAN 1 interface |
| 2 | `0800` | EtherType: IPv4 |

So one lost ping at the start is normal. If you lose more, look for another cause.

**Centralized or distributed:** either the route processor makes every decision, or each line card has its own copy of the tables (**dCEF**) and the packet skips the route processor.

## Why do switches need CAM and TCAM?

Both are memory you search by **content** instead of by address, so a lookup takes the same time however full the table is.

| | CAM | TCAM |
|---|---|---|
| Answers | Match, no match | Match, no match, don't care |
| Looks at | An exact value, such as a MAC | Many fields at once, with a mask |
| Used for | MAC table | ACLs, QoS, routes |

A TCAM entry is **value, mask, result**: what to match, which bits matter, and what to do. All the entries are checked at the same time, so a long ACL is as fast as a short one.

TCAM space is limited and gets divided up at boot. If a section fills, the extra goes to the CPU and the switch slows down. An **SDM template** sets the split.

- Changing it needs a reload, and every switch in a stack must use the same one.
- IPv6 entries take double the space.
- On a Catalyst 9300, `advanced` has room for policy-based routing and `vlan` has none.

## Commands

| To see | Command |
|---|---|
| VLANs and their ports | `show vlan brief` |
| Trunks, native and allowed VLANs | `show interfaces trunk` |
| One port's Layer 2 settings | `show interfaces gi1/0/5 switchport` |
| Status, VLAN, speed and duplex | `show interfaces status` |
| Learned MACs | `show mac address-table dynamic` |
| ARP table | `show ip arp` |
| Interfaces with an IP | `show ip interface brief \| exclude unassigned` |
| CEF entry and adjacency | `show ip cef 10.3.3.0 detail`, `show adjacency detail` |
| TCAM split | `show sdm prefer` (change it with `sdm prefer vlan`) |

In `show interfaces trunk`, the last section lists VLANs that are forwarding. If a VLAN is allowed but missing there, look at spanning tree.

## What I got wrong

- **CAM doesn't forward anything.** It's the memory that stores the MAC table.
- **ARP finds a MAC from an IP,** not the other way round.
- **The FIB is about packets and IP addresses,** not frames.
- **An SVI isn't always up by default.** Check it.
- **A broadcast isn't dropped** because the target is on another switch. Every switch floods it.

## Test yourself

Answer out loud before you open them.

{{< details title="Q1: The switches' MAC tables are empty, but PC1 knows PC2's MAC. What happens to its first ping?" closed="true" >}}
There's no ARP. The ping goes out as a unicast, and the switch floods it because it doesn't know the port.
{{< /details >}}

{{< details title="Q2: Why is the first ping to a new host often lost?" closed="true" >}}
The router or switch has no MAC for it yet. It sends an ARP request, and that first packet is dropped while it waits.
{{< /details >}}

{{< details title="Q3: A packet crosses three routers with no NAT. Which addresses change?" closed="true" >}}
The source and destination MACs change at every hop. The IP addresses stay the same. The TTL drops by 1 at each router.
{{< /details >}}

{{< details title="Q4: Which CEF table is built from the routing table, and which from ARP?" closed="true" >}}
The FIB comes from the routing table. The adjacency table comes from ARP.
{{< /details >}}

{{< details title="Q5: You type `switchport trunk allowed vlan 30` on a trunk that carries VLANs 10 and 20. What happens?" closed="true" >}}
Only VLAN 30 is allowed now, so VLANs 10 and 20 stop crossing. Use `add 30` instead.
{{< /details >}}

{{< details title="Q6: An SVI is configured with `no shutdown` but stays down. What do you check?" closed="true" >}}
That the VLAN exists, and that at least one port in it is up and forwarding.
{{< /details >}}

## Labs

[VLANs and trunks](https://github.com/baltejgiri/project-encor/tree/main/ch01-packet-forwarding/vlans-and-trunks), [trunk tickets](https://github.com/baltejgiri/project-encor/tree/main/ch01-packet-forwarding/trunk-tickets), [Layer 3 interfaces](https://github.com/baltejgiri/project-encor/tree/main/ch01-packet-forwarding/layer-3-interfaces), [CEF forwarding](https://github.com/baltejgiri/project-encor/tree/main/ch01-packet-forwarding/cef-forwarding)

Next: [chapter 2, Spanning Tree Protocol](/notes/encor/ch02-spanning-tree/)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 1
