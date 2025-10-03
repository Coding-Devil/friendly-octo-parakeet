#  Copyright (c) 2025 Nokia - Nokia Proprietary Internal Use Only - All Rights Reserved.
from pydantic import BaseModel

from ai.models.v1.common import FieldSchema

_GENERAL_STATE = {
    "General Information": {
        "type": "object",
        "properties": {
            "site": {
                "type": "string",
                "default": "Ottawa, Canada",
                "x-displayName": "Site Location",
                "x-order": 1,
                "value": ""
            },
            "timeZone": {
                "type": "string",
                "default": "Canada/Eastern",
                "x-displayName": "Time Zone",
                "x-order": 1,
                "value": ""
            },
            "ipNTP": {
                "type": "string",
                "default": "time.nist.gov",
                "x-displayName": "NTP Address",
                "x-order": 1,
                "value": ""
            },
            "ipDNS1": {
                "type": "string",
                "default": "8.8.8.8",
                "x-displayName": "DNS Address (Primary)",
                "x-order": 1,
                "value": ""
            },
            "ipDNS2": {
                "type": "string",
                "default": "8.8.4.4",
                "x-displayName": "DNS Address (Secondary)",
                "x-order": 1,
                "value": ""
            },
            "mcc": {
                "type": "string",
                "default": "901",
                "x-displayName": "MCC",
                "x-order": 1,
                "value": ""
            },
            "mnc": {
                "type": "string",
                "default": "79",
                "x-displayName": "MNC",
                "x-order": 1,
                "value": ""
            },
            "plmn": {
                "type": "string",
                "default": "90179",
                "x-displayName": "PLMN",
                "x-order": 1,
                "value": ""
            },
            "apn": {
                "type": "string",
                "default": "internet",
                "x-displayName": "APN/DNN",
                "x-order": 1,
                "value": ""
            },
            "currentHWName": {
                "type": "string",
                "default": "hp",
                "x-displayName": "Hardware Company",
                "x-order": 1,
                "value": ""
            }
        }
    },
    "Infra and Hub cluster": {
        "type": "object",
        "properties": {
            "clusterName": {
                "type": "string",
                "default": "cluster-1",
                "x-displayName": "Cluster Name",
                "x-order": 1,
                "value": ""
            },
            "domain": {
                "type": "string",
                "default": "example.com",
                "x-displayName": "Cluster Domain",
                "x-order": 1,
                "value": ""
            },
            "vlanId": {
                "type": "string",
                "default": "602",
                "x-displayName": "VLAN ID",
                "x-order": 1,
                "value": ""
            },
            "storageVlanId": {
                "type": "string",
                "default": "607",
                "x-displayName": "Storage VLAN ID",
                "x-order": 1,
                "value": ""
            },
            "machineNetwork": {
                "type": "string",
                "default": "10.9.2.0/24",
                "x-displayName": "Machine Network",
                "x-order": 1,
                "value": ""
            },
            "machineNetworkGW": {
                "type": "string",
                "default": "10.9.2.254",
                "x-displayName": "Machine Network Gateway",
                "x-order": 1,
                "value": ""
            },
            "clusterNetwork": {
                "type": "string",
                "default": "10.128.0.0/14",
                "x-displayName": "Cluster Network",
                "x-order": 1,
                "value": ""
            },
            "serviceNetwork": {
                "type": "string",
                "default": "172.30.0.0/16",
                "x-displayName": "Service Network",
                "x-order": 1,
                "value": ""
            },
            "apiVIP": {
                "type": "string",
                "default": "10.9.2.45",
                "x-displayName": "API VIP",
                "x-order": 1,
                "value": ""
            },
            "ingressVIP": {
                "type": "string",
                "default": "10.9.2.46",
                "x-displayName": "Ingress VIP",
                "x-order": 1,
                "value": ""
            },
            "masterPassword": {
                "type": "string",
                "default": "Nokia123!",
                "x-displayName": "Master Password",
                "x-order": 1,
                "value": ""
            },
            "sshPublicKey": {
                "type": "string",
                "default": "ssh-ed25519 AAAAB3NzaC1yc2EAAAADAQABAAABAQC...",
                "x-displayName": "SSH Public Key",
                "x-order": 1,
                "value": ""
            },
            "cidrNCP": {
                "type": "string",
                "default": "172.16.20.0/23",
                "x-displayName": "Supernet CIDR for NCP",
                "x-order": 1,
                "value": ""
            }
        }
    },
    "Workload Cluster": {
        "type": "object",
        "properties": {
            "cidrCNF": {
                "type": "string",
                "default": "10.255.0.0/16",
                "x-displayName": "Supernet CIDR for CNF",
                "x-order": 1,
                "value": ""
            },
            "oam": {
                "type": "string",
                "default": "10.255.0.0/23",
                "x-displayName": "OAM",
                "x-order": 1,
                "value": ""
            },
            "signaling1": {
                "type": "string",
                "default": "10.255.2.0/23",
                "x-displayName": "Signaling 1",
                "x-order": 1,
                "value": ""
            },
            "signaling2": {
                "type": "string",
                "default": "10.255.4.0/23",
                "x-displayName": "Signaling 2",
                "x-order": 1,
                "value": ""
            },
            "sdlDatabase": {
                "type": "string",
                "default": "10.255.6.0/24",
                "x-displayName": "SDL Database",
                "x-order": 1,
                "value": ""
            },
            "smfDsf1": {
                "type": "string",
                "default": "10.255.7.0/25",
                "x-displayName": "SMF DSF 1",
                "x-order": 1,
                "value": ""
            },
            "smfDsf2": {
                "type": "string",
                "default": "10.255.7.128/25",
                "x-displayName": "SMF DSF 2",
                "x-order": 1,
                "value": ""
            },
            "pgwProvisioning": {
                "type": "string",
                "default": "10.255.8.0/26",
                "x-displayName": "PGW Provisioning",
                "x-order": 1,
                "value": ""
            },
            "li": {
                "type": "string",
                "default": "10.255.9.0/24",
                "x-displayName": "Lawful Intercept (LI)",
                "x-order": 1,
                "value": ""
            }
        }
    },
    "Network Functions": {
        "type": "object",
        "properties": {
            "alms_host_interface": {
                "type": "string",
                "default": "vlan3430",
                "x-displayName": "Alarm Management System (ALMS) Host Interface",
                "x-order": 1,
                "value": ""
            },
            "alms_interface": {
                "type": "string",
                "default": "eth2",
                "x-displayName": "Alarm Management System (ALMS) Physical Interface",
                "x-order": 1,
                "value": ""
            },
            "alms_ipv4_cidr": {
                "type": "string",
                "default": "10.7.30.0/24",
                "x-displayName": "Alarm Management System (ALMS) IPv4 Subnet (CIDR)",
                "x-order": 1,
                "value": ""
            },
            "alms_ipv4_gw": {
                "type": "string",
                "default": "10.7.30.1",
                "x-displayName": "Alarm Management System (ALMS) Default Gateway",
                "x-order": 1,
                "value": ""
            },
            "alms_ipv4_ip": {
                "type": "string",
                "default": "10.7.30.212",
                "x-displayName": "Alarm Management System (ALMS) IPv4 IP Address",
                "x-order": 1,
                "value": ""
            },
            "alms_type": {
                "type": "string",
                "default": "ipv4",
                "x-displayName": "Alarm Management System (ALMS) IP Address Family",
                "x-order": 1,
                "value": ""
            },
            "dnn1": {
                "type": "string",
                "default": "wap1.nokia.com",
                "x-displayName": "Data Network Name 1 (DNN1)",
                "x-order": 1,
                "value": ""
            },
            "dnn2": {
                "type": "string",
                "default": "wap2.nokia.com",
                "x-displayName": "Data Network Name 2 (DNN2)",
                "x-order": 1,
                "value": ""
            },
            "mcc": {
                "type": "string",
                "default": "901",
                "x-displayName": "Mobile Country Code (MCC)",
                "x-order": 1,
                "value": ""
            },
            "mnc": {
                "type": "string",
                "default": "079",
                "x-displayName": "Mobile Network Code (MNC)",
                "x-order": 1,
                "value": ""
            },
            "network_name": {
                "type": "string",
                "default": "Verizon",
                "x-displayName": "Network Full Name",
                "x-order": 1,
                "value": ""
            },
            "network_short_name": {
                "type": "string",
                "default": "VzW",
                "x-displayName": "Network Short Name",
                "x-order": 1,
                "value": ""
            },
            "nrf_endpoint_fqdn": {
                "type": "string",
                "default": "nrd-nrd-684888c0ebb17f37-istio-\
system.apps.bigdurian.nokia-solution.com",
                "x-displayName": "NRF Service FQDN",
                "x-order": 1,
                "value": ""
            },
            "nrf_endpoint_port": {
                "type": "string",
                "default": "80",
                "x-displayName": "NRF Service Port",
                "x-order": 1,
                "value": ""
            },
            "nssf_endpoint_fqdn": {
                "type": "string",
                "default": "nrd-nssf-684888c0ebb17f37-istio-\
system.apps.bigdurian.nokia-solution.com",
                "x-displayName": "NSSF Service FQDN",
                "x-order": 1,
                "value": ""
            },
            "nssf_endpoint_port": {
                "type": "string",
                "default": "80",
                "x-displayName": "NSSF Service Port",
                "x-order": 1,
                "value": ""
            },
            "primary_dns_ip": {
                "type": "string",
                "default": "8.8.8.8",
                "x-displayName": "Primary DNS Server IP Address",
                "x-order": 1,
                "value": ""
            },
            "sd1": {
                "type": "string",
                "default": "D143A5",
                "x-displayName": "Slice Differentiator 1 (SD1)",
                "x-order": 1,
                "value": ""
            },
            "sd2": {
                "type": "string",
                "default": "ABCDEF",
                "x-displayName": "Slice Differentiator 2 (SD2)",
                "x-order": 1,
                "value": ""
            },
            "sd3": {
                "type": "string",
                "default": "000007",
                "x-displayName": "Slice Differentiator 3 (SD3)",
                "x-order": 1,
                "value": ""
            },
            "ca4mn_passwd": {
                "type": "string",
                "default": "TurnKey_5776",
                "x-displayName": "CA4MN Password",
                "x-order": 1,
                "value": ""
            },
            "cbamuser_passwd": {
                "type": "string",
                "default": "TurnKey_5776",
                "x-displayName": "CBAM User Password",
                "x-order": 1,
                "value": ""
            },
            "cgw_passwd": {
                "type": "string",
                "default": "TurnKey_5776",
                "x-displayName": "CGW Password",
                "x-order": 1,
                "value": ""
            },
            "cmm_passwd": {
                "type": "string",
                "default": "TurnKey_5776",
                "x-displayName": "CMM Admin User Password",
                "x-order": 1,
                "value": ""
            },
            "cmmsecurity_passwd": {
                "type": "string",
                "default": "TurnKey_5776",
                "x-displayName": "CMM Security User Password",
                "x-order": 1,
                "value": ""
            },
            "dcae_dfc_passwd": {
                "type": "string",
                "default": "TurnKey_5776",
                "x-displayName": "DCAE/DFC User Password",
                "x-order": 1,
                "value": ""
            },
            "diagnostic_passwd": {
                "type": "string",
                "default": "TurnKey_5776",
                "x-displayName": "Diagnostic User Password",
                "x-order": 1,
                "value": ""
            },
            "root_passwd": {
                "type": "string",
                "default": "nokia@123",
                "x-displayName": "Root Account Password",
                "x-order": 1,
                "value": ""
            },
            "rsp_passwd": {
                "type": "string",
                "default": "TurnKey_5776",
                "x-displayName": "RSP User Password",
                "x-order": 1,
                "value": ""
            },
            "sam5620_passwd": {
                "type": "string",
                "default": "TurnKey_5776",
                "x-displayName": "SAM5620 User Password",
                "x-order": 1,
                "value": ""
            },
            "trainee_passwd": {
                "type": "string",
                "default": "TurnKey_5776",
                "x-displayName": "Trainee User Password",
                "x-order": 1,
                "value": ""
            },
            "storageclass": {
                "type": "string",
                "default": "ocs-storagecluster-cephfs",
                "x-displayName": "Kubernetes Storage Class",
                "x-order": 1,
                "value": ""
            },
            "timezone": {
                "type": "string",
                "default": "America/Chicago",
                "x-displayName": "System Time Zone",
                "x-order": 1,
                "value": ""
            },
        }
    }
}


