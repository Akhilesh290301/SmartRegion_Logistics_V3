TRANSLATIONS = {
    "DE": {
        # General
        "SmartRegion Logistics": "SmartRegion Logistik",
        "AAS-based logistics resource discovery, collaboration and intelligent partner matching":
            "AAS-basierte Suche nach Logistikressourcen, Zusammenarbeit und intelligente Partnerzuordnung",
        "Digital Logistics Collaboration Platform":
            "Digitale Plattform für Logistikkooperation",

        "BaSyx Connected": "BaSyx verbunden",
        "Submodels": "Teilmodelle",
        "Navigation": "Navigation",
        "Refresh repository": "Repository aktualisieren",

        # Navigation
        "Dashboard": "Übersicht",
        "Companies": "Unternehmen",
        "Requirement": "Anforderung",
        "Matches": "Treffer",
        "Resource Management": "Ressourcenverwaltung",

        # Dashboard
        "Network Overview": "Netzwerkübersicht",
        "Resources": "Ressourcen",
        "Company Network": "Unternehmensnetzwerk",
        "Company ID": "Unternehmens-ID",
        "Can offer": "Kann anbieten",
        "Can request": "Kann anfragen",

        # Companies
        "Company": "Unternehmen",
        "Owned Resources": "Eigene Ressourcen",
        "Property": "Eigenschaft",
        "Value": "Wert",
        "Capacity": "Kapazität",
        "Location": "Standort",
        "Emission class": "Emissionsklasse",
        "Temperature controlled": "Temperaturgeführt",
        "Operational status": "Betriebsstatus",
        "Availability": "Verfügbarkeit",
        "Availability status": "Verfügbarkeitsstatus",
        "No resources registered.": "Keine Ressourcen registriert.",

        # Routing
        "Origin and destination are required.":
            "Start- und Zielort sind erforderlich.",
        "Calculating road route...":
            "Straßenroute wird berechnet...",
        "Route calculated; map could not be displayed.":
            "Route wurde berechnet; die Karte konnte nicht angezeigt werden.",


        "Calculate Route": "Route berechnen",
        "Route": "Route",
        "Road distance": "Straßenentfernung",
        "Estimated driving time": "Geschätzte Fahrzeit",
        "minutes": "Minuten",
        "Route calculated successfully.": "Route erfolgreich berechnet.",
        "Calculate the route before saving the requirement.":
            "Berechnen Sie die Route, bevor Sie die Anforderung speichern.",
        "Could not calculate the route.":
            "Die Route konnte nicht berechnet werden.",

        # Requirement
        "Create Logistics Requirement": "Logistikanforderung erstellen",
        "Submitting this form updates DynamicDemand_AAS directly in BaSyx.":
            "Beim Absenden wird die DynamicDemand_AAS direkt in BaSyx aktualisiert.",
        "Requesting company": "Anfragendes Unternehmen",
        "Required resource type": "Benötigter Ressourcentyp",
        "Required capacity": "Benötigte Kapazität",
        "Capacity unit": "Kapazitätseinheit",
        "Required emission class": "Benötigte Emissionsklasse",
        "Origin": "Startort",
        "Destination": "Zielort",
        "Required date": "Benötigtes Datum",
        "Route distance (km)": "Routenentfernung (km)",
        "Save requirement & find matches":
            "Anforderung speichern & Treffer suchen",
        "Requirement saved to DynamicDemand_AAS.":
            "Anforderung in DynamicDemand_AAS gespeichert.",
        "MatchingResult_AAS updated.":
            "MatchingResult_AAS aktualisiert.",
        "Exact matches": "Exakte Treffer",
        "Exact Matches": "Exakte Treffer",
        "Matching Resources": "Passende Ressourcen",
        "No exact matching resource found.":
            "Keine exakt passende Ressource gefunden.",
        "Requirement or matching operation failed.":
            "Anforderung oder Matching fehlgeschlagen.",

        # Matching results
        "Latest Matching Result": "Letztes Matching-Ergebnis",
        "Status": "Status",
        "Resources Evaluated": "Geprüfte Ressourcen",
        "Requirement": "Anforderung",
        "Requester": "Anfragendes Unternehmen",
        "Generated": "Erstellt",
        "Resource": "Ressource",
        "Type": "Typ",
        "No accepted matches stored in MatchingResult_AAS.":
            "Keine akzeptierten Treffer in MatchingResult_AAS gespeichert.",
        "Could not read MatchingResult_AAS.":
            "MatchingResult_AAS konnte nicht gelesen werden.",
        "Matched": "Passend",

        # Resource management
        "Add, edit or delete resources directly inside the selected company's SmartRegionResourceFleet AAS Submodel.":
            "Ressourcen direkt im SmartRegionResourceFleet-AAS-Teilmodell des ausgewählten Unternehmens hinzufügen, bearbeiten oder löschen.",
        "Could not read the company's ResourceFleet.":
            "Die Ressourcenflotte des Unternehmens konnte nicht gelesen werden.",
        "Current Resources": "Aktuelle Ressourcen",
        "This company currently has no resources.":
            "Dieses Unternehmen hat derzeit keine Ressourcen.",
        "Operation": "Aktion",

        "Add Resource": "Ressource hinzufügen",
        "Edit Resource": "Ressource bearbeiten",
        "Delete Resource": "Ressource löschen",

        "Resource ID": "Ressourcen-ID",
        "Resource type": "Ressourcentyp",
        "Current location": "Aktueller Standort",
        "Available from": "Verfügbar ab",
        "Available until": "Verfügbar bis",

        "Add Resource to BaSyx": "Ressource zu BaSyx hinzufügen",
        "Save Changes to BaSyx": "Änderungen in BaSyx speichern",
        "Resource to edit": "Zu bearbeitende Ressource",
        "Resource to delete": "Zu löschende Ressource",

        "Resource ID is required.":
            "Eine Ressourcen-ID ist erforderlich.",
        "Available until must be after Available from.":
            "„Verfügbar bis“ muss nach „Verfügbar ab“ liegen.",

        "Resource added successfully.":
            "Ressource erfolgreich hinzugefügt.",
        "Resource updated successfully.":
            "Ressource erfolgreich aktualisiert.",
        "Resource deleted successfully.":
            "Ressource erfolgreich gelöscht.",

        # Table columns
        "Unit": "Einheit",
        "Emission": "Emission",
        "Temperature": "Temperatur",
        "Operational": "Betriebsstatus",
    }
}


def tr(text, language="EN"):
    """Translate UI display text only."""
    if language == "EN":
        return text
    return TRANSLATIONS.get(language, {}).get(text, text)


# Compatibility with current sidebar code
def t(key, language="EN"):
    return tr(key, language)
