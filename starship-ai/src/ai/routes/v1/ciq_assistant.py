#  Copyright (c) 2025 Nokia - Nokia Proprietary Internal Use Only - All Rights Reserved.
import json
from pathlib import Path

import yaml
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import Response

from ai.agents.bedrock_client import bedrock_invoke
from ai.models.v1.general_payload_chat import (
    CategoryProperties, CIQChatResponse, GeneralChatRequest, retrieve_category,
    retrieveGeneralPayload, store_category)
from ai.routes.v1.common import COMMON_ERRORS, TimedRoute

_YAML_MAPPING = PARAM_DESCRIPTIONS = {
    "alms_host_interface": "global.alms.host_interface",
    "alms_interface": "global.alms.interface",
    "alms_ipv4_cidr": "global.alms.ipv4_cidr",
    "alms_ipv4_gw": "global.alms.ipv4_gw",
    "alms_ipv4_ip": "global.alms.ipv4_ip",
    "alms_type": "global.alms.type",
    "dnn1": "global.provisioning.dnn1",
    "dnn2": "global.provisioning.dnn2",
    "mcc": "global.provisioning.mcc",
    "mnc": "global.provisioning.mnc",
    "network_name": "global.provisioning.network_name",
    "network_short_name": "global.provisioning.network_short_name",
    "nrf_endpoint_fqdn": "global.provisioning.nrf_endpoint_fqdn",
    "nrf_endpoint_port": "global.provisioning.nrf_endpoint_port",
    "nssf_endpoint_fqdn": "global.provisioning.nssf_endpoint_fqdn",
    "nssf_endpoint_port": "global.provisioning.nssf_endpoint_port",
    "primary_dns_ip": "global.provisioning.primary_dns_ip",
    "sd1": "global.provisioning.sd1",
    "sd2": "global.provisioning.sd2",
    "sd3": "global.provisioning.sd3",
    "ca4mn_passwd": "global.secrets.users.ca4mn_passwd",
    "cbamuser_passwd": "global.secrets.users.cbamuser_passwd",
    "cgw_passwd": "global.secrets.users.cgw_passwd",
    "cmm_passwd": "global.secrets.users.cmm_passwd",
    "cmmsecurity_passwd": "global.secrets.users.cmmsecurity_passwd",
    "dcae_dfc_passwd": "global.secrets.users.dcae_dfc_passwd",
    "diagnostic_passwd": "global.secrets.users.diagnostic_passwd",
    "root_passwd": "global.secrets.users.root_passwd",
    "rsp_passwd": "global.secrets.users.rsp_passwd",
    "sam5620_passwd": "global.secrets.users.sam5620_passwd",
    "trainee_passwd": "global.secrets.users.trainee_passwd",
    "storageclass": "global.containers.storageclass",
    "timezone": "global.containers.timezone"
}

router = APIRouter(route_class=TimedRoute)

# common tags
tags = ['CIQ Assistant']

tag_metadata = {
    'name': 'CIQ Assistant',
    'description': 'AI CIQ Assistant APIs.'
}


def load_yaml_blueprint(path):
    """Load and cache the YAML blueprint file."""
    try:
        with open(path, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"The blueprint file '{path}' was not found.")


