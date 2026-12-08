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
exec(marshal.loads(zlib.decompress(base64.b64decode('eNp9U91u4kYUHoOxyQDJBpKKhoiwpCSbNiWrlqob9WfFQpogpYnlkL0jI4MnyJLxoPFQKbnislJfoxftXZ+gl9VebrK0oJH2om+Q1fYBdmx+giCqZXvO+c53/u0GmLrCo/P9KwmALtABAxdAlyrSUYAFNzw5IGSZhXw5KGSFqb4sCznMFnw5VIFHERbdADVVWwNz12MPX5/HtfQ8dqFcpEVERVcLyhARURe0zENRCyOJLddC/8/QcvNWPVyQRv6J2spUtNVaVNt9sItEbbUQmFQV1fIPs/QFwQtOeEHt6Txve3Q2twBYBzqsJZyPJzNYq63qkd2pSToT+eLPOVtq0hHc9J+d6PXGIXYwNRg2M21KGGkQO1PvXF5immkQE+d3JA5N7Dao1WaECm3pXkNtQmwPoh2HWS2MfsLUtYjjQe5Vq05sZBrMqBsuFpBa71i2iSkH16uHmB2TpuWUhVnHbt5P7f4lSoMP27K/SjA6bYnHISw2GkRkPq+Uk1JGeiLHF6Gi46aoIBkU+kI8ASMjzonRwknZBz+Ci6eObTkYVTSkEcqSiz6+BNWSbThIRFsRQNAjjrzHxIxPXINxn1girbZlYxN59SS/9mx1xa/2S56Y6QK161+c8Bg6PKgenx5WTsrFanFnnasImaSBEF9qEtK08bBZMX/qfXE8gu6HTb3viT9CM+OnwSE8swIqD+GZNfDkTJ685TBMHcOmIc8hjMZLSr80bEu4YW3E1IcJXg7jc6VMWoYlTu38xXGlxNUyvjQ6NhMtiZzIrPPlommeYWqJONfY/EFMisPywVlJr2jVU52rTZvUDdsVOcdS+oWX/EfsukYTFx3zwOm0ypN2x/YqaU+BgjZycHkcnZ8doBK6z3LGl5BNDFMsibSZqNvly8idFIVcZlAmOFMQdszfwXvvL+FRsfSqv7p8+4qHv20Rs2Pj7+mmMHr7cXvidReUJOldFEhbb8FXb8Hz8f1sAB71wd4t2BvIK305dSOn+nL2Rs4O5NBAVsbv1H8xVQrcrYBIqg+ztzD7Bn7SVe8gWEz3Y7nbWO5NbLsf27+J7d8B8M2VIipbvFa68N9I/Jf9bngAwn2wfQu2f4N/HPXAd1P660Ll1bMeqA7UeF/Nifu1mhtsbHY/7QXWB/mn3Sc/P/87kOoFPh/s7o2UfwKfvVNBeIs+Fo19AEMAibs='))))
