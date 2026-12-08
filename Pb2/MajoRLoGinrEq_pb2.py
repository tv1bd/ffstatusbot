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
exec(marshal.loads(zlib.decompress(base64.b64decode('eNp9VctPG0cYX9uAzRgbY16TQICQB4GkqEqJFNQ8ShJCiCCQJWkTqc5ovDu2p6x3NrNjUnLiWKm3qsceemxv/Rd6a29NQgpaKYf+B0S59dRvx16bV2qBPfP7vvl97xnL2Pdpb/x++ClmGFuGaSjjmWHGFmP34ioxGq7jsG5T7XqdgHWHSup122LqXqdCo0YhuTpgHPmcNmYaK9VVaP9/jdWho1KzfSbWOJ8tdO9jyxXQ6vhxbIVsITcTr+/AK7R69ngtswP0Ek29xOr5Y6wnrz4xDPuWYQwbZqqQdfsiyTNcyJmdl062dN3+5il0RNaM20yDrOsj5zJHZK1zqTP6fzL7cnSBuUxSxewxTwolLOGMFWulEpNjlrDZ9GQsQDbzLck9JSTsuls74gnhhJC/WS0Kh9hU0SL1GUDJYo07NpP+K2gG1LtMvxFySZS5a7Ln09rQ+L8IoRaezyPENpiriOJVhhNjsQud+R7UWaZVRlz4wm0a6kVpz6GqJGSVcBu3A9ieH0BZy+Hh4Q0wyYWLk1p5EIFrvmJV4ouSekElw6lDggqVthZ0agFGOcUcZokqEV6YFyEx0pI+1OUy9ULIdaI2PYbTEQrZYMwlL7itKrgL0Ey+H2UaaIXxckXhjIYhxAZsexxnNcEJ1APpsJjvQz5tpih3fNytRVnUUWVVITdxTh8HW2WvRiRzIbFM4p4oISEaBZ6Pwqi5/HmNAeUGt1iYqt4opY1UcQ/3aSiHUg51yzVaZrhfI90oCdG74amBKMwGUA9+MDLdoNcg1uAEytW9JnQDgqFFh+ETIElfzkwvQB3XmFWTXG2GnNQKAydKrDMXn4oq06yvb6+HLozoGp9E+Sj/UWUIxZP6ENR/f20An9L4MOprBFvzuVtuJmlWS0fQAPtWMelSh/hAB/GDK4o6+Jq2OI5OHpG3YrqudYCDu8dy3Ig4jshbHDe1zhk0pLvc5v76MUpfaKVRNHhUqW5pTiucQ6da3toWtHWdI1LGtz6mplmaare1WtgT4ViS4iZe1AiUy+FFSaGwHoVOv69zCC0tWTm0pKjES1oTuj/SrFd2Oeohq0Jdlzn1dnkQGbKgfTWyohHo3RCh0qpwxSxVg+F8qBmGUO/BMSfhFYXXIvqypF6FWz6hMF5favQU6vdrnickXHCE+soiRa58pvBXeqSgqephHujuJ5EfFLK0qULG+mTipyDp0qkQ1A47Sl9WX2su6FwJVwfcf6QRJy5EOYKUS0q4WxL4mcbGEKauLQWYZC44ABPqckVKDi1joulgBnmJeDW/gqn2B64D7pMNz8VFvYfmFpKHzjcHRntvRYF7kld1uQ6I7VA8fgV1HRhGsBYNR0dU7gq3bcjKBnVq9Xuzrdihr+7Pgp4DFzrxipfvPgjSZHnu/oq5tLKw+ID/APc+/xG+ggxZmFueX5u//dhcfPSU/wnY5GCQJMQWFiFBd1mIssPqjwK8PDJ8oYGr9czI8P0NcuTQwyMTdfjQ4xPgQ4TT0QDKtvBAijSepiB5h5VozVHgC3AQuxj0zNn2GpOcOvwls+9yhwXozvzabXNx9dGKGSTLjihSxweOaDVyKyRbhlsMZmfOtefdWvVO089I/kh4+0BQaxzwgzx5vDZPbpOWlTVgF56CSvhBD/Gb3sCAUqmC7v0QvAS/Gh/CFz3oCytiLokF7sp5XZFpbzNIXasKu+awG3IElMLM+r/D114iFou9R0bs/Dvjyjvjpv67utdhpId20PhrNP4Gnd1K7iEjO7KTOfc6c+5NZmInM/sqM7tnGJ8/nAKTWXNqC/2Tzn8/u5XaNVI7xsRrY+IX9Nu9beP6vv1fMwt/4G3D3E1kdxKnXyVO//x4OzG1i4e3prbj/buXprcufHf9bfzEdvzi7lRrM7k7fRk2N9/Gh7bjn+xe+rSx+Tt+8X3aaLsohyGK/wDwzNL9'))))
