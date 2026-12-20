---
title: "Packet Forwarding"
linkTitle: "Ch 1: Packet forwarding"
description: "How a frame crosses a switch, how a packet crosses a router, and what CEF, CAM and TCAM do to make it fast."
weight: 1
date: 2026-12-20T01:00:00-08:00
tags: [ccnp, encor, vlans, cef]
categories: [Networking, CCNP]
blogPost: true
---

*CCNP ENCOR 350-401, Official Cert Guide chapter 1*

## In short

- A switch **learns** from the source MAC and **forwards** on the destination MAC.
- A router forwards on the destination IP. It rewrites the **MAC addresses at every hop**, and the IP addresses stay the same.
- **CEF** is the normal path through a router. It uses the FIB (from the routing table) and the adjacency table (from ARP).

## Collision and broadcast domains

| | What it is | What splits it |
|---|---|---|
| **Collision domain** | Devices that can hear each other transmit. Only one can talk at a time (CSMA/CD, half duplex). | Every switch port |
| **Broadcast domain** | Everyone who gets the same broadcast | VLANs and routers |

A hub repeats everything out every port. A switch sends a frame only where it needs to go, so each port can run full duplex.

A switch still **floods** broadcasts, and any frame whose destination MAC it doesn't know yet. Both go out every port in the VLAN except the one they came in on.

## VLANs

A VLAN splits one switch into several broadcast domains. Devices in different VLANs need a router or a Layer 3 switch to talk.

**802.1Q tag**, 32 bits, added only on trunks:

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

## Access and trunk ports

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

## MAC address table

- Each entry is a MAC, a port and a VLAN. It ages out after **300 seconds** of silence.
- Many MACs on one port means there's another switch, a hub or a virtual switch behind it.
- The table sits in **CAM**, memory you search by content instead of by address.

## Layer 3 forwarding

The host checks its own subnet mask first:

| Destination | What the host does |
|---|---|
| **Same subnet** | ARPs for the destination's MAC and sends straight to it |
| **Another subnet** | Finds the next hop (static route, default gateway or routing protocol) and ARPs for **its** MAC |

ARP maps an IP to a MAC. The request is a broadcast, and the reply is unicast.

| Hop | Source MAC | Destination MAC | Source IP | Destination IP |
|---|---|---|---|---|
| PC-A to R1 | PC-A | R1 | PC-A | PC-B |
| R1 to PC-B | R1 (other port) | PC-B | PC-A | PC-B |

## Where the IP address goes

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

When the interface is up/up, its network goes in the routing table as **connected**, with administrative distance 0. Nothing beats that.

## How packets get switched

| | Who does the work |
|---|---|
| **Process switching** | The CPU, for every packet. Also called the slow path. |
| **Software CEF** | The CPU, using tables built ahead of time |
| **Hardware CEF** | ASICs, TCAM and NPUs. Software CEF only programs them. |

Some packets still get **punted** to the CPU: traffic to or from the router itself, packets with IP options, and packets with no ARP entry yet.

CEF uses two tables:

| Table | Built from | Holds |
|---|---|---|
| **FIB** | Routing table (RIB) | Every prefix and its next hop |
| **Adjacency table** | ARP table | Next-hop MAC, outgoing interface and its MAC |

For each packet the router rewrites both MACs, lowers the TTL by 1, recalculates the IP checksum and sends it out. If the ARP entry is missing (a **glean**), the CPU has to ARP first.

**Centralized or distributed:** either the route processor makes every decision, or each line card has its own copy of the tables (**dCEF**) and the packet skips the route processor.

## CAM, TCAM and SDM

| | CAM | TCAM |
|---|---|---|
| Answers | Match, no match | Match, no match, don't care |
| Looks at | One thing, the MAC | Many fields at once |
| Used for | MAC table | ACLs, QoS, routes |

A TCAM entry is **value, mask, result**: what to match, which bits matter, and what to do. All the lookups run at the same time, so a long ACL is as fast as a short one.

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

## Labs

[VLANs and trunks](https://github.com/baltejgiri/project-encor/tree/main/ch01-packet-forwarding/vlans-and-trunks), [trunk tickets](https://github.com/baltejgiri/project-encor/tree/main/ch01-packet-forwarding/trunk-tickets), [Layer 3 interfaces](https://github.com/baltejgiri/project-encor/tree/main/ch01-packet-forwarding/layer-3-interfaces), [CEF forwarding](https://github.com/baltejgiri/project-encor/tree/main/ch01-packet-forwarding/cef-forwarding)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 1
