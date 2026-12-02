import streamlit as st
from datetime import datetime, timedelta, timezone

from services.basyx_service import (
    get_shells,
    get_submodels,
    get_resource_fleets,
    get_company_profiles,
    get_requirement,
    get_matching_result,
    properties,
)

from services.requirement_service import update_requirement
from services.matching_service import run_matching

from services.resource_service import (
    list_resources,
    add_resource,
    update_resource,
    delete_resource,
)

from services.i18n_service import t, tr
from services.routing_service import calculate_route

from services.ui_service import (
    apply_professional_theme,
    apply_navigation_theme,
    app_header,
    status_badge,
)


# ============================================================
# PAGE
# ============================================================

st.set_page_config(
    page_title="SmartRegion Logistics",
    page_icon="🚚",
    layout="wide",
)

apply_professional_theme()
apply_navigation_theme()
# ============================================================
# LANGUAGE STATE
# Must exist before any translated UI is rendered.
# ============================================================

if "language" not in st.session_state:
    st.session_state["language"] = "EN"

LANG = st.session_state["language"]

# Route calculation survives Streamlit reruns.
if "calculated_route" not in st.session_state:
    st.session_state["calculated_route"] = None




app_header(
    app_name=tr("SmartRegion Logistics", LANG),
    subtitle=tr(
        "AAS-based logistics resource discovery, collaboration and intelligent partner matching",
        LANG
    ),
    platform=tr(
        "Digital Logistics Collaboration Platform",
        LANG
    ),
)


# ============================================================
# HELPERS
# ============================================================

def discover_companies():

    companies = {}

    for profile in get_company_profiles():

        data = properties(
            profile.get("submodelElements", [])
        )

        company_id = (
            data.get("CompanyID")
            or data.get("CompanyId")
        )

        if not company_id:
            continue

        companies[company_id] = {
            "id": company_id,
            "name": (
                data.get("CompanyName")
                or data.get("Name")
                or company_id
            ),
            "profile": data,
        }

    return companies


def fleet_owner(fleet, companies):

    smid = fleet.get("id", "")

    for company_id in companies:
        if company_id in smid:
            return company_id

    return None


def all_resources(companies):

    result = []

    for fleet in get_resource_fleets():

        owner = fleet_owner(
            fleet,
            companies
        )

        for element in fleet.get(
            "submodelElements", []
        ):

            data = properties(
                element.get("value", [])
            )

            result.append({
                "company_id": owner,
                "company": (
                    companies
                    .get(owner, {})
                    .get("name", owner)
                ),
                "resource_id": (
                    data.get("ResourceID")
                    or element.get("idShort")
                ),
                **data,
            })

    return result


def bool_value(value):
    return str(value).lower() == "true"


def parse_result():

    sm = get_matching_result()

    header = {}
    matches = []

    for element in sm.get(
        "submodelElements", []
    ):

        if element.get("modelType") == "Property":

            header[
                element.get("idShort")
            ] = element.get("value")

        elif (
            element.get("modelType")
            == "SubmodelElementCollection"
            and element.get(
                "idShort", ""
            ).startswith("Match_")
        ):

            matches.append(
                properties(
                    element.get("value", [])
                )
            )

    return header, matches


# ============================================================
# CONNECTION CHECK
# ============================================================

try:
    shells = get_shells()
    submodels = get_submodels()
    companies = discover_companies()
    resources = all_resources(companies)

except Exception as exc:

    st.error(
        "Cannot connect to the SmartRegion "
        "BaSyx V3 environment."
    )

    st.code(str(exc))

    st.info(
        "Make sure Docker is running and "
        "BaSyx is available on localhost:8181."
    )

    st.stop()


# ============================================================
# SIDEBAR
# ============================================================


# ============================================================
# LANGUAGE
# ============================================================



