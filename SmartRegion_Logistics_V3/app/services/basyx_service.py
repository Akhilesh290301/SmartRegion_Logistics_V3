import os
import base64
import requests

BASYX_URL = os.getenv("BASYX_URL", "http://localhost:8181").rstrip("/")


def encode_id(identifier: str) -> str:
    return base64.urlsafe_b64encode(
        identifier.encode()
    ).decode().rstrip("=")


def get_shells():
    r = requests.get(f"{BASYX_URL}/shells", timeout=10)
    r.raise_for_status()
    return r.json().get("result", [])


def get_submodels():
    r = requests.get(f"{BASYX_URL}/submodels", timeout=10)
    r.raise_for_status()
    return r.json().get("result", [])


def get_submodel(submodel_id: str):
    encoded = encode_id(submodel_id)

    r = requests.get(
        f"{BASYX_URL}/submodels/{encoded}",
        timeout=10
    )

    r.raise_for_status()
    return r.json()


def update_submodel(submodel: dict):
    encoded = encode_id(submodel["id"])

    r = requests.put(
        f"{BASYX_URL}/submodels/{encoded}",
        json=submodel,
        timeout=10
    )

    r.raise_for_status()
    return r


def properties(elements):
    return {
        element.get("idShort"): element.get("value")
        for element in elements
        if element.get("modelType") == "Property"
    }


def find_submodels(id_short: str):
    return [
        sm
        for sm in get_submodels()
        if sm.get("idShort") == id_short
    ]


def get_requirement():
    matches = find_submodels("SmartRegionRequirement")

    if not matches:
        raise RuntimeError(
            "SmartRegionRequirement not found in BaSyx"
        )

    sm = matches[0]

    return {
        "submodel": sm,
        "values": properties(
            sm.get("submodelElements", [])
        )
    }


def get_matching_result():
    matches = find_submodels("SmartRegionMatchingResult")

    if not matches:
        raise RuntimeError(
            "SmartRegionMatchingResult not found in BaSyx"
        )

    return matches[0]


def get_resource_fleets():
    return find_submodels("SmartRegionResourceFleet")


def get_company_profiles():
    return find_submodels("SmartRegionCompanyProfile")
