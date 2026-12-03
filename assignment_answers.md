# Pyro Internship Assignment — SS7 / Telecom Signalling

**Candidate:** [Your Name]  
**Scope:** Answers to the visible questions on page 1 of the supplied assignment.

> **Source note:** Only page 1 was provided. Part C shows only its heading (“SQL analysis — 25 marks”);
> its actual questions are not visible. The SQL/Python examples in this repository are demonstration
> work based on the company overview and must be aligned with the missing instructions.

## Part A — SS7 basics

### 1. Explain the SS7 protocol stack (MTP1, MTP2, MTP3, SCCP, TCAP, MAP) and each layer's role.

SS7 is a signalling system used by telecom networks to exchange control messages. It is separate
from the user voice path and supports functions such as call setup, mobility management and SMS.

- **MTP1 (Message Transfer Part 1):** defines the physical signalling link, such as the electrical
  and physical characteristics used to carry bits.
- **MTP2:** provides reliable transfer over one signalling link. It handles framing, error detection,
  acknowledgements and retransmission.
- **MTP3:** routes signalling messages between signalling points. It uses point codes and manages
  signalling network traffic.
- **SCCP (Signalling Connection Control Part):** adds capabilities such as Global Title addressing,
  additional routing and connection-oriented or connectionless transfer. It supports applications
  that need more flexible addressing than MTP3 alone.
- **TCAP (Transaction Capabilities Application Part):** manages request/response transactions
  between applications, allowing multiple operations to be associated with a dialogue.
- **MAP (Mobile Application Part):** contains mobile-network operations used by GSM/UMTS core
  network elements, including location update, subscriber data, authentication-related exchanges
  and SMS routing/delivery.

A common conceptual stack for a MAP transaction is **MTP1 → MTP2 → MTP3 → SCCP → TCAP → MAP**.
In SIGTRAN networks, IP-based transport and adaptation layers such as SCTP and M3UA can carry
SS7 user signalling instead of traditional TDM signalling links.

### 2. What do the HLR, VLR/MSC and SMSC each do in a mobile network?

- **HLR (Home Location Register):** the operator's central subscriber database. It stores
  subscription information and the current serving-network location information needed to reach
  a subscriber.
- **VLR (Visitor Location Register):** stores temporary subscriber and service information for
  subscribers currently served by an MSC area. It reduces the need to repeatedly access the HLR.
- **MSC (Mobile Switching Centre):** controls circuit-switched mobile services in its area and
  coordinates mobility and call/SMS delivery with other network elements. In an integrated
  MSC/VLR, both switching and visitor-register functions are provided together.
- **SMSC (Short Message Service Centre):** stores and forwards SMS messages. For a mobile-terminated
  message, it obtains routing information and forwards the message towards the serving MSC.

In short, the HLR knows the subscriber profile and serving location, the VLR/MSC serves the
subscriber locally, and the SMSC stores and delivers text messages.

### 3. What is the difference between IMSI and MSISDN? Which one does the network use for routing inside the core network?

- **IMSI (International Mobile Subscriber Identity):** identifies the mobile subscription in the
  operator's network. It is stored on the SIM/USIM and is used for subscriber identification and
  internal mobility/subscriber procedures.
- **MSISDN (Mobile Station International Subscriber Directory Number):** is the subscriber's
  dialable telephone number, used by people and external networks to address the subscriber.

They are different identifiers and are not interchangeable. In an MT-SMS example, the SMSC starts
with the destination **MSISDN** and asks the HLR using **SendRoutingInfoForSM**. The HLR response
provides routing data, commonly including the subscriber IMSI and serving MSC address. The SMSC
then uses that returned network routing information to forward the message to the serving MSC.
Therefore, it is inaccurate to say that only one identifier is used at every stage: MSISDN is the
initial destination address, while IMSI and MSC routing information support subsequent core-network
delivery.

### 4. What are a Global Title (GT) and Global Title Translation (GTT), and why does SCCP need them?

A **Global Title (GT)** is an address represented in a network-wide format, often containing digits
and information such as numbering plan and nature of address. It can identify a destination
application or network service without the sender needing to know the destination signalling
point's point code.

