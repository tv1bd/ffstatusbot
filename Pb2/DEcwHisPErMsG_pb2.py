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
exec(marshal.loads(zlib.decompress(base64.b64decode('eNqNVN1S20YUXsmyZa8xBvFTF3sMMX8hpSaAacOUJA22G9w0RCNDcmV2ZGvtaCpLGkluB6583xdJ7/oYvQQCtUYzucgbkEkfoCv/gw2pRtae833nO2f36Fgl0Hf52+tnnQagDgRggSMgUDlqj7Y8s65NE5uxvE3bQ2yfxTZthth+K9C0vTm4F7RGZkGB5WfAwHXPxWODOB8fxI58R3GS0SewKV8LIVkD/NywrKm2ZY0XvHdH8IuDrOBPUW39RGGyL9tUYYRfHXqKicJUiu7uaoRPDo8SAiTO043z8A8H45bba+UEgBgQYGFC/brbg2hhSgiu9nVS7drCyAAX7eryhAvdoQsN1wmjhAvfohsb4Hq6ccJxd9TjbtHB+eZvZeJk9jlWsSFaWJrTDc3SSpoyV6yVy9iYK2kSTq5QDpSwWTJk3dIM4oV7HtI1TXEho6ZachWj37BhyprqQuZxtagpSBItsSiamEBssSYrEjYccDKdwW7yN29lU8fGS7OSbNY2X5B5gLeQiXc0DF2juAXIZEj+iHeOuh/cmE5eY5P72CSnWp+5oiDbtrkg9NRkKUIRAcOFIZt+K1ool4nQTWAcBkouYB3rOOIhkNcVVM1KhCFOgFuDbAZboqyYkUCzZHx4yfa6wW3BEK+IVlkzqiinlrVI6H/INmeinQ1vcGPQvy+XflXFKm7uOjCT6JCb3FcwTFpTlhWMdLmEaobSiin6mh3bdCZvthLpxY19ZxRlsulXmeybvVyezwpymrTdmb4Oov1s/iCbWZcZl4wPJ9vrhjxLguR7X47cXIk5LEKSVkLICVc0raLg1uslM2e4XwMniHoDZrj/dWcM3Rg5w9OCb4ydwbTgG6PnRG7UScqqhQ1VVAyvK/CjzmDGX4uKTGSYb0cKrQKvW/kdX0arijJZ+cPdX3Jph0xDWawpFjkSqYmkojP+TJLy2JBJnhMs/UTejAMz2XxayPEHrwSHrShaUVRMUrNjxXfd4i+xaYoV/EyVsmqtmuket8MfaHofSMLaAtPh0GE+i9KoVyXvhJGiiRKWkKZbZN+mM47M7qaQaYmGRWL6IKxKf4LP7peBjEy29PuebPJZMi/P3XlJ6seOf6eqSTUFPzGWSJD7nswH5HnloSjq0wiglj6ArQ/gaed+ZIOxBlg7B2s2M9lgomdMtMEkzpiEzXhtxtd5xv4NsRR9NQmC0QZMnMPEe7hQZ68gGI03QovnocX3oeVGaPsstH0FwA8HkOxw9BDW4ccg98d23W8DfwMsn4Pld/CvvQvwuM8/Tf38N4EObZZrsIvkPmUX7dn5+oMLOmavrdfvnwajl3Tsgk7a3z7seav299uuN39JL1zQ39lbj3peyn6663rfXNKrF/QT+/GPPW/nVu4feufTBPAvGQukZ/8BNyr7cg=='))))