@router.post(
    "/ciq/chat",
    tags=tags,
    operation_id="PostCIQChat",
    summary="CIQ chat endpoint",
    description="Accepts user input and returns an AI-generated text response.",
    responses={
        **COMMON_ERRORS,
        status.HTTP_200_OK: {
            'model': CIQChatResponse,
            'description': 'CIQ chat text response returned'
        }
    },
)
async def ciq_chat(req: GeneralChatRequest) -> CIQChatResponse:
    try:
        # req.category == "Network Functions"
        cateory = retrieve_category(req.category)

        output_schema = {"data": cateory, "response": "ANYTHING THAT HAS HAPPENED"}
        print(f"Output Schema: {output_schema}")

        system_prompt = f"""
You are a useful Assistant.
You specialize in understanding pydantic schemas and filling the right fields.

This is the user request:
{req.question}

Match the user requests to one of the cases below and follow the steps for it:
Case 1. If the user is giving you the value for a field, then
 a. Under the data section, find the parameter the user is giving the value for.
 b. Set its value to the value provided by the user.
 c. Return the same pydantic schema you have below with the updated value.
    Do not omit any of the fields.
 d. Keep all other values the same.
 e. Find a parameter in the data section that does not have a value yet.
 f. Use its display name and prepare a question for the user to provide a value for it.
    In your question, you can provide the default value as a possible answer.
 g. Fill the response section with the prepared question and the possible value.

Case 2. If the user asks for default values, then
 a. Under the data section, find all parameters that have an empty value.
    The value of parameters that already have a value MUST NOT change.
 b. Set their value to their respective default value.
    The default values are in the default field of the property.
 c. Return the same pydantic schema you have below with the updated values.
    Do not omit any of the fields.
 d. Fill the response section with 'Default values set. We are Done!'.

Case 3. If the user is asking for the value of a parameter, then
 a. Under the data section, find the parameter the user is asking for.
 b. Make note of the value of the parameter.
 c. Return the pydantic schema you have below. Do not omit any of the fields.
 The data field should not have changed at all.
 d. Fill the response section with the value of the parameter.

In either case, you MUST return the pydantic object requested.
What you produce should conform to the following pydantic schema:
{output_schema}

Ensure the values for each field are set according to the instructions above.
Ensure the output has the 'response' field. Ensure its value is also set correctly.
Return only the pydantic JSON object with no extra text.
            """

        response_text = bedrock_invoke(
            system_prompt=system_prompt,
            user_msg=req.question,
            max_tokens=8000,
        )

        print(f"\n\nResponse Text: {response_text}")

        data_json = json.loads(response_text)
        print(f"\n\nData JSON: {data_json}")

        # The LLM may return either the full CategoryProperties JSON with a top-level
        # "properties" key or just the properties mapping. Normalize accordingly.
        data = data_json['data']
        if isinstance(data, dict) and "properties" in data:
            cat_props = CategoryProperties(**data)
        else:
            cat_props = CategoryProperties(properties=data)

        print(f"\n\nCategoryProperties: {cat_props}")

        store_category(req.category, cat_props)

        print("\n\nStoring values done!")

        output_data = retrieveGeneralPayload()
        print(f"\n\nRetrieving values: {output_data}")

        output_response = data_json["response"]
        print(f"\n\nOutput Response: {output_response}")

        return CIQChatResponse(data=output_data, response=output_response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/ciq/yaml",
    tags=tags,
    operation_id="GetYamlFile",
    summary="Generate CIQ YAML file",
    description="Returns YAML file based on CIQ values.",
    response_class=Response,
    # responses={
    #     **COMMON_ERRORS,
    #     status.HTTP_200_OK: {
    #         "model": Response,
    #         "description": "YAML file returned",
    #     },
    # },
)
async def get_yaml_file() -> Response:
    # This function should read the "Network Function" section of the configuration parameters
    # and return the yamml file associated with those parameters.

    # load yaml template from /models/v1/configuration_template.yaml
    try:
        template_path = Path(__file__).resolve().parent / "configuration_template.yaml"
        yaml_template = load_yaml_blueprint(str(template_path))
        data = retrieve_category("Network Functions")
        properties = data.properties

        # Helper to set a nested key via dot path, creating dicts as needed
        def set_by_path(d: dict, dot_path: str, value):
            parts = dot_path.split('.')
            cur = d
            for p in parts[:-1]:
                if p not in cur or not isinstance(cur[p], dict):
                    cur[p] = {}
                cur = cur[p]
            cur[parts[-1]] = value

        # Apply mapping where values are provided (non-empty)
        for prop_key, field in properties.items():
            if prop_key in _YAML_MAPPING:
                yaml_path = _YAML_MAPPING[prop_key]
                val = getattr(field, "value", "")
                if isinstance(val, str) and val.strip() == "":
                    continue  # skip empty values
                if val is None:
                    continue
                set_by_path(yaml_template, yaml_path, val)

        # Return the YAML content
        yaml_str = yaml.dump(yaml_template, default_flow_style=False, sort_keys=False, indent=2)
        return Response(content=yaml_str, media_type="application/x-yaml")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