**Global Title Translation (GTT** is the process of examining a GT and translating it into routing
information, such as a destination point code and subsystem number, or another GT for further
translation. SCCP supports GT addressing and GTT so that a message can be routed across the
signalling network even when the originating node does not know the final destination point code.
This provides flexible, scalable addressing for MAP services.

### 5. What happens when an SMS cannot be delivered because the subscriber is absent? Explain MWD and Alert Service Centre.

If the serving network reports that the subscriber is temporarily unavailable, the SMSC cannot
complete delivery at that time. The network can retain the message and arrange another delivery
attempt when the subscriber becomes reachable.

- **Message Waiting Data (MWD):** subscriber-related information maintained by the network to
  indicate that one or more messages are waiting for a temporarily unavailable subscriber.
  The HLR can record that messages are pending and the relevant message-service information.
- **Alert Service Centre (AlertSC):** when the subscriber becomes reachable again, the HLR can
  notify the relevant SMS service centre so it can retry delivery. In MAP terminology, an alert
  service centre procedure is used to inform the SMSC that delivery can be attempted again.

The exact retry policy, timers and stored fields depend on the operator implementation. The key
idea is **store the undelivered message, record the waiting condition, and trigger a later retry
when the subscriber is available**.

## Part B — Call flow

### 6. MT-SMS flow between SMSC, HLR, MSC/VLR and handset

1. An application or originating subscriber submits an SMS to the **SMSC** for a destination
   MSISDN.
2. The SMSC sends **MAP SendRoutingInfoForSM (SRI-SM)** to the subscriber's **HLR**, asking for
   current routing information.
3. The HLR checks the subscriber record and returns the subscriber's IMSI and serving MSC address
   (or an appropriate error if routing is unavailable).
4. The SMSC sends **MAP MT-ForwardSM** towards the serving **MSC** using the returned routing data.
5. The MSC/VLR pages or otherwise reaches the handset through the radio access network and passes
   the SMS to the mobile station.
6. The handset/network returns a delivery result. The MSC returns the corresponding MAP result or
   error to the SMSC.
7. The SMSC records the outcome and may return a delivery report to the originating service or
   submitter, depending on the requested report and implementation.

**Operations explicitly requested in the assignment:** `SendRoutingInfoForSM` and `MT-ForwardSM`.
The diagram is in `docs/call_flows.md`.

### 7. First attach with temporary IMSI, OTA configuration and delivery report

The visible assignment gives this sequence:

`SendAuthenticationInfo → UpdateLocation → InsertSubscriberData → SRI-SM → MT-ForwardSM → delivery report`

A clear interpretation is:

1. A new SIM first attaches and is temporarily identified using a **temporary IMSI (TMSI)** in
   the radio/core procedures. TMSI is a temporary identity; it is not the same as the permanent IMSI.
2. During subscriber registration, authentication-related information is obtained through the
   **SendAuthenticationInfo** procedure between the serving network and HLR/AuC-related subscriber
   functions.
3. The serving MSC/VLR performs **UpdateLocation** with the HLR to register the subscriber's
   current serving area.
4. The HLR sends **InsertSubscriberData** to the VLR so the serving node receives the subscriber's
   service profile.
5. The operator's provisioning workflow triggers an OTA configuration message. The SMSC uses
   **SendRoutingInfoForSM (SRI-SM)** to obtain the serving MSC routing information.
6. The SMSC sends the OTA payload using **MT-ForwardSM** via the serving MSC to the handset.
7. The handset/network returns the delivery result, and the SMSC records the delivery report.

The assignment's shorthand omits lower-level radio signalling and OTA application-layer details.
Actual SIM OTA security and command formats depend on the SIM platform and operator provisioning
system. The sequence diagram is a simplified, conceptual view.

## Part C — SQL analysis

The supplied image ends immediately after the Part C heading. No SQL questions, table definitions,
or expected output are visible. To avoid inventing the assignment requirements, this repository
includes a **sample SMS operations analytics exercise** based on the company description:

- delivery success rate;
- average delivery time;
- delivery outcomes by network/route;
- failed or pending message counts.

See `sql/schema.sql`, `sql/analysis_queries.sql`, and `python/analyze_sms.py`. Replace or extend
these examples after obtaining the remaining assignment pages.
