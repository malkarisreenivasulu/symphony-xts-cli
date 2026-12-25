import json
import pytest
import httpx
from symphony_xts_cli.adapter import Adapter
from symphony_xts_cli.core import Service, CLIError

@pytest.fixture
def service(monkeypatch):
    monkeypatch.setenv('XTS_MARKETDATA_URL','https://broker.example/apibinarymarketdata')
    monkeypatch.setenv('XTS_MARKETDATA_TOKEN','market-secret')
    return Service(Adapter())

@pytest.mark.parametrize('operation,code',[('quote',1501),('depth',1502)])
def test_snapshot_payload(service, operation, code):
    def handler(request):
        assert request.method=='POST'
        assert request.url.path=='/apibinarymarketdata/instruments/quotes'
        assert request.headers['Authorization']=='market-secret'
        assert json.loads(request.content)=={'instruments':[{'exchangeSegment':1,'exchangeInstrumentID':2885}], 'xtsMessageCode':code, 'publishFormat':'JSON'}
        return httpx.Response(200,json={'type':'success','result':{'listQuotes':[]}})
    service.transport=httpx.MockTransport(handler)
    service.run(operation,exchange='1',instrument='2885')

@pytest.mark.parametrize('exchange,instrument',[('NSE','2885'),('1','RELIANCE'),('999','1'),('1','0')])
def test_bad_instruments(service, exchange, instrument):
    with pytest.raises(CLIError):
        service.run('quote',exchange=exchange,instrument=instrument)

def test_search_query_encoding(service):
    def handler(request):
        assert request.url.params['searchString']=='A & B'
        return httpx.Response(200,json={'result':[]})
    service.transport=httpx.MockTransport(handler)
    service.run('search',query='A & B')

def test_history_query(service):
    def handler(request):
        assert request.method=='GET'
        assert request.url.params['compressionValue']=='60'
        assert request.url.params['startTime']=='Jan 01 2026 091500'
        return httpx.Response(200,json={'result':{'dataReponse':''}})
    service.transport=httpx.MockTransport(handler)
    service.run('candles',exchange='1',instrument='2885',start='Jan 01 2026 091500',end='Jan 01 2026 153000',interval='60')
