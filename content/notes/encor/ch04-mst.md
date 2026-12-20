---
title: "Multiple Spanning Tree Protocol (MST)"
linkTitle: "Ch 4: MST"
description: "One tree per instance instead of one per VLAN. How MST regions and instances work, how to tune them, and the two mistakes that cut a VLAN off."
weight: 4
date: 2026-12-20T04:00:00-08:00
tags: [ccnp, encor, spanning-tree]
categories: [Networking, CCNP]
blogPost: true
---

*CCNP ENCOR 350-401, Official Cert Guide chapter 4*

## In short

- MST runs **one tree per instance**, and many VLANs share an instance.
- Switches are in the same **region** only if the name, revision and VLAN map all match.
- **Instance 0** runs on every port in the region. VLANs sit there until you map them somewhere else.

## Why MST

| | Trees | The catch |
|---|---|---|
| **CST** (802.1D) | One for all VLANs | No load sharing, every VLAN blocks the same link |
| **PVST+** (Cisco) | One per VLAN | Too many trees and BPDUs with a lot of VLANs |
| **MST** (802.1s) | One per instance | Every switch needs the same map |

In my lab, 5 VLANs meant 5 trees on one switch with PVST+, and 3 after moving to MST.

## Key terms

| Term | Meaning |
|---|---|
| **Region** | Switches with the same name, revision and VLAN map. From outside it looks like one big switch. |
| **IST** | Instance 0. Always there, on every port, and the only one that talks to the outside. |
| **MSTI** | Instances 1 to 15. They never leave the region. |
| **Boundary port** | Faces another region, or a switch running another type of spanning tree |

There's only **one BPDU** per port, however many instances you have. It's the IST's BPDU, with the others added inside. Timers come from the IST too.

## Configuration

```cisco
spanning-tree mode mst
!
spanning-tree mst configuration
 name ENCOR
 revision 1
 instance 1 vlan 10,20
 instance 2 vlan 30,40
!
spanning-tree mst 0-1 root primary
spanning-tree mst 2 root secondary
```

Use the same name, revision and map on every switch. On the second core switch, swap primary and secondary so both uplinks carry traffic. Set a root for instance 0 as well, or the lowest MAC gets it.

## Checking it

| Command | What to look for |
|---|---|
| `show spanning-tree mst configuration` | Name, revision and which VLANs are in each instance |
| `show spanning-tree mst` | Roles and states, with the VLANs next to each instance |
| `show spanning-tree mst interface gi1/0/1` | One port in every instance, and whether it's a boundary |
| `show spanning-tree` | Shows MST0, MST1 and so on, but not the VLANs |

The priority has the instance number added, so 24576 shows as **24577** in instance 1. MST uses the long path cost, so a 1 Gbps port costs 20,000.

## Tuning

Same knobs as [chapter 3](/notes/encor/ch03-stp-tuning/), but per instance.

| Knob | Set it on |
|---|---|
| `spanning-tree mst 1 cost 1` | The switch choosing its root port |
| `spanning-tree mst 1 port-priority 64` | The upstream switch |

## Two common mistakes

MST looks at instances, not VLANs. It doesn't care which VLANs a trunk allows.

| Mistake | What happens | Fix |
|---|---|---|
| **User VLANs left in instance 0** | Instance 0 runs on every link, even access ports. It can block the only link a VLAN uses. | Map user VLANs to another instance |
| **Pruning one VLAN off a trunk** | The tree doesn't move, so that VLAN loses its path while the others keep working | Remove all the VLANs of an instance together, or none |

## At the region boundary

A PVST+ switch doesn't understand MST BPDUs. So the boundary port sends a copy of instance 0's information for **every VLAN**, which is called **PVST simulation**. Coming in, it uses only the VLAN 1 BPDU for instance 0.

| Design | Result |
|---|---|
| **Region is root for every VLAN** | Recommended. The PVST+ switch blocks its own extra link and can still share load by VLAN. |
| **PVST+ side is root for every VLAN** | Works, but a boundary port forwards or blocks all VLANs together, so no load sharing |
| **A mix of both** | The boundary port goes **root inconsistent** and blocks |

That last check keeps the network loop free, but it can cut off whatever is behind the port. Give instance 0 a better priority than any PVST+ switch and it won't come up.

{{< callout type="info" >}}
Moving to MST: plan the instances and roots first, keep it to one region if you can, then start with the core and work out to the access switches.
{{< /callout >}}

## Labs

[MST basics](https://github.com/baltejgiri/project-encor/tree/main/ch04-mst/mst-basics), [MST tuning](https://github.com/baltejgiri/project-encor/tree/main/ch04-mst/mst-tuning), [region boundary](https://github.com/baltejgiri/project-encor/tree/main/ch04-mst/region-boundary)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 4
