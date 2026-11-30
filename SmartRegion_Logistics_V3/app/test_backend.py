from services.basyx_service import (
    get_shells,
    get_resource_fleets,
    get_requirement
)

from services.matching_service import (
    run_matching
)


print("=" * 60)
print("SMARTREGION V3 BACKEND TEST")
print("=" * 60)

shells = get_shells()

print()
print("AAS count:", len(shells))

for shell in shells:
    print(" ✓", shell.get("idShort"))


fleets = get_resource_fleets()

print()
print("ResourceFleet count:", len(fleets))


requirement = get_requirement()

print()
print("Requirement:")
print(
    requirement["values"].get(
        "RequirementID"
    )
)


print()
print("=" * 60)
print("RUN MATCHING")
print("=" * 60)

result = run_matching()

print()
print(
    "Resources evaluated:",
    result["evaluated"]
)

print(
    "Exact matches:",
    len(result["accepted"])
)

print()

for rank, match in enumerate(
    result["accepted"],
    start=1
):

    resource = match["resource"]

    print(
        f"{rank}. "
        f"{match['company_name']} "
        f"→ {match['resource_id']}"
    )

    print(
        "   Capacity:",
        resource.get("Capacity"),
        resource.get("CapacityUnit")
    )

    print(
        "   Reasons:",
        ", ".join(match["reasons"])
    )


print()
print("✅ BACKEND PIPELINE COMPLETE")
print("✅ MatchingResult_AAS updated")
