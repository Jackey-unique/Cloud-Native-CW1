import base64
import binascii
import json
import mimetypes
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

import azure.functions as func
from azure.core.exceptions import ResourceNotFoundError
from azure.identity import ManagedIdentityCredential
from azure.storage.blob import BlobClient

MAX_BYTES = 10 * 1024 * 1024
MEDIA_TYPES = {"image/jpeg", "image/png", "image/webp", "video/mp4"}


def reply(status, payload=None):
    return func.HttpResponse(
        json.dumps(payload, ensure_ascii=False) if payload is not None else None,
        status_code=status, mimetype="application/json",
    )


def workflow(setting, method, payload=None, asset_id=None):
    url = os.environ[setting]
    if asset_id is not None:
        path, separator, query = url.partition("?")
        encoded_id = quote(asset_id, safe="")
        path = re.sub(r"(?:%7Bid%7D|\{id\})$", lambda match: encoded_id, path, flags=re.I)
        url = path + separator + query
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(url, data=data, method=method,
                      headers={"Content-Type": "application/json"} if data else {})
    try:
        with urlopen(request, timeout=45) as response:
            body = response.read()
            return response.status, json.loads(body) if body else None
    except HTTPError as error:
        error.close()
        if error.code == 404:
            return 404, {"error": "Memory not found."}
        if error.code in (400, 409, 413):
            return error.code, {"error": "The workflow could not accept this request."}
        return 502, {"error": "The Azure workflow could not complete the request."}
    except (URLError, TimeoutError, ValueError):
        return 502, {"error": "The Azure workflow could not complete the request."}


def fields(req, upload=False):
    if len(req.get_body()) > 15 * 1024 * 1024:
        raise ValueError("File must be no larger than 10 MB.")
    data = req.get_json()
    if not isinstance(data, dict):
        raise ValueError("Send a JSON object.")
    title, description = data.get("title"), data.get("description", "")
    if not isinstance(title, str) or not title.strip() or len(title) > 120:
        raise ValueError("Enter a title of up to 120 characters.")
    if not isinstance(description, str) or len(description) > 2000:
        raise ValueError("Enter a description of up to 2000 characters.")
    result = {"title": title.strip(), "description": description.strip()}
    if upload:
        media_type, name = data.get("mediaType"), data.get("fileName")
        content = data.get("content")
        if not isinstance(media_type, str) or media_type not in MEDIA_TYPES:
            raise ValueError("Choose a JPEG, PNG, WebP image or MP4 video.")
        if not isinstance(name, str) or not name or len(name) > 255:
            raise ValueError("Enter a valid file name.")
        if not isinstance(content, str):
            raise ValueError("Choose a file to upload.")
        raw = base64.b64decode(content, validate=True)
        if not raw or len(raw) > MAX_BYTES:
            raise ValueError("File must be between 1 byte and 10 MB.")
        result.update(fileName=name, mediaType=media_type, content=content)
    return result


def register(app, translate):
    @app.route(route="journal/assets", methods=["GET", "POST"], auth_level=func.AuthLevel.ANONYMOUS)
    def collection(req: func.HttpRequest):
        if req.method == "POST":
            try:
                payload = fields(req, upload=True)
            except (ValueError, binascii.Error) as error:
                return reply(400, {"error": str(error)})
            return reply(*workflow("JOURNAL_CREATE_URL", "POST", payload))
        status, items = workflow("JOURNAL_LIST_URL", "GET")
        if status != 200:
            return reply(status, items)
        query = req.params.get("q", "").strip().casefold()
        if query:
            items = [item for item in items if any(
                query in str(item.get(field) or "").casefold()
                for field in ("title", "description")
            )]
        return reply(200, items)

    @app.route(route="journal/assets/{id}", methods=["GET", "PUT", "DELETE"],
               auth_level=func.AuthLevel.ANONYMOUS)
    def asset(req: func.HttpRequest):
        asset_id = req.route_params["id"]
        if req.method == "PUT":
            try:
                payload = fields(req)
            except ValueError as error:
                return reply(400, {"error": str(error)})
            return reply(*workflow("JOURNAL_UPDATE_URL", "PUT", payload, asset_id))
        setting = "JOURNAL_GET_URL" if req.method == "GET" else "JOURNAL_DELETE_URL"
        return reply(*workflow(setting, req.method, asset_id=asset_id))

    @app.route(route="journal/media/{id}", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
    def media(req: func.HttpRequest):
        status, item = workflow("JOURNAL_GET_URL", "GET", asset_id=req.route_params["id"])
        if status != 200:
            return reply(status, item)
        blob_name = item.get("blobName")
        if not blob_name:
            return reply(404, {"error": "Media not found."})
        client = BlobClient(os.environ["JOURNAL_BLOB_ENDPOINT"], "assets", blob_name,
                            credential=ManagedIdentityCredential())
        try:
            stream = client.download_blob()
            content = stream.readall()
        except ResourceNotFoundError:
            return reply(404, {"error": "Media not found."})
        media_type = item.get("mediaType") or mimetypes.guess_type(blob_name)[0]
        if media_type not in MEDIA_TYPES:
            media_type = "application/octet-stream"
        return func.HttpResponse(content, mimetype=media_type,
                                 headers={"X-Content-Type-Options": "nosniff"})

    @app.route(route="journal/translate", methods=["POST"], auth_level=func.AuthLevel.ANONYMOUS)
    def journal_translation(req: func.HttpRequest):
        return translate(req)

