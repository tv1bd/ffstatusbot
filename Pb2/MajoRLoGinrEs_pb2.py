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
exec(marshal.loads(zlib.decompress(base64.b64decode('eNp9Uk1z2kYYXgmBYAE7gN0ohcEEFzvuuDht6Uw9/RrHpjYdO9aIJDe8I9CaUSO0zEpkxm4O3HvssX+gvfVn5Gg7btDsTA79B86kP6Ar8WFiPNVI2ud93mffr90WmHqio/X9KwGAPtCAC46AJtSEPdENLflY5FhywwEOcRxx5QBLHEfdWIDDNbgXdxNLoCGrH4OZ577P52Z5NT/LHUWO8jxiRJMrkSHDo8bUwm1RKyPkphrh/1eopVmvFq0Io/2ZxsJUtMVGQl2/tYtMY7EiTqpKqOXbVVqM60ITXUh9OKtbHa3tFQByQIONjH1vMoO7jUUtvj41SXuCj36b8WUnHcHl4FtLnC7tYhtT3cVGoUuJS1rEKjR7x8eYFlrEwOU1gUEDOy1qdl1CuTV/baEuIZZP0Z7tmh2MXmDqmMT2Keek0yQWMnRXb+oO5pTc7JmWgSkDp5kD/WdC90nbtDXslIPEzu+8MHibp/gSJj+g0xkY11stwrOinmkoQkF4IKXnYITiNk+viNyOpZMw7JLn2FaigRmHoR61FBgYKRjzC3ZcvdNVFjkV8v3P8YnyETcSaQhF84Vy18fNSFDElyz1QQ2o2/ziMZtDB1s/HWr7h7u1x1q1vpZjMkIGaSHE5tuEtC08bIFPlPp3iMXR9fiof0PYHXRjoDQ0pG8MlUpD+sZgmXIjT9m0XUxt3aJhf0MUjceef6ZbJt+G1ZFSGyZ4NozPIjuko5t8VZ8+2q9tM3kHH+s9y+Ut8ZzIaLLUlmHUMTV5nFNs/GhamMGdan1bq6lPDjUmty3S1C2H5xyj/CM/+QF2HL2Nt2yjavc6O5N2x/4npDtFctlog8PS6Gm9irbRdZY6m0cW0Q1sINJ1ed0OSyFnUhTiR0pdrpmisG38Cd77954t+Geo7ZNd06bV4AzL3RMW/bZDjJ6Fv6fLXOSfk/OG/65CgiC8SwBh5S346i34Yfx+7YE7A7BxATY8aWEgZc+l7EAqnktFTwp7UmT8v/dvUhbEqwUQzw5g8QIWX8NP+vIVBHP5QbJ0kSy9Tq4Okpvnyc0rAL75JcwrnHsZ7sN/4ulfN/tRD0QHYPUCrP4B/9q7BN9N2WeV3VfKJdA8OT2QS/w9k0ve0nL/00sx52183n9wFs/+LeYuxbL32cOx9UZcfyeD6Aq9z1v7D1g6fQc='))))
