"""Azure Function advanced feature: translate a journal description."""
import json, os, urllib.parse, urllib.request

try:
    import azure.functions as func
except ImportError:  # allows local syntax checks without Azure dependencies
    func = None

def translate(text, target):
    endpoint=os.environ['TRANSLATOR_ENDPOINT'].rstrip('/')
    url=endpoint + '/translate?api-version=3.0&to=' + urllib.parse.quote(target)
    req=urllib.request.Request(url, data=json.dumps([{'text':text}]).encode(), method='POST', headers={
        'Ocp-Apim-Subscription-Key':os.environ['TRANSLATOR_KEY'],
        'Ocp-Apim-Subscription-Region':os.getenv('TRANSLATOR_REGION',''),
        'Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=15) as response:
        return json.load(response)[0]['translations'][0]['text']

def main(req):
    try:
        body=req.get_json(); text=str(body.get('text','')).strip(); target=str(body.get('targetLanguage','es')).strip()
        if not text or len(text)>5000: raise ValueError('text must contain 1-5000 characters')
        result=translate(text,target)
        payload={'sourceText':text,'targetLanguage':target,'translatedText':result}
        return func.HttpResponse(json.dumps(payload), mimetype='application/json', status_code=200)
    except Exception as exc:
        return func.HttpResponse(json.dumps({'error':str(exc)}), mimetype='application/json', status_code=400)

if func is not None:
    from journal_api import register

    app = func.FunctionApp()

    @app.route(route="translate", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
    def translate_http(req: func.HttpRequest) -> func.HttpResponse:
        return main(req)

    register(app, main)
