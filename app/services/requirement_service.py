from datetime import datetime, timezone

from .basyx_service import (
    get_requirement,
    update_submodel
)


def update_requirement(values: dict):
    result = get_requirement()

    submodel = result["submodel"]

    values = dict(values)

    values["LastUpdated"] = (
        datetime.now(timezone.utc).isoformat()
    )

    found = set()

    for element in submodel.get("submodelElements", []):

        key = element.get("idShort")

        if key in values:
            element["value"] = str(values[key])
            found.add(key)

    missing = set(values) - found

    # LastUpdated is optional if template differs.
    missing.discard("LastUpdated")

    if missing:
        raise ValueError(
            "Requirement properties not present in AAS: "
            + ", ".join(sorted(missing))
        )

    update_submodel(submodel)

    return get_requirement()
