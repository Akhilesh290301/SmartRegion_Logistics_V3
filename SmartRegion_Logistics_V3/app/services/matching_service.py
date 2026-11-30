from datetime import datetime, timezone

from .basyx_service import (
    get_requirement,
    get_resource_fleets,
    get_company_profiles,
    get_matching_result,
    update_submodel,
    properties
)


from services.routing_service import calculate_route

def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def boolean(value):
    return str(value).lower() == "true"


def discover_companies():

    companies = {}

    for profile in get_company_profiles():

        p = properties(
            profile.get("submodelElements", [])
        )

        company_id = (
            p.get("CompanyID")
            or p.get("CompanyId")
        )

        company_name = (
            p.get("CompanyName")
            or p.get("Name")
        )

        if company_id:
            companies[company_id] = {
                "name": company_name or company_id,
                "profile": p
            }

    return companies


def resolve_owner(fleet_id, companies):

    for company_id in companies:

        if company_id in fleet_id:
            return company_id

    return None


def evaluate():

    requirement = get_requirement()["values"]
    companies = discover_companies()
    fleets = get_resource_fleets()

    requester = requirement.get(
        "RequestingCompanyID"
    )

    required_type = requirement.get(
        "RequiredResourceType"
    )

    required_capacity = number(
        requirement.get("RequiredCapacity")
    )

    required_unit = requirement.get(
        "CapacityUnit"
    )

    required_emission = requirement.get(
        "RequiredEmissionClass"
    )

    required_temperature = boolean(
        requirement.get("TemperatureControlled")
    )

    requirement_origin = (
        requirement.get("Origin")
        or ""
    ).strip()

    accepted = []
    rejected = []

    for fleet in fleets:

        owner = resolve_owner(
            fleet.get("id", ""),
            companies
        )

        company_name = (
            companies.get(owner, {}).get("name")
            if owner
            else "Unknown company"
        )

        for element in fleet.get(
            "submodelElements", []
        ):

            resource = properties(
                element.get("value", [])
            )

            reasons = []
            failures = []

            if owner == requester:
                failures.append(
                    "Resource belongs to requesting company"
                )

            if (
                resource.get("ResourceType")
                == required_type
            ):
                reasons.append(
                    "Resource type matches"
                )
            else:
                failures.append(
                    "Resource type does not match"
                )

            if (
                resource.get("CapacityUnit")
                != required_unit
            ):
                failures.append(
                    "Capacity unit does not match"
                )

            elif (
                number(resource.get("Capacity"))
                >= required_capacity
            ):
                reasons.append(
                    "Capacity sufficient"
                )

            else:
                failures.append(
                    "Capacity insufficient"
                )

            if (
                not required_emission
                or required_emission == "ANY"
                or resource.get("EmissionClass")
                == required_emission
            ):
                reasons.append(
                    "Emission requirement satisfied"
                )
            else:
                failures.append(
                    "Emission requirement not satisfied"
                )

            if required_temperature:

                if boolean(
                    resource.get(
                        "TemperatureControlled"
                    )
                ):
                    reasons.append(
                        "Temperature control available"
                    )
                else:
                    failures.append(
                        "Temperature control unavailable"
                    )

            if (
                resource.get("OperationalStatus")
                == "OPERATIONAL"
            ):
                reasons.append("Operational")
            else:
                failures.append(
                    "Resource not operational"
                )

            if (
                resource.get("AvailabilityStatus")
                == "AVAILABLE"
            ):
                reasons.append("Available")
            else:
                failures.append(
                    "Resource unavailable"
                )

            record = {
                "company_id": owner,
                "company_name": company_name,
                "resource_id": (
                    resource.get("ResourceID")
                    or element.get("idShort")
                ),
                "resource": resource,
                "reasons": reasons,
                "failures": failures
            }

            if failures:
                rejected.append(record)
            else:
                accepted.append(record)

    # ========================================================
    # GEOGRAPHIC RANKING
    #
    # Hard AAS constraints above decide whether a resource
    # qualifies. Geography ranks the resources that qualify.
    #
    # CurrentLocation -> requirement Origin = pickup/deadhead
    # distance before the actual transport route begins.
    # ========================================================

    for match in accepted:

        resource = match["resource"]

        resource_location = (
            resource.get("CurrentLocation")
            or ""
        ).strip()

        match["pickup_distance_km"] = None
        match["pickup_duration_min"] = None
        match["pickup_route_status"] = "NOT_CALCULATED"

        if (
            resource_location
            and requirement_origin
        ):

            # Same textual location means no pickup journey
            # needs to be requested from the routing service.
            if (
                resource_location.casefold()
                == requirement_origin.casefold()
            ):

                match["pickup_distance_km"] = 0.0
                match["pickup_duration_min"] = 0
                match["pickup_route_status"] = "OK"

                match["reasons"].append(
                    "Resource already at requirement origin"
                )

            else:

                try:

                    pickup_route = calculate_route(
                        resource_location,
                        requirement_origin
                    )

                    match["pickup_distance_km"] = (
                        pickup_route["distance_km"]
                    )

                    match["pickup_duration_min"] = (
                        pickup_route["duration_min"]
                    )

                    match["pickup_route_status"] = "OK"

                    match["reasons"].append(
                        "Pickup distance "
                        f"{pickup_route['distance_km']:.1f} km"
                    )

                except Exception as exc:

                    # Routing failure must NOT convert an otherwise
                    # valid AAS match into a rejected resource.
                    match["pickup_route_status"] = "UNAVAILABLE"
                    match["pickup_route_error"] = str(exc)

                    match["reasons"].append(
                        "Pickup distance unavailable"
                    )

    # Nearest qualifying resource first.
    #
    # Resources whose pickup route could not be calculated are
    # placed after resources with a known route.
    #
    # Excess capacity is the second ranking criterion.
    accepted.sort(
        key=lambda x: (
            (
                x["pickup_distance_km"]
                if x["pickup_distance_km"] is not None
                else float("inf")
            ),
            number(
                x["resource"].get("Capacity")
            ) - required_capacity
        )
    )

    # Explicit rank for UI and MatchingResult_AAS.
    for rank, match in enumerate(
        accepted,
        start=1
    ):
        match["rank"] = rank

    return {
        "requirement": requirement,
        "accepted": accepted,
        "rejected": rejected,
        "evaluated": (
            len(accepted) + len(rejected)
        )
    }


