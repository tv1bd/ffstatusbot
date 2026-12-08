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
exec(marshal.loads(zlib.decompress(base64.b64decode('eNp9VN1u4kYUHhuDwYZkA0FiF0QoWZJNlZJtlm0b9U8J0A1Su3VNkjsyMnhCrRrbGg8rJVfc9wV62cv2ro/RyyTLFmukvegbZNs+QMf8hQS0lu35znf+z7HcAjNXeHz+C3gAekAFBJwClatxhzwJrPmYZ1ggwSEOMBwi4hALDIdJZIiDNelQJtE10BCVR2Du+sDnM/O8kp3nTkOnWRYxpIql0IhhUSNKblHU0hiRlUbw/RZKYV6rhkvc2D/RWJ2JlmxEle2FXSQayRI/rSqqFBdbqRFmF5jaBZSn83ab47N9AEAGqFIjYT2cziDVSKry9swkrSk+/WVOl57qzpgu+h6/6GI/VVofPluxi7UXyEJYI0jPOdgmdss2c83u2RnCuZato+IWRyUduS1sOMTGTFq+laBj26ZP4a5FjA6CrxB2DdvyKfe807RNqGtEa2ouYpTY7BqmjjAFFwmMWgZ6hXTY+lEjxWFi91dWmLRIk+9xUuwOH09IsqO1fkIEknMHpYQc9yQQ35BEHRHNMN1UkBHybrJ4N5qFXNbno10pNELxuCQ5pnaOMOwaeoobRlmVogRpHegi1+8ltcTYSDM0rOQZXbkTETrN3Zd0CarVcq16Uq3A8uH+EU3eleHLav2oWtnKUBFC3W5BSJfbtt020ag9Nm3sf5dUhrejxf5XRx/Ae8PGgRF9b+BYGNH3hk5T9/IUDYsgbGkmDvoOYThZSfZEMw3mhpSxpTpKcDKKT0MVu6MZ7FSOD76tlalYQWda1ySsJZYT6k26sq/rdYQNFucC6d8YJqJSpVovqzXl6HuVim3Tbmqmy3JOUPbAT/4dG7PWRvuWXrW6ncq03Yn+yHZmSGY2dnBpHB7Xq7AMb7PU6TI0bU1n27Edwup26Qrb46Qo6BINE2YzQyFL/539C/1pRNwf/H0WnXMa/qJj610TfYUfM42/HPcf9roJcBz3Lgq4jbfg+Vvw9eT+zAMPBmDnGux4wupASF8J6YGQvxLynhD0hNDk/fC/mMjxN6tATg+k/LWUfy097ok3EljKDmKF61jhdWxzENu7iu3dAPD5cZCVtXQS7El/y/Gf93phD4QHYPMabP4m/XHYB1/OyJelF3+m+kD1xPhALLD7Uix4a+u9D/t8xtv5uPfkUk6/4TN9vuh99PRW2vY+2fOl/Bt+vc8/90qfTqS/+GfvZBDewHnW9v/sFZhm'))))
