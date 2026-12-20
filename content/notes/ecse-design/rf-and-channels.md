---
title: "Wi-Fi Signal, Channels and Airtime"
linkTitle: "1: Signal and channels"
description: "dB math, signal to noise, which channels to use in each band, and why airtime is what really runs out."
weight: 1
date: 2026-12-20T06:00:00-08:00
tags: [wifi, wireless, ecse]
categories: [Networking, Wireless]
blogPost: true
---

*Ekahau ECSE Design, part 1*

## In short

- Only one device at a time can talk on a channel, so **airtime** is what runs out first.
- The signal has to be well above the noise. That gap is the **SNR**.
- Wider channels are faster for one client but leave fewer channels to share around.

## dB math

| Change | Power |
|---|---|
| +3 dB | Doubles |
| -3 dB | Halves |
| +10 dB | 10 times more |
| -10 dB | 10 times less |

**0 dBm = 1 mW**, so 20 dBm is 100 mW and 17 dBm is 50 mW.

**EIRP** = transmit power - cable loss + antenna gain.

## Channels

| Band | Use | Remember |
|---|---|---|
| **2.4 GHz** | 1, 6 and 11 at 20 MHz | Crowded |
| **5 GHz** | 20 or 40 MHz | 52 to 144 are DFS, so an AP moves if it detects radar |
| **6 GHz** | Room for wider channels | Needs WPA3 or Enhanced Open |

## Interference

| | Same channel | Overlapping channels |
|---|---|---|
| **What happens** | Devices take turns | Frames get corrupted |
| **Fix** | Lower power, narrower channels | Use channels that don't overlap |

## Roaming

The **client** decides when to roam. 802.11k tells it which APs are nearby, 802.11v suggests a better one, and 802.11r makes the move faster.

{{< callout type="warning" >}}
More power isn't better coverage. A phone can't shout back as loud as the AP, and a loud AP makes more devices wait.
{{< /callout >}}

Source: my notes from the Ekahau ECSE Design course, December 2026