with st.sidebar:

    st.markdown(
        "**LANGUAGE / SPRACHE**"
    )

    selected_language = st.radio(
        "Language / Sprache",
        ["EN", "DE"],
        index=0 if LANG == "EN" else 1,
        horizontal=True,
        label_visibility="collapsed",
        key="language_switch",
    )

    if selected_language != LANG:
        st.session_state["language"] = selected_language
        st.rerun()

    LANG = st.session_state["language"]

    st.divider()

    st.markdown("## SmartRegion")

    status_badge(
        t("connected", LANG)
    )

    st.caption(
        f"{len(shells)} AAS · "
        f"{len(submodels)} "
        f"{t('submodels', LANG)}"
    )

    page_keys = [
        "Dashboard",
        "Companies",
        "Requirement",
        "Matches",
        "Resource Management",
    ]

    page = st.radio(
        t("navigation", LANG),
        page_keys,
        format_func=lambda x: t(x, LANG),
        key="main_navigation",
    )

    st.divider()

    if st.button(
        t("refresh", LANG),
        use_container_width=True,
    ):
        st.rerun()


# ============================================================
# OVERVIEW
# ============================================================

if page == "Dashboard":

    st.header(tr("Network Overview", LANG))

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        tr("Companies", LANG),
        len(companies)
    )

    c2.metric(
        tr("Resources", LANG),
        len(resources)
    )

    c3.metric(
        "AAS",
        len(shells)
    )

    c4.metric(
        tr("Submodels", LANG),
        len(submodels)
    )

    st.divider()

    st.subheader(tr("Company Network", LANG))

    for company_id, company in companies.items():

        owned = [
            r for r in resources
            if r["company_id"] == company_id
        ]

        with st.expander(
            f"{company['name']} — "
            f"{len(owned)} resources"
        ):

            profile = company["profile"]

            cols = st.columns(3)

            cols[0].write(
                "**Company ID**"
            )
            cols[0].write(company_id)

            cols[1].write(
                "**Can offer**"
            )
            cols[1].write(
                profile.get(
                    "CanOffer",
                    "—"
                )
            )

            cols[2].write(
                "**Can request**"
            )
            cols[2].write(
                profile.get(
                    "CanRequest",
                    "—"
                )
            )

            if owned:

                table = []

                for r in owned:

                    table.append({
                        "Resource":
                            r.get(
                                "resource_id"
                            ),

                        "Type":
                            r.get(
                                "ResourceType"
                            ),

                        "Capacity":
                            r.get(
                                "Capacity"
                            ),

                        "Unit":
                            r.get(
                                "CapacityUnit"
                            ),

                        "Location":
                            r.get(
                                "CurrentLocation"
                            ),

                        "Availability":
                            r.get(
                                "AvailabilityStatus"
                            ),
                    })

                st.dataframe(
                    table,
                    use_container_width=True,
                    hide_index=True
                )


# ============================================================
# COMPANIES / RESOURCES
# ============================================================

elif page == "Companies":

    st.header(
        tr("Companies", LANG)
    )

    company_names = {
        company["name"]: cid
        for cid, company
        in companies.items()
    }

    selected_name = st.selectbox(
        tr("Company", LANG),
        list(company_names)
    )

    selected_id = (
        company_names[selected_name]
    )

    company = companies[selected_id]

    st.subheader(selected_name)

    profile = company["profile"]

    profile_rows = [
        {
            "Property": k,
            "Value": v
        }
        for k, v in profile.items()
    ]

    st.dataframe(
        profile_rows,
        use_container_width=True,
        hide_index=True
    )

    st.subheader(tr("Owned Resources", LANG))

    owned = [
        r for r in resources
        if r["company_id"]
        == selected_id
    ]

    if not owned:

        st.warning(
            tr("No resources registered.", LANG)
        )

    else:

        for resource in owned:

            with st.expander(
                f"{resource.get('resource_id')} "
                f"· {resource.get('ResourceType')}"
            ):

                cols = st.columns(3)

                cols[0].metric(
                    "Capacity",
                    f"{resource.get('Capacity')} "
                    f"{resource.get('CapacityUnit')}"
                )

                cols[1].metric(
                    "Location",
                    resource.get(
                        "CurrentLocation",
                        "—"
                    )
                )

                cols[2].metric(
                    "Availability",
                    resource.get(
                        "AvailabilityStatus",
                        "—"
                    )
                )

                st.write(
                    "**Emission class:**",
                    resource.get(
                        "EmissionClass",
                        "—"
                    )
                )

                st.write(
                    "**Temperature controlled:**",
                    resource.get(
                        "TemperatureControlled",
                        "—"
                    )
                )

                st.write(
                    "**Operational status:**",
                    resource.get(
                        "OperationalStatus",
                        "—"
                    )
                )


