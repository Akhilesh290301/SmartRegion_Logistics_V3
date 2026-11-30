# SmartRegion Logistics V3

AAS-based logistics collaboration and resource matching prototype using Streamlit, Eclipse BaSyx and MongoDB.

## Local setup

From the repository root, run `docker compose up -d`. The BaSyx API is exposed locally at `http://localhost:8181`. Create a Python virtual environment (the original environment used Python 3.14.8), install `requirements.txt`, and run `streamlit run app/streamlit_app.py`.

A fresh MongoDB repository is empty. The demonstration environment is in `AAS/repository_seed/SmartRegion_Repository_Seed.json`. Import its submodels before its shells using the BaSyx REST API. Do not import the earlier V1 models or re-seed a populated database. The supplied AASX files are original project artifacts and lack OPC origin/relationship entries required for direct BaSyx AASX upload; use the JSON seed until packaging is repaired. See `AAS/README.md` for model notes.

Set `BASYX_URL` to override the default local API URL. Cloud deployment configuration, authenticated write access, concurrency safeguards and migration of the live database are pending. The seed is demonstration data, not an export of the current live MongoDB database.
