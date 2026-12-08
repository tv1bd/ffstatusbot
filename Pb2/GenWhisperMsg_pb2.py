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
exec(marshal.loads(zlib.decompress(base64.b64decode('eNqFVl1v2lYYPhgbwwFCAsnqAAtJujShTWmT0Gm0TdMksCTSmiGnH7uhlsEnxKrByDbRUu2Cm0mTdjftR2x3+xOTdjW1KRmWtU7aP0jV3W/nmA+zACkCn/d93vd5v3x8TAn0fbyd9T3nBqABeGCA54B37bl2KcOdIDKFZdpgbNmNZY/B2jKNZa/hs2VmD+76jUACFNh8FAx85ggeH8TzM4PYc8/zGRzRw7NpTxvBUX352WFR0x3JmCgwl3vkFwatvDft6vAjhcm+aFOFQH55aBeRwlSa6lUVyKeGe/E+7Ofu+bnztwf9Fjtr+XcA4oCHhUh1ujcDrjDF+5f7JlntyXxgwBbr8b7CtuAlvOBwHj+GbaERvPEBm8ObwLbwCF5kwObwJrFtagTvowGbw7uCbdwI3vSAzeFFsS12yVxiI3jwqv1Lxl8mdlAVaaKBpNmaphpqSVVmi/XDQ6TNllQJpZIuC0pIL2lyzVA1rIUcTaipqkIgrV415AoSjpGmy2qVQPpJpagqgiQaYlHUEYbYYl1WJKRZ4GUEJ312JOs1pD3Syyk7sb6ANxYcZpn/1gOhg4cDkDZOaohzzbqWmPAcpEkSjsKafzWSchxT+0jHfa1Gf2Ug25HDfuiuy5LNpcMhyJaOREPAAGUDE9BnA3Z8tx0fEyp6maOx4iN20qhuiJUax2DIHb4BPYcyUqQM57MriA2poLNmwuPQq4jVcl0sIw7aEW9C1qavrHFBmx8fzV9ZC69AP6rUjBPBJnFjH6SkSc3bSEFFTTZOuHHSZhRCb9cc/dfVHY5d3r5celEVK+3p2g2Lx3i8WndGbgIVxSreNARy2xC+I5pYfWEPiQkHIVMUJdwhY6skP25a2CdRvXbUULfp2/YUmPAVGCoralFUBBIH7yud89uG2xfHkxjd6xZJ6jDSnelcwshr+GZG49DfHwCXfywq9c7+iu52rbYz6aZGBKG7i5hwBPrbkIKOkWJPiXH8jtDX9pR80Y3e1NfsbagpnSHjsWOlvena7EkYIEhNEY1DVau0t2LRYz8Oa9bE/x4SoVZc3bf8wk5u/9nu3kE+x8sf40fJivQhwn7u4HEuuyof4TeDFR9i6awraVnDLnKd+MVG+2VkA78v5GN8sRKj3bY2szs5+Qfi+uMHXPP83qOc/Cdx/Yv6QJFrybjFCoKklgTBCpVVtayg9lmBjy5SP8DzcM4pjbzarHHhwsmludvwhdNLo9vwhRPM4i7kSclVA2lVUdEYQvAK3fNt5qmoyJiG8h1Pvp3gaTu+5cmqFVHGa/7J1hd72xabRYdiXTFwSzinIBWtiU1JOkCajOO8RNLnsoIsmM0dbPN7+cdf8hbbflZ0nLMrzWyR5I+QruOjZbMq5ar1SrbXbtf+WK31gditQ9CtsPDkICdsC06WAyskKKooIUlQawauW7cmBL1XlIDPQM3APn0Qqko/g/fkBWNNDmzRVO3E8t6vqFJdQQ+0JHYi90n/Bl/P3S6X610AuK69BXfego3u9zMTjLfArVNwy6QnW3TsNR1r0fOv6XmTZkza071O/xNkXdT5JPDHWnD+FM6/gZ802HMIxmZawYXT4MKb4GIrmHkdzJwDcG97Glc4lp1uwL/94e8zDa8JvC2weAoWf4K/7DbBep/+Kr3zG9cEvMmGW+wC/r5iF8zE1cb1JhU3l1ONpe/Wz6jpJnXDvH6zpyTN9KeNpVf+2TNqrkmtmat3HG3FXH9ItOQZhWPcN+89cLS75v0Noi2dUckmdc+8u+5oGfPhNtGWz6ibTWrDfLDpaOuX2kbl+4O6+y4BvNc08n/tP3c4t7I='))))
