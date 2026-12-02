# Travel Journal Share CW2 Implementation

This implementation turns the CW1 prototype into an Azure-ready multimedia sharing application. The browser provides create, retrieve-all, retrieve-individual, update and delete flows. The target cloud design stores binary content in Azure Blob Storage, metadata in Cosmos DB, and exposes the five operations through Logic Apps.

## Completed locally

- CRUD API with validation and atomic local file cleanup on failed metadata writes.
- Search by title or description and image/video filtering.
- Translation action in the card UI, backed by a local preview when Azure Translator variables are absent.
- CORS and health endpoint for a separately hosted front end.
- Azure Function source for the Translator integration.
- Logic Apps endpoint/data contract and failure policy.
- Azure DevOps pipeline that tests, compiles and packages the application.

## Azure configuration still required

Create the resources in the order described in `docs/AZURE_NEXT_STEPS.md`, then replace the front-end API base URL with the Logic Apps endpoint. Configure secrets in Azure settings or a secret store; never commit keys.

## Scope boundary

The repository does not claim that Azure resources are deployed. The local server is a deterministic development adapter. The Logic Apps contract is intentionally explicit so each workflow can be built from the Lab 6 Cosmos DB pattern and verified in the Azure portal.