# ============================================================
# REQUIREMENT BUILDER
# ============================================================

elif page == "Requirement":

    st.header(
        tr("Create Logistics Requirement", LANG)
    )

    current = get_requirement()["values"]

    st.caption(
        tr(
            "Submitting this form updates DynamicDemand_AAS directly in BaSyx.",
            LANG
        )
    )

    company_options = {
        company["name"]: cid
        for cid, company in companies.items()
    }

    names = list(company_options)

    current_company = next(
        (
            name
            for name, cid in company_options.items()
            if cid == current.get("RequestingCompanyID")
        ),
        names[0]
    )

    default_company_index = names.index(
        current_company
    )

    # ========================================================
    # ROUTE
    # ========================================================

    st.subheader(
        tr("Route", LANG)
    )

    route_col1, route_col2 = st.columns(2)

    with route_col1:

        origin = st.text_input(
            tr("Origin", LANG),
            value=current.get(
                "Origin",
                ""
            ),
            key="requirement_origin"
        )

    with route_col2:

        destination = st.text_input(
            tr("Destination", LANG),
            value=current.get(
                "Destination",
                ""
            ),
            key="requirement_destination"
        )

    calculate_clicked = st.button(
        tr("Calculate Route", LANG),
        use_container_width=True,
        type="primary"
    )

    if calculate_clicked:

        if not origin.strip() or not destination.strip():

            st.warning(
                tr(
                    "Origin and destination are required.",
                    LANG
                )
            )

        else:

            try:

                with st.spinner(
                    tr(
                        "Calculating road route...",
                        LANG
                    )
                ):

                    route = calculate_route(
                        origin,
                        destination
                    )

                st.session_state[
                    "calculated_route"
                ] = route

                st.success(
                    tr(
                        "Route calculated successfully.",
                        LANG
                    )
                )

            except Exception as exc:

                st.session_state[
                    "calculated_route"
                ] = None

                st.error(
                    tr(
                        "Could not calculate the route.",
                        LANG
                    )
                )

                st.warning(
                    tr(
                        "Check the location or try again later.",
                        LANG
                    )
                )

    route = st.session_state.get(
        "calculated_route"
    )

    if route:

        # Invalidate a stale route if user changes endpoints.
        route_origin = (
            route.get("requested_origin")
            or origin
        )

        route_destination = (
            route.get("requested_destination")
            or destination
        )

        m1, m2 = st.columns(2)

        m1.metric(
            tr("Road distance", LANG),
            f"{route['distance_km']:.1f} km"
        )

        m2.metric(
            tr("Estimated driving time", LANG),
            (
                f"{route['duration_min']} "
                f"{tr('minutes', LANG)}"
            )
        )

        st.caption(
            f"{route['origin']['name']} → "
            f"{route['destination']['name']}"
        )

        try:
            import pydeck as pdk

            points = route.get(
                "route_points",
                []
            )

            if points:

                path_data = [{
                    "path": [
                        [point["lon"], point["lat"]]
                        for point in points
                    ]
                }]

                marker_data = [
                    {
                        "name": origin,
                        "lon": route["origin"]["lon"],
                        "lat": route["origin"]["lat"],
                    },
                    {
                        "name": destination,
                        "lon": route["destination"]["lon"],
                        "lat": route["destination"]["lat"],
                    },
                ]

                midpoint_lat = (
                    route["origin"]["lat"]
                    + route["destination"]["lat"]
                ) / 2

                midpoint_lon = (
                    route["origin"]["lon"]
                    + route["destination"]["lon"]
                ) / 2

                deck = pdk.Deck(
                    map_style=None,
                    initial_view_state=pdk.ViewState(
                        latitude=midpoint_lat,
                        longitude=midpoint_lon,
                        zoom=7,
                        pitch=0,
                    ),
                    layers=[
                        pdk.Layer(
                            "PathLayer",
                            path_data,
                            get_path="path",
                            get_width=5,
                            width_min_pixels=3,
                            pickable=True,
                        ),
                        pdk.Layer(
                            "ScatterplotLayer",
                            marker_data,
                            get_position="[lon, lat]",
                            get_radius=1200,
                            radius_min_pixels=6,
                            pickable=True,
                        ),
                    ],
                    tooltip={
                        "text": "{name}"
                    },
                )

                st.pydeck_chart(
                    deck,
                    use_container_width=True
                )

        except Exception as exc:

            st.info(
                tr(
                    "Route calculated; map could not be displayed.",
                    LANG
                )
            )

    st.divider()

    # ========================================================
    # LOGISTICS REQUIREMENT
    # ========================================================

    st.subheader(
        tr("Requirement", LANG)
    )

    with st.form(
        "requirement_form"
    ):

        requester_name = st.selectbox(
            tr("Requesting company", LANG),
            names,
            index=default_company_index
        )

        col1, col2 = st.columns(2)

        with col1:

            resource_type = st.selectbox(
                tr(
                    "Required resource type",
                    LANG
                ),
                [
                    "TRUCK",
                    "WAREHOUSE",
                    "FORKLIFT"
                ]
            )

            capacity = st.number_input(
                tr(
                    "Required capacity",
                    LANG
                ),
                min_value=0.0,
                value=float(
                    current.get(
                        "RequiredCapacity"
                    )
                    or 0
                ),
                step=100.0
            )

            unit = st.selectbox(
                tr("Capacity unit", LANG),
                ["kg", "m2"]
            )

        with col2:

            emission = st.selectbox(
                tr(
                    "Required emission class",
                    LANG
                ),
                [
                    "ANY",
                    "EURO_6",
                    "EURO_5",
                    "ELECTRIC",
                    "N/A"
                ]
            )

            temperature = st.checkbox(
                tr(
                    "Temperature controlled",
                    LANG
                ),
                value=bool_value(
                    current.get(
                        "TemperatureControlled"
                    )
                )
            )

            required_from = st.date_input(
                tr("Required date", LANG),
                value=(
                    datetime.now()
                    + timedelta(days=1)
                ).date()
            )

        submitted = (
            st.form_submit_button(
                tr(
                    "Save requirement & find matches",
                    LANG
                ),
                use_container_width=True
            )
        )

    if submitted:

        route = st.session_state.get(
            "calculated_route"
        )

        if not route:

            st.warning(
                tr(
                    "Calculate the route before saving the requirement.",
                    LANG
                )
            )

        else:

            requirement_id = (
                "REQ-"
                + datetime.now(
                    timezone.utc
                ).strftime(
                    "%Y%m%d%H%M%S"
                )
            )

            start_date = datetime.combine(
                required_from,
                datetime.min.time()
            ).replace(
                hour=8,
                tzinfo=timezone.utc
            )

            end_date = start_date.replace(
                hour=18
            )

            values = {
                "RequirementID":
                    requirement_id,

                "RequestingCompanyID":
                    company_options[
                        requester_name
                    ],

                "RequiredResourceType":
                    resource_type,

                "Origin":
                    origin,

                "Destination":
                    destination,

                "RequiredCapacity":
                    str(capacity),

                "CapacityUnit":
                    unit,

                "RequiredEmissionClass":
                    emission,

                "TemperatureControlled":
                    str(
                        temperature
                    ).lower(),

                "RequiredFrom":
                    start_date.isoformat(),

                "RequiredUntil":
                    end_date.isoformat(),

                "RouteDistanceKm":
                    str(
                        route[
                            "distance_km"
                        ]
                    ),

                "RequirementStatus":
                    "ACTIVE",
            }

            try:

                update_requirement(
                    values
                )

                result = run_matching()

                st.success(
                    tr(
                        "Requirement saved to DynamicDemand_AAS.",
                        LANG
                    )
                )

                st.success(
                    tr(
                        "MatchingResult_AAS updated.",
                        LANG
                    )
                )

                st.metric(
                    tr(
                        "Exact matches",
                        LANG
                    ),
                    len(
                        result["accepted"]
                    )
                )

                if result["accepted"]:

                    st.subheader(
                        tr(
                            "Matching Resources",
                            LANG
                        )
                    )

                    for rank, match in enumerate(
                        result["accepted"],
                        start=1
                    ):

                        r = match[
                            "resource"
                        ]

                        st.write(
                            f"**#{rank} "
                            f"{match['company_name']} "
                            f"→ "
                            f"{match['resource_id']}**"
                        )

                        st.write(
                            f"{r.get('Capacity')} "
                            f"{r.get('CapacityUnit')} · "
                            f"{r.get('CurrentLocation')}"
                        )

                        st.caption(
                            " · ".join(
                                match[
                                    "reasons"
                                ]
                            )
                        )

                else:

                    st.warning(
                        tr(
                            "No exact matching resource found.",
                            LANG
                        )
                    )

            except Exception as exc:

                st.error(
                    tr(
                        "Requirement or matching operation failed.",
                        LANG
                    )
                )

                st.exception(exc)


