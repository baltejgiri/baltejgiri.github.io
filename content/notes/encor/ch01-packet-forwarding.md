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
- A router rewrites the **MAC addresses at every hop**. The IP addresses stay the same.
- **CEF** is the normal path. It uses the FIB (from the routing table) and the adjacency table (from ARP).

## Ways to give a switch or router an IP

| Type | Use it for | Remember |
|---|---|---|
| **Subinterface** | Router on a stick | One per VLAN |
| **SVI** | The gateway for a VLAN | Needs the VLAN and one port up in it |
| **Routed port** | Point-to-point links | `no switchport` |

## How packets get switched

| | Who does the work |
|---|---|
| **Process switching** | The CPU, for every packet. Now only for traffic to the router itself and packets CEF can't handle. |
| **Software CEF** | The CPU, using tables built ahead of time |
| **Hardware CEF** | ASICs and NPUs |

## CAM and TCAM

| | CAM | TCAM |
|---|---|---|
| Answers | Match, no match | Match, no match, don't care |
| Holds | MAC table | ACLs, QoS, routes |

TCAM space is limited. An **SDM template** sets how it's divided.

## Commands

```cisco
show vlan brief
show interfaces trunk
show mac address-table
show ip arp
show ip cef 10.3.3.0 detail
show sdm prefer
```

{{< callout type="warning" >}}
`switchport trunk allowed vlan 30` replaces the whole list. On a live trunk use `add 30` or `remove 30`.
{{< /callout >}}

Labs: [packet forwarding](https://github.com/baltejgiri/project-encor/tree/main/labs/day12)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 1