class GeneralChatRequest(BaseModel):
    question: str
    category: str


class CategoryProperties(BaseModel):
    type: str = "object"
    properties: dict[str, FieldSchema]


class GeneralResponse(BaseModel):
    response: dict[str, CategoryProperties]


class GeneralPayloadRequest(BaseModel):
    request: dict[str, CategoryProperties]


class CIQChatResponse(BaseModel):
    data: GeneralResponse
    response: str


def storeGeneralPayloadRequest(req: GeneralPayloadRequest):
    global _GENERAL_STATE
    _GENERAL_STATE = req.request


def retrieveGeneralPayload() -> GeneralResponse:
    return GeneralResponse(response=_GENERAL_STATE)


def retrieve_category(category: str) -> CategoryProperties:
    val = _GENERAL_STATE[category]
    # If already a CategoryProperties instance, return it
    if isinstance(val, CategoryProperties):
        return val
    # If it's a dict with top-level 'properties' -> full schema
    if isinstance(val, dict) and "properties" in val:
        return CategoryProperties(**val)
    # Otherwise assume it's the bare properties mapping
    return CategoryProperties(properties=val)


def store_category(category: str, properties: CategoryProperties):
    # Store as plain dict with aliases for consistency across the app
    _GENERAL_STATE[category] = properties.model_dump(by_alias=True)


def retrieve_empty_fields(category: str) -> dict[str, FieldSchema]:
    return {k: v for k, v in retrieve_category(category).properties.items() if v.value == ""}
