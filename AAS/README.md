# SmartRegion Logistics AAS V3
Contains 4 company-centric AASX packages, 5 project-specific custom SMT packages, DynamicDemand_AAS, MatchingResult_AAS, and a combined repository seed JSON.

Each company AAS references its CompanyProfile, ProvidedCapabilities and ResourceFleet submodels. All companies have CanOffer=true and CanRequest=true. Resources are contained in the owning company's ResourceFleet.

Custom SmartRegion SMTs are project-specific and are not official IDTA templates. They use SmartRegion semantic identifiers.

The DynamicDemand AAS is intended to be created/updated live in Eclipse BaSyx through CRUD operations. MatchingResult is intended to persist evaluation results.

Validate these prototype packages with the exact AASX Package Explorer/BaSyx version used by the project before production use.
