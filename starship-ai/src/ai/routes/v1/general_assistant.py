#  Copyright (c) 2025 Nokia - Nokia Proprietary Internal Use Only - All Rights Reserved.
import json

from fastapi import APIRouter, HTTPException, status

from ai.agents.bedrock_client import bedrock_invoke
from ai.models.v1.general_payload_chat import (
    CategoryProperties, CIQChatResponse, GeneralChatRequest, GeneralPayloadRequest,
    GeneralResponse, retrieve_category, retrieveGeneralPayload, store_category,
    storeGeneralPayloadRequest)
from ai.routes.v1.common import COMMON_ERRORS, TimedRoute

router = APIRouter(route_class=TimedRoute)

# common tags
tags = ["General Assistant"]

tag_metadata = {
    "name": "General Assistant",
    "description": "APIs for managing general categories in the CIQ.",
}


@router.post(
    "/general/payload",
    tags=tags,
    operation_id="PostGeneralPayload",
    summary="Generate General payload schema",
    description="Returns General schema properties based on default metadata.",
    responses={
        **COMMON_ERRORS,
        status.HTTP_200_OK: {
            "model": GeneralResponse,
            "description": "General Info payload schema returned",
        },
    },
)
async def post_general_payload(req: GeneralPayloadRequest) -> GeneralResponse:
    try:
        storeGeneralPayloadRequest(req)
        return retrieveGeneralPayload()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/general/payload",
    tags=tags,
    operation_id="GetGeneralPayload",
    summary="Generate General payload schema",
    description="Returns General schema properties based on default metadata.",
    responses={
        **COMMON_ERRORS,
        status.HTTP_200_OK: {
            "model": GeneralResponse,
            "description": "General Info payload schema returned",
        },
    },
)
async def get_general_payload() -> GeneralResponse:
    try:
        return retrieveGeneralPayload()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Optional alias with hyphen for compatibility with requested path style
@router.post(
    "/general/chat",
    tags=tags,
    operation_id="PostGeneralChat",
    summary="Generate General chat endpoint",
    description="Accepts user input and returns a plain text response.",
    responses={
        **COMMON_ERRORS,
        status.HTTP_200_OK: {
            "model": CIQChatResponse,
            "description": "General Info chat text response returned",
        },
    },
)
async def general_chat(req: GeneralChatRequest) -> CIQChatResponse:
    try:
        category = retrieve_category(req.category)

        output_schema = {"data": category, "response": "ANYTHING THAT HAS HAPPENED"}
        print(f"Output Schema: {output_schema}")

        system_prompt = (
            f"""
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
 e. Fill the response section with 'Value set for <parameter name>.'.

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
        )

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
