from hashlib import shake_256

from UnityPy.enums import CompressionFlags
from UnityPy.helpers.CompressionHelper import COMPRESSION_CHUNK_SIZE_MAP, DECOMPRESSION_MAP, chunk_based_compress


def test_lz4_blocks_compress_independently():
    for codec in (CompressionFlags.LZ4, CompressionFlags.LZ4HC):
        size = COMPRESSION_CHUNK_SIZE_MAP[codec]
        # The first block alone fills the output past the threshold for the next block.
        chunks = [shake_256(b"noise").digest(size), bytes(size), b"tail"]
        for version in (6, 9):
            packed, blocks = chunk_based_compress(b"".join(chunks), codec, version)
            assert [block.flags for block in blocks] == [0, codec, 0]
            position = 0
            for block, expected in zip(blocks, chunks):
                assert block.offset == (position if version >= 9 else None)
                end = position + block.compressedSize
                assert DECOMPRESSION_MAP[block.flags](packed[position:end], block.uncompressedSize) == expected
                position = (end + 15) & ~15 if version >= 9 else end
            assert position == len(packed)


def test_short_block_stays_raw_when_compression_would_expand_it():
    packed, blocks = chunk_based_compress(b"tail", CompressionFlags.LZ4, 6)
    assert packed == b"tail"
    assert blocks[0].flags == 0
