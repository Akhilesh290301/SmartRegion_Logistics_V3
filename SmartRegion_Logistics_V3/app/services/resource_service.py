from copy import deepcopy

from .basyx_service import (
    get_resource_fleets,
    update_submodel,
    properties,
)


def _company_id_from_fleet(fleet_id: str):
    """
    Current company/resource ownership is encoded in the
    company-specific ResourceFleet submodel identifier.
    """
    markers = [
        "COMP-E01",
        "COMP-S01",
        "COMP-H01",
        "COMP-M01",
    ]

    for company_id in markers:
        if company_id in fleet_id:
            return company_id

    return None


def get_company_fleet(company_id: str):

    for fleet in get_resource_fleets():

        if company_id in fleet.get("id", ""):
            return fleet

    raise RuntimeError(
        f"No SmartRegionResourceFleet found "
        f"for {company_id}"
    )


def list_resources(company_id: str):

    fleet = get_company_fleet(company_id)

    result = []

    for element in fleet.get(
        "submodelElements", []
    ):

        data = properties(
            element.get("value", [])
        )

        result.append({
            "idShort":
                element.get("idShort"),
            **data
        })

    return result


def _property(
    id_short,
    value,
    value_type="xs:string"
):

    return {
        "modelType": "Property",
        "idShort": id_short,
        "valueType": value_type,
        "value": str(value)
    }


def _resource_collection(data):

    resource_id = (
        data["ResourceID"]
        .strip()
        .replace(" ", "_")
    )

    return {
        "modelType":
            "SubmodelElementCollection",

        "idShort":
            resource_id,

        "semanticId": {
            "type": "ExternalReference",
            "keys": [{
                "type": "GlobalReference",
                "value":
                    "https://smartregion-sachsen-anhalt.de/"
                    "semantic/Resource"
            }]
        },

        "value": [

            _property(
                "ResourceID",
                resource_id
            ),

            _property(
                "ResourceType",
                data["ResourceType"]
            ),

            _property(
                "Capacity",
                data["Capacity"],
                "xs:double"
            ),

            _property(
                "CapacityUnit",
                data["CapacityUnit"]
            ),

            _property(
                "CurrentLocation",
                data["CurrentLocation"]
            ),

            _property(
                "EmissionClass",
                data["EmissionClass"]
            ),

            _property(
                "TemperatureControlled",
                str(
                    data[
                        "TemperatureControlled"
                    ]
                ).lower(),
                "xs:boolean"
            ),

            _property(
                "OperationalStatus",
                data["OperationalStatus"]
            ),

            _property(
                "AvailabilityStatus",
                data["AvailabilityStatus"]
            ),

            _property(
                "AvailableFrom",
                data["AvailableFrom"],
                "xs:dateTime"
            ),

            _property(
                "AvailableUntil",
                data["AvailableUntil"],
                "xs:dateTime"
            ),
        ]
    }


def add_resource(
    company_id: str,
    data: dict
):

    fleet = deepcopy(
        get_company_fleet(company_id)
    )

    resource_id = (
        data["ResourceID"]
        .strip()
        .replace(" ", "_")
    )

    if not resource_id:
        raise ValueError(
            "Resource ID is required."
        )

    existing = [
        e.get("idShort")
        for e in fleet.get(
            "submodelElements", []
        )
    ]

    if resource_id in existing:
        raise ValueError(
            f"Resource {resource_id} "
            f"already exists."
        )

    fleet.setdefault(
        "submodelElements", []
    ).append(
        _resource_collection(data)
    )

    update_submodel(fleet)

    return resource_id


def update_resource(
    company_id: str,
    original_resource_id: str,
    data: dict
):

    fleet = deepcopy(
        get_company_fleet(company_id)
    )

    new_id = (
        data["ResourceID"]
        .strip()
        .replace(" ", "_")
    )

    if not new_id:
        raise ValueError(
            "Resource ID is required."
        )

    found = False

    for index, element in enumerate(
        fleet.get(
            "submodelElements", []
        )
    ):

        if (
            element.get("idShort")
            == original_resource_id
        ):

            fleet[
                "submodelElements"
            ][index] = (
                _resource_collection(
                    data
                )
            )

            found = True
            break

    if not found:
        raise ValueError(
            f"{original_resource_id} "
            f"was not found."
        )

    # Prevent rename collision.
    ids = [
        e.get("idShort")
        for e in fleet.get(
            "submodelElements", []
        )
    ]

    if ids.count(new_id) > 1:
        raise ValueError(
            f"Resource {new_id} "
            f"already exists."
        )

    update_submodel(fleet)

    return new_id


def delete_resource(
    company_id: str,
    resource_id: str
):

    fleet = deepcopy(
        get_company_fleet(company_id)
    )

    before = len(
        fleet.get(
            "submodelElements", []
        )
    )

    fleet["submodelElements"] = [
        element
        for element
        in fleet.get(
            "submodelElements", []
        )
        if element.get("idShort")
        != resource_id
    ]

    after = len(
        fleet["submodelElements"]
    )

    if before == after:
        raise ValueError(
            f"{resource_id} "
            f"was not found."
        )

    update_submodel(fleet)

    return resource_id
