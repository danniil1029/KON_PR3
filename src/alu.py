"""Арифметико-логическая операция варианта 10."""

from .isa import WORD_BITS, WORD_MASK


def rol32(value, shift):
    """Циклически сдвинуть 32-битное слово влево на shift по модулю 32."""
    value &= WORD_MASK
    shift %= WORD_BITS
    return ((value << shift) | (value >> (WORD_BITS - shift))) & WORD_MASK
