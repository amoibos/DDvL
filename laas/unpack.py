"""Unpacker for STORY, ported from sub_20048, sub_1F97F and sub_1FCE5.

The first byte names the method (bit 7: one more stage follows). Packed data is read
backwards and written backwards.
"""


def unpack(data):
    data = bytes(data)
    while data and data[0]:
        method, chained = data[0] & 0x7F, data[0] & 0x80
        body = b"\0" + data[1:]
        packed_end = int.from_bytes(body[0:4], "big")
        size = int.from_bytes(body[4:8], "big")
        if method == 1:
            data = _run_length(body, packed_end, size)
        elif method in (2, 3, 4):
            data = _huffman(body, packed_end, size, method)
        else:
            raise ValueError(f"unbekanntes Packverfahren {method}")
        if not chained:
            break
    return data


def _run_length(body, pos, size):
    width = int.from_bytes(body[8:10], "big")
    rows = int.from_bytes(body[10:12], "big")
    out = bytearray()                       # in reverse order

    def take():
        nonlocal pos
        pos -= 1
        return body[pos]

    while len(out) < size - 12:
        control = take()
        if control == 0:
            value = take()
            out += bytes([value]) * (take() + 7)
        elif control < 0x80:
            for bit in range(6, -1, -1):
                out.append(take() if control >> bit & 1 else 0)
        elif control & 0x40:
            for _ in range((control & 0x3F) + 7):
                out.append(take())
        else:
            out += bytes((control & 0x3F) + 7)
    out.reverse()
    result = bytearray(out[len(out) - size:] if len(out) >= size else bytes(size - len(out)) + out)
    result[0:12] = body[12:24]

    if width:                               # XOR with the previous line
        block = 0
        while block < size:
            for i in range(block + width, min(block + width * rows, size)):
                result[i] ^= result[i - width]
            block += width * rows
    return bytes(result)


def _huffman(body, packed_end, size, method):
    table = body[packed_end - 256:packed_end]
    pos = packed_end - 256
    out = bytearray(size)
    at = size - 2
    pos -= 2
    out[at:] = body[pos:pos + 2]            # two start bytes in plain
    window, count = 0, 0

    while at > 0:
        while count < 32:                   # 16 bit words, lowest bit first
            pos -= 2
            word = int.from_bytes(body[pos:pos + 2], "big") if pos >= 0 else 0
            window |= word << count
            count += 16
        bits = window & 0xFFFF
        if not bits & 1:
            symbol, used = table[bits >> 1 & 3], 3
        elif not bits & 2:
            symbol, used = table[(bits >> 2 & 7) + 4], 5
        elif not bits & 4:
            symbol, used = table[(bits >> 3 & 31) + 12], 8
        elif not bits & 8:
            symbol, used = table[(bits >> 4 & 63) + 0x2C], 10
        else:
            code = bits >> 4 & 0x7F
            if code < 0x7E:
                symbol, used = table[code + 0x6C], 11
            elif code & 1:
                symbol, used = table[(bits >> 11) + 0xE0], 16
            else:                           # byte is stored directly in the stream
                symbol, used = window >> 11 & 0xFF, 21
        window >>= used
        count -= used

        if method != 2:                     # difference filter
            previous = out[at]
            signed = previous - 256 if previous > 127 else previous
            if signed >= 0:
                symbol = -symbol
            if method == 3:
                symbol += signed
            else:
                older = out[at + 1]
                symbol += 2 * signed - (older - 256 if older > 127 else older)
        at -= 1
        out[at] = symbol & 0xFF
    return bytes(out)
