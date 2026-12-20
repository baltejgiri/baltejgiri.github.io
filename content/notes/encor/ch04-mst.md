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
| **CST** (802.1D) | One for all VLANs | No load sharing |
| **PVST+** (Cisco) | One per VLAN | Too many trees with a lot of VLANs |
| **MST** (802.1s) | One per instance | Every switch needs the same map |

## At the region boundary

A region looks like one big switch from outside, and only instance 0 talks to the outside. Next to PVST+ switches, make the region the root for **every** VLAN. If it's root for only some of them, the boundary port blocks.

## Commands

```cisco
spanning-tree mode mst
spanning-tree mst configuration
 name ENCOR
 revision 1
 instance 1 vlan 10,20
 instance 2 vlan 30,40
!
spanning-tree mst 1 root primary
```

```cisco
show spanning-tree mst configuration
show spanning-tree mst
```

In my lab, 5 VLANs meant 5 trees on one switch with PVST+, and 3 after moving to MST.

{{< callout type="warning" >}}
Don't prune single VLANs off a trunk. Remove all the VLANs of an instance together, or one can lose its only path.
{{< /callout >}}

Labs: [MST basics](https://github.com/baltejgiri/project-encor/tree/main/labs/day24), [MST tuning](https://github.com/baltejgiri/project-encor/tree/main/labs/day25)

Source: *ENCOR 350-401 Official Cert Guide*, 2nd edition, chapter 4