elif page == "Matches":

    st.header(
        tr("Latest Matching Result", LANG)
    )

    try:

        header, matches = (
            parse_result()
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            tr("Status", LANG),
            header.get(
                "MatchStatus",
                "—"
            )
        )

        c2.metric(
            tr("Exact Matches", LANG),
            header.get(
                "ExactMatchCount",
                "0"
            )
        )

        c3.metric(
            tr("Resources Evaluated", LANG),
            header.get(
                "EvaluatedResourceCount",
                "0"
            )
        )

        st.write(
            "**Requirement:**",
            header.get(
                "RequirementID",
                "—"
            )
        )

        st.write(
            "**Requester:**",
            header.get(
                "RequestingCompanyID",
                "—"
            )
        )

        st.write(
            "**Generated:**",
            header.get(
                "GeneratedAt",
                "—"
            )
        )

        st.divider()

        if not matches:

            st.warning(
                tr(
                    "No accepted matches stored in MatchingResult_AAS.",
                    LANG
                )
            )

        for match in matches:

            rank = match.get(
                "Rank",
                "?"
            )

            with st.container(
                border=True
            ):

                st.subheader(
                    f"#{rank} "
                    f"{match.get('CompanyName')}"
                )

                st.write(
                    "**Resource:**",
                    match.get(
                        "ResourceID"
                    )
                )

                st.write(
                    "**Type:**",
                    match.get(
                        "ResourceType"
                    )
                )

                st.write(
                    "**Capacity:**",
                    match.get(
                        "Capacity"
                    ),
                    match.get(
                        "CapacityUnit"
                    )
                )

                st.write(
                    "**Location:**",
                    match.get(
                        "CurrentLocation"
                    )
                )

                st.success(
                    match.get(
                        "MatchingReasons",
                        "Matched"
                    )
                )

    except Exception as exc:

        st.error(
            tr(
                "Could not read MatchingResult_AAS.",
                LANG
            )
        )

        st.exception(exc)


