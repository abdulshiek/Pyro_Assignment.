# SS7 / MAP call-flow diagrams

These are conceptual diagrams for study and documentation. They do not represent every optional
parameter, retry, error path, radio message, or vendor-specific implementation detail.

## 1. Mobile-terminated SMS (MT-SMS)

```mermaid
sequenceDiagram
    participant SRC as Originating service
    participant SMSC as SMSC
    participant HLR as HLR
    participant MSC as Serving MSC/VLR
    participant UE as Handset

    SRC->>SMSC: Submit SMS (destination MSISDN, payload)
    SMSC->>HLR: MAP SendRoutingInfoForSM (MSISDN)
    HLR-->>SMSC: SRI-SM result (IMSI, serving MSC address)
    SMSC->>MSC: MAP MT-ForwardSM (message)
    MSC->>UE: Deliver SMS via radio access network
    UE-->>MSC: Delivery result
    MSC-->>SMSC: MT-ForwardSM result / error
    SMSC-->>SRC: Delivery report (if requested/supported)
```

## 2. New SIM attach, subscriber registration and OTA message

```mermaid
sequenceDiagram
    participant UE as New SIM / handset
    participant MSC as Serving MSC/VLR
    participant HLR as HLR
    participant SMSC as SMSC / OTA platform

    UE->>MSC: Initial attach / temporary identity context (TMSI)
    MSC->>HLR: SendAuthenticationInfo
    HLR-->>MSC: Authentication data / result
    MSC->>HLR: UpdateLocation
    HLR-->>MSC: UpdateLocation result
    HLR->>MSC: InsertSubscriberData
    MSC-->>HLR: InsertSubscriberData result
    Note over SMSC,HLR: Provisioning workflow triggers OTA configuration
    SMSC->>HLR: SendRoutingInfoForSM (SRI-SM)
    HLR-->>SMSC: IMSI + serving MSC routing information
    SMSC->>MSC: MT-ForwardSM (OTA message)
    MSC->>UE: Deliver OTA message
    UE-->>MSC: Delivery result
    MSC-->>SMSC: MT-ForwardSM result
    SMSC-->>SMSC: Store delivery report / status
```

**Important clarification:** TMSI is a temporary subscriber identity used in mobility procedures.
It is not the same as IMSI. The exact attach/authentication message sequence can vary by
technology generation and network implementation. The diagram follows the assignment's requested
high-level MAP operation sequence.
