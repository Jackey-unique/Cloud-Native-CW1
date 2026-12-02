# Azure Next Steps

1. Create one resource group and a Storage Account. Enable static website hosting and create a private `media` Blob container.
2. Create a Cosmos DB account, database `traveljournal`, and container `assets` with `/id` as the initial partition key. Record the endpoint and key securely.
3. Create the Logic Apps workflows from `azure/logic-apps/assets-api-contract.json`. Start with POST and GET-all, then add GET-one, PUT and DELETE. Use the Cosmos DB connector and Blob connector demonstrated in Labs 6 and 8.
4. For POST, validate title, description, MIME type and size; upload to Blob first; write a Cosmos document containing `blobName`; if the database write fails, delete the Blob and return an error.
5. For DELETE, remove the Cosmos document and then the Blob. Return 404 when the document does not exist.
6. Create an Azure Function App using `azure/function_translate`. Add `TRANSLATOR_ENDPOINT`, `TRANSLATOR_KEY` and `TRANSLATOR_REGION` as application settings. Expose the HTTP function route `/api/translate`.
7. Create an Azure AI Translator resource and test the function with `{ "text": "A mountain walk", "targetLanguage": "es" }`.
8. Push this repository to GitHub. In Azure DevOps, create a pipeline from `azure-pipelines.yml`, run it, and confirm the `travel-journal-build` artifact is produced.
9. Update the front-end API base URL to the Logic Apps endpoint, configure CORS on the workflows, and test all five CRUD operations from the live site.
10. Record the five-minute walkthrough: live CRUD, Blob and Cosmos records, Logic Apps URIs, successful pipeline run, and the Translator feature.