# ============================================================
# RESOURCE MANAGEMENT
# ============================================================

elif page == "Resource Management":

    st.header(tr("Resource Management", LANG))

    st.caption(
        tr(
            "Add, edit or delete resources directly inside the selected company's SmartRegionResourceFleet AAS Submodel.",
            LANG
        )
    )

    company_options = {
        company["name"]: cid
        for cid, company
        in companies.items()
    }

    selected_company_name = st.selectbox(
        tr("Company", LANG),
        list(company_options),
        key="crud_company"
    )

    selected_company_id = (
        company_options[
            selected_company_name
        ]
    )

    try:
        company_resources = (
            list_resources(
                selected_company_id
            )
        )

    except Exception as exc:
        st.error(
            tr(
                "Could not read the company's ResourceFleet.",
                LANG
            )
        )
        st.exception(exc)
        st.stop()


    # --------------------------------------------------------
    # CURRENT RESOURCES
    # --------------------------------------------------------

    st.subheader(tr("Current Resources", LANG))

    if company_resources:

        rows = []

        for r in company_resources:

            rows.append({
                tr("Resource", LANG):
                    r.get("ResourceID")
                    or r.get("idShort"),

                tr("Type", LANG):
                    r.get("ResourceType"),

                tr("Capacity", LANG):
                    r.get("Capacity"),

                tr("Unit", LANG):
                    r.get("CapacityUnit"),

                tr("Location", LANG):
                    r.get("CurrentLocation"),

                tr("Emission", LANG):
                    r.get("EmissionClass"),

                tr("Temperature", LANG):
                    r.get(
                        "TemperatureControlled"
                    ),

                tr("Operational", LANG):
                    r.get(
                        "OperationalStatus"
                    ),

                tr("Availability", LANG):
                    r.get(
                        "AvailabilityStatus"
                    ),
            })

        st.dataframe(
            rows,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            tr(
                "This company currently has no resources.",
                LANG
            )
        )


    st.divider()


    # --------------------------------------------------------
    # CRUD MODE
    # --------------------------------------------------------

    mode = st.radio(
        tr("Operation", LANG),
        [
            "Add Resource",
            "Edit Resource",
            "Delete Resource"
        ],
        format_func=lambda value: tr(value, LANG),
        horizontal=True
    )


    # ========================================================
    # ADD
    # ========================================================

    if mode == "Add Resource":

        st.subheader("Add Resource")

        with st.form(
            "add_resource_form"
        ):

            c1, c2 = st.columns(2)

            with c1:

                resource_id = st.text_input(
                    tr("Resource ID", LANG),
                    placeholder="Truck_H1"
                )

                resource_type = (
                    st.selectbox(
                        tr("Resource type", LANG),
                        [
                            "TRUCK",
                            "WAREHOUSE",
                            "FORKLIFT"
                        ],
                        key="add_type"
                    )
                )

                capacity = st.number_input(
                    tr("Capacity", LANG),
                    min_value=0.0,
                    value=1000.0,
                    step=100.0,
                    key="add_capacity"
                )

                capacity_unit = (
                    st.selectbox(
                        tr("Capacity unit", LANG),
                        ["kg", "m2"],
                        key="add_unit"
                    )
                )

                location = st.text_input(
                    tr("Current location", LANG),
                    value="Magdeburg",
                    key="add_location"
                )

            with c2:

                emission = st.selectbox(
                    tr("Emission class", LANG),
                    [
                        "EURO_6",
                        "EURO_5",
                        "ELECTRIC",
                        "N/A"
                    ],
                    key="add_emission"
                )

                temperature = (
                    st.checkbox(
                        tr("Temperature controlled", LANG),
                        key="add_temp"
                    )
                )

                operational = (
                    st.selectbox(
                        tr("Operational status", LANG),
                        [
                            "OPERATIONAL",
                            "MAINTENANCE",
                            "OUT_OF_SERVICE"
                        ],
                        key="add_operational"
                    )
                )

                availability = (
                    st.selectbox(
                        tr("Availability status", LANG),
                        [
                            "AVAILABLE",
                            "RESERVED",
                            "UNAVAILABLE"
                        ],
                        key="add_availability"
                    )
                )

                available_from = (
                    st.date_input(
                        tr("Available from", LANG),
                        value=datetime.now().date(),
                        key="add_from"
                    )
                )

                available_until = (
                    st.date_input(
                        tr("Available until", LANG),
                        value=(
                            datetime.now()
                            + timedelta(days=365)
                        ).date(),
                        key="add_until"
                    )
                )

            add_submit = (
                st.form_submit_button(
                    tr("Add Resource to BaSyx", LANG),
                    use_container_width=True
                )
            )

        if add_submit:

            if (
                available_until
                < available_from
            ):
                st.error(
                    tr(
                        "Available until must be after Available from.",
                        LANG
                    )
                )

            elif not resource_id.strip():

                st.error(
                    tr("Resource ID is required.", LANG)
                )

            else:

                try:

                    data = {
                        "ResourceID":
                            resource_id,

                        "ResourceType":
                            resource_type,

                        "Capacity":
                            capacity,

                        "CapacityUnit":
                            capacity_unit,

                        "CurrentLocation":
                            location,

                        "EmissionClass":
                            emission,

                        "TemperatureControlled":
                            temperature,

                        "OperationalStatus":
                            operational,

                        "AvailabilityStatus":
                            availability,

                        "AvailableFrom":
                            datetime.combine(
                                available_from,
                                datetime.min.time()
                            ).replace(
                                tzinfo=timezone.utc
                            ).isoformat(),

                        "AvailableUntil":
                            datetime.combine(
                                available_until,
                                datetime.max.time()
                            ).replace(
                                tzinfo=timezone.utc
                            ).isoformat(),
                    }

                    created = add_resource(
                        selected_company_id,
                        data
                    )

                    st.success(
                        f"{created} added to "
                        f"{selected_company_name}."
                    )

                    st.success(
                        "Live SmartRegionResourceFleet "
                        "updated in BaSyx."
                    )

                    st.rerun()

                except Exception as exc:

                    st.error(
                        "Could not add resource."
                    )

                    st.exception(exc)


    # ========================================================
    # EDIT
    # ========================================================

    elif mode == "Edit Resource":

        st.subheader("Edit Resource")

        if not company_resources:

            st.info(
                "There are no resources "
                "to edit."
            )

        else:

            resource_lookup = {
                (
                    r.get("ResourceID")
                    or r.get("idShort")
                ): r
                for r in company_resources
            }

            selected_resource_id = (
                st.selectbox(
                    "Resource",
                    list(resource_lookup),
                    key="edit_resource"
                )
            )

            existing = resource_lookup[
                selected_resource_id
            ]

            resource_types = [
                "TRUCK",
                "WAREHOUSE",
                "FORKLIFT"
            ]

            units = [
                "kg",
                "m2"
            ]

            emissions = [
                "EURO_6",
                "EURO_5",
                "ELECTRIC",
                "N/A"
            ]

            operational_values = [
                "OPERATIONAL",
                "MAINTENANCE",
                "OUT_OF_SERVICE"
            ]

            availability_values = [
                "AVAILABLE",
                "RESERVED",
                "UNAVAILABLE"
            ]


            def index_or_zero(
                values,
                current
            ):
                try:
                    return values.index(
                        current
                    )
                except ValueError:
                    return 0


            with st.form(
                "edit_resource_form"
            ):

                c1, c2 = st.columns(2)

                with c1:

                    edit_id = st.text_input(
                        tr("Resource ID", LANG),
                        value=(
                            existing.get(
                                "ResourceID"
                            )
                            or selected_resource_id
                        )
                    )

                    edit_type = (
                        st.selectbox(
                            tr("Resource type", LANG),
                            resource_types,
                            index=index_or_zero(
                                resource_types,
                                existing.get(
                                    "ResourceType"
                                )
                            ),
                            key="edit_type"
                        )
                    )

                    edit_capacity = (
                        st.number_input(
                            tr("Capacity", LANG),
                            min_value=0.0,
                            value=float(
                                existing.get(
                                    "Capacity"
                                )
                                or 0
                            ),
                            step=100.0,
                            key="edit_capacity"
                        )
                    )

                    edit_unit = (
                        st.selectbox(
                            tr("Capacity unit", LANG),
                            units,
                            index=index_or_zero(
                                units,
                                existing.get(
                                    "CapacityUnit"
                                )
                            ),
                            key="edit_unit"
                        )
                    )

                    edit_location = (
                        st.text_input(
                            tr("Current location", LANG),
                            value=existing.get(
                                "CurrentLocation",
                                ""
                            )
                        )
                    )

                with c2:

                    edit_emission = (
                        st.selectbox(
                            tr("Emission class", LANG),
                            emissions,
                            index=index_or_zero(
                                emissions,
                                existing.get(
                                    "EmissionClass"
                                )
                            ),
                            key="edit_emission"
                        )
                    )

                    edit_temperature = (
                        st.checkbox(
                            tr("Temperature controlled", LANG),
                            value=bool_value(
                                existing.get(
                                    "TemperatureControlled"
                                )
                            ),
                            key="edit_temp"
                        )
                    )

                    edit_operational = (
                        st.selectbox(
                            tr("Operational status", LANG),
                            operational_values,
                            index=index_or_zero(
                                operational_values,
                                existing.get(
                                    "OperationalStatus"
                                )
                            ),
                            key="edit_operational"
                        )
                    )

                    edit_availability = (
                        st.selectbox(
                            tr("Availability status", LANG),
                            availability_values,
                            index=index_or_zero(
                                availability_values,
                                existing.get(
                                    "AvailabilityStatus"
                                )
                            ),
                            key="edit_availability"
                        )
                    )

                edit_submit = (
                    st.form_submit_button(
                        tr("Save Changes to BaSyx", LANG),
                        use_container_width=True
                    )
                )

            if edit_submit:

                try:

                    data = {
                        "ResourceID":
                            edit_id,

                        "ResourceType":
                            edit_type,

                        "Capacity":
                            edit_capacity,

                        "CapacityUnit":
                            edit_unit,

                        "CurrentLocation":
                            edit_location,

                        "EmissionClass":
                            edit_emission,

                        "TemperatureControlled":
                            edit_temperature,

                        "OperationalStatus":
                            edit_operational,

                        "AvailabilityStatus":
                            edit_availability,

                        "AvailableFrom":
                            existing.get(
                                "AvailableFrom",
                                ""
                            ),

                        "AvailableUntil":
                            existing.get(
                                "AvailableUntil",
                                ""
                            ),
                    }

                    updated = (
                        update_resource(
                            selected_company_id,
                            selected_resource_id,
                            data
                        )
                    )

                    st.success(
                        f"{updated} updated "
                        f"in live BaSyx."
                    )

                    st.rerun()

                except Exception as exc:

                    st.error(
                        "Could not update "
                        "resource."
                    )

                    st.exception(exc)


    # ========================================================
    # DELETE
    # ========================================================

    elif mode == "Delete Resource":

        st.subheader("Delete Resource")

        if not company_resources:

            st.info(
                "There are no resources "
                "to delete."
            )

        else:

            resource_ids = [
                (
                    r.get("ResourceID")
                    or r.get("idShort")
                )
                for r in company_resources
            ]

            delete_id = st.selectbox(
                tr("Resource to delete", LANG),
                resource_ids,
                key="delete_resource"
            )

            st.warning(
                f"You are about to delete "
                f"{delete_id} from "
                f"{selected_company_name}."
            )

            confirm = st.checkbox(
                "I confirm this resource "
                "should be deleted."
            )

            if st.button(
                "Delete Resource",
                type="primary",
                disabled=not confirm,
                use_container_width=True
            ):

                try:

                    deleted = (
                        delete_resource(
                            selected_company_id,
                            delete_id
                        )
                    )

                    st.success(
                        f"{deleted} deleted "
                        f"from live BaSyx."
                    )

                    st.rerun()

                except Exception as exc:

                    st.error(
                        "Could not delete "
                        "resource."
                    )

                    st.exception(exc)