def property_element(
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


def save_result(result):

    sm = get_matching_result()

    requirement = result["requirement"]

    elements = [
        property_element(
            "MatchingResultID",
            "MATCH-" + datetime.now(
                timezone.utc
            ).strftime("%Y%m%dT%H%M%SZ")
        ),

        property_element(
            "RequirementID",
            requirement.get(
                "RequirementID", ""
            )
        ),

        property_element(
            "RequestingCompanyID",
            requirement.get(
                "RequestingCompanyID", ""
            )
        ),

        property_element(
            "MatchStatus",
            "MATCH_FOUND"
            if result["accepted"]
            else "NO_MATCH"
        ),

        property_element(
            "ExactMatchCount",
            len(result["accepted"]),
            "xs:integer"
        ),

        property_element(
            "EvaluatedResourceCount",
            result["evaluated"],
            "xs:integer"
        ),

        property_element(
            "GeneratedAt",
            datetime.now(
                timezone.utc
            ).isoformat(),
            "xs:dateTime"
        )
    ]

    for rank, match in enumerate(
        result["accepted"],
        start=1
    ):

        resource = match["resource"]

        elements.append({
            "modelType":
                "SubmodelElementCollection",

            "idShort":
                f"Match_{rank}",

            "value": [
                property_element(
                    "Rank",
                    rank,
                    "xs:integer"
                ),

                property_element(
                    "CompanyID",
                    match["company_id"]
                    or ""
                ),

                property_element(
                    "CompanyName",
                    match["company_name"]
                ),

                property_element(
                    "ResourceID",
                    match["resource_id"]
                ),

                property_element(
                    "ResourceType",
                    resource.get(
                        "ResourceType", ""
                    )
                ),

                property_element(
                    "Capacity",
                    resource.get(
                        "Capacity", ""
                    ),
                    "xs:double"
                ),

                property_element(
                    "CapacityUnit",
                    resource.get(
                        "CapacityUnit", ""
                    )
                ),

                property_element(
                    "CurrentLocation",
                    resource.get(
                        "CurrentLocation", ""
                    )
                ),

                property_element(
                    "ResourceLocation",
                    resource.get(
                        "CurrentLocation", ""
                    )
                ),

                property_element(
                    "PickupDistanceKm",
                    (
                        match.get("pickup_distance_km")
                        if match.get("pickup_distance_km") is not None
                        else -1
                    ),
                    "xs:double"
                ),

                property_element(
                    "PickupDurationMin",
                    (
                        match.get("pickup_duration_min")
                        if match.get("pickup_duration_min") is not None
                        else -1
                    ),
                    "xs:double"
                ),

                property_element(
                    "PickupRouteStatus",
                    match.get(
                        "pickup_route_status",
                        "NOT_CALCULATED"
                    )
                ),

                property_element(
                    "RouteDistanceKm",
                    requirement.get(
                        "RouteDistanceKm",
                        ""
                    ),
                    "xs:double"
                ),

                property_element(
                    "MatchingReasons",
                    " | ".join(
                        match["reasons"]
                    )
                )
            ]
        })

    sm["submodelElements"] = elements

    update_submodel(sm)

    return sm


def run_matching():

    result = evaluate()

    save_result(result)

    return result
