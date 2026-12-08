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
exec(marshal.loads(zlib.decompress(base64.b64decode('eNqVVt1S20YUXsuWZdY2BgNFMRS7JA6hSUz4SRu3DQSwG9wGxyNIctEhGtlaHE1kySPJTMlMZ3zfXvYh0l71EfoAnU4gptZoJhd9A/LzAN1d/xZjJ/EY7znfOd/502qXAuj6+JrrW94NQBUIwAKPgeDKuLYYyx0lMoNlj8VS2Y1lr8VR2YNlnzVEZTYDt/xWIAr2uFwE9Hw+I/h0L56b6cUeex/P4IhegVvxNhAcdSgXOy/qSlOyRvfYwR65eK9V8K24mvyxvfGuaBN7gdy1c7sY25tYYdpVBXKJ872EIeznbvu5czd6/eaaa/FvAKaBAPfGtAvtGeA8gv9a1yS1tiwEemxTbd4P2BYcwAuezxOGsS3UhzfSY+vwRrEt3Ic31mPr8MaxbaIP75MeW4c3iW38gHx8H94FbIsMmEukDw9epH/zU8+id5GGDMlCcqxs6JZe0NVYvrK/j4xYQZdRYt7lQBmZBUMpW7qBtVBHE8u6rhLIqGiWUkLiATJMRdcIZB6W8roqypIl5SUTYYjLVxRVRoYDng3vIqkklsxiguY0F/CegmfA2V+9cBgXR9BHTxSzjIxwAHqswzLiXTHXFTYchx4Snmew5l+aTPzfOZFFJu5qKfIXC7mmHPZDd0WRKd8dDkGu8ESyRAwwFMBWnJ73YGUoPAqHSE+mJZXKPEvtGKIEWgNHawhC1lIsFfE+qi5A776CVDnJD9Gion2Kaq7J8Aj0qZJWrEhFxEOadxFyNMTiMh+kMWKDYywuh29CPyqVrUOREvnhD6KtRCD0teU3TGtItKasUniqSaXGpOkspAM8aqMzK/woDEl7SodFx5CXZNwDS1Xsv4nbErMkhI+GCLXaukH7ZMOTMFRU9bykiiQO3kom76eGNQhpLFHR9vXmDK6+Z47NdYPwSICyQbYjDTD8MQFyhBeZhv7ueLi5A0mtNLddZKtlpc6k10a21sZiw2PQ34BUdIBUOjC24/cE/ci7yUwiy+0HsEyGXjHUxtZqECZgsECgsipZ+7pRoiQ276Vvx7ITaL0uYjm/lHVC4t10dje9vv1oK7OTSwvKHH6nnMkzqJhN7+ymU0uKiW8IJ9bH2lwXV5SfsJtSJb7Rwb5J5Q2+P5Rf8I9z9T2uzXVjPXU3rTwntN8/gpYTMttp5R3zAfUvz087nCjKekEUnVBR14sqahwu+IQzyB3p+MXOcWaQG9AZEc8ccIa7AZ855AxPAz5z0Dn8mTwJRbOQoUmqwRKCT2wdgzMPJVXBNJRregqNBA8b8R1vSi9JCl5zDzbuZTYdLoX2pYpq4ZZwTlHOO6PrsryDDAXHeYbkbxUVOTCV3tkUMrnd+4LDNd4vE+dsSTMbJPk2Mk184KxrclqrlFLtdlv2Xb3cBWK3JsF0wuKDnbS4KXay7OCdp+qSjGRRL1u4btMZFc12USI+Pw0L+3RBSJN/A2/JPeSEujdxonzo+L4p6XJFRavGPLaTR2SSPXjqdrlcrwPAdfkVuPkKrLW+t2wwUgcLx2DB9ozXPVNHnqm6Z/bIM2t7WNvjbf2OvwtyLuZ0HPin6nD2GM6+hJeq3CkEwzP1YPw4GH8ZnKsHk0fB5CkAX9/ncXHDOb4K//WHf05WfTbw1cHcMZh7Dv/YqoHb3Xr2T4xs21y4zsXx9wUXt6MXq5/XmGn7xlL1ygv/9AnzaY1ZsBOLHe26fesrol06YeI15kv7i2RHu2mvp4h2/YRJ1Jg79tpGR1u172wS7doJc73GrNmr6x3ttn3vPtFunTDJGvO9/d12R8sMtPXL9w+z+joKfJcN8i/dfwMayxU='))))
