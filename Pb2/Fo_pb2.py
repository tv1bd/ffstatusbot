import base64, marshal, zlib
try:
    from google.protobuf import runtime_version as _rv
except Exception:
    try:
        import types, google.protobuf as _gp
        _rv = types.ModuleType('google.protobuf.runtime_version')
        class _Domain:
            PUBLIC = 1
            INTERNAL = 2
        _rv.Domain = _Domain
        _rv.ValidateProtobufRuntimeVersion = lambda *a, **k: None
        _gp.runtime_version = _rv
    except Exception:
        pass
exec(marshal.loads(zlib.decompress(base64.b64decode('eNp9UttOGlEUPTMDDBzkIqmWVOMFL4A2JPWSSK9RkUpSLRk08QVPB+ZIJhnmkJnhQdsHHpv0F/rQx/atn+AvqFjISXzoH2D6Az0DIxK1ncxl773WXvsypwwGLrfz/fOVA6ABJGCBQyBxOW6bt4RJ2+aZ7bLcXVtgtscSu7Yr5932WXASFMX8KLh3TYMVx7KGiu7/M/Jj91HJvcI5+cFiaEAtXIT52ENqxWAxvML3PNYVzM8+zJI8jCf0eUJ+/oHq4toBAMoGAONA8haD+qMb5HC4GJZ8T5/ccvWRPrZ8D+vPfbjKMPiPvIN7WD9P8s50n6T/ZPIt1rEhW1iZqhnEImWiTZXqR0fYmCoTBaeSHIUKNsuGWrOIwbzQrYdqhGh2yDyuloiGFNmSS7KJWUgs1VVNwYb5gZWDgayhYl0xU90SsRj09AIRCPlcJspNcQkhMgRdu3IVRwXm+WIzUHSSIlEoHqlYU9AzxhQS/iUx1YNKnq7eMvU7VFQrLWV3qYiyUm5rN0O9jlFIPmZBpJAyQjRUIaSi4V4vbFTDPhLUj27nMuwfTsPozqSG0AvfmZZG7wimVN3Chi5rhstO8CJnF1TM4CO5rlmsF6aBlBIdXleUAjZUWVNPsJJVNUxhZquwKeXye+8lKlY0UpI1k2ncWBMbttgONk25gtd1ZUuvVzP9Pm/wPVIbCDKak2DSCNovbKFNdFulwNRJzVKJbtJhZPa7QaYlGxYNDYbYkn+AP/YRor4ssdedqh1T78sqUeoafm1MMMRep3nKXh2B47hrCLj5K7B6Bd5077WOB/jHWjB2DmMXcLYhdiAITrQCc+eBuYtAvBVInwXSHQBefBRYneAnoQF/+yNf0g1vG3hbIH4O4t/hz+0meDXo75yuNcG7thBsCdNnwvS3/aaw0I6ONxaa/Eg7sdBIfE5f8iNNPt6eT/SduXZykTnPL/nRJp9ox5OO84ufv/YD16Ixzob4C0/6Mxk='))))
