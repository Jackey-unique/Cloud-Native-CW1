# API Endpoints Summary

| Method | URI | Purpose | Backend pattern |
|---|---|---|---|
| POST | `/assets` | Upload a file and create metadata | IUPS |
| GET | `/assets` | Retrieve all assets; supports `?q=` search | RAI |
| GET | `/assets/{id}` | Retrieve one asset and its Blob locator | RIPS |
| PUT | `/assets/{id}` | Update title and description | UIPS |
| DELETE | `/assets/{id}` | Delete metadata and associated Blob | DIPS |
| POST | `/translate` | Translate a description | Azure Function + Translator |
| GET | `/health` | Service health check | API diagnostic |

The local adapter uses `/api/assets` and `/api/translate`; the Azure Logic Apps base URL is configured during deployment.
