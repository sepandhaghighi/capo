# -*- coding: utf-8 -*-
"""capo functions."""

from typing import List, Dict, Any
from .errors import CapoValidationError
from .note import Note
from .chord import Chord
from .utils import _validate_semitones, _validate_chords, _validate_capo_position, _validate_key, _extract_parts, _cosine_similarity, _rotate_list
from .params import NOTES_SHARP
from .params import CHORDS_TYPE_ERROR_MESSAGE, CAPO_POSITION_ERROR_MESSAGE
from .params import CHORD_FORMAT_ERROR_MESSAGE
from .params import KEY_TYPE_ERROR_MESSAGE, KEY_FORMAT_ERROR_MESSAGE
from .params import KRUMHANSL_SCHMUCKLER_MAJOR_PROFILE
from .params import KRUMHANSL_SCHMUCKLER_MINOR_PROFILE


def transpose(chords: List[str], semitones: int, flat_mode: bool = False, validate_suffix: bool = True) -> List[str]:
    """
    Transpose chords by semitones.

    :param chords: chords list
    :param semitones: semitones
    :param flat_mode: flat mode flag
    :param validate_suffix: validate chord quality suffix
    """
    _validate_chords(chords)
    _validate_semitones(semitones)
    result = []
    for chord in chords:
        try:
            result.append(str(Chord.from_string(chord, validate_suffix=validate_suffix).transpose(semitones, flat_mode)))
        except Exception:
            raise CapoValidationError(CHORD_FORMAT_ERROR_MESSAGE.format(chord=chord))
    return result


def capo_map(
        chords: List[str],
        target_capo: int,
        current_capo: int = 0,
        flat_mode: bool = False,
        validate_suffix: bool = True) -> List[str]:
    """
    Map a list of chords from current capo to target capo position.

    :param chords: chords list
    :param target_capo: target capo position
    :param current_capo: current capo position
    :param flat_mode: flat mode flag
    :param validate_suffix: validate chord quality suffix
    """
    _validate_chords(chords)
    _validate_capo_position(target_capo, current_capo)

    semitones = current_capo - target_capo
    return transpose(chords=chords, semitones=semitones, flat_mode=flat_mode, validate_suffix=validate_suffix)


def key_scores(chords: List[str], flat_mode: bool = False, validate_suffix: bool = True) -> Dict[str, float]:
    """
    Return scores for all possible keys based on a list of chords.

    :param chords: chords list
    :param flat_mode: flat mode flag
    :param validate_suffix: validate chord quality suffix
    """
    _validate_chords(chords)
    pc_vector = [0] * 12

    for chord in chords:
        try:
            chord_obj = Chord.from_string(chord, validate_suffix=validate_suffix)
            for pitch_class in chord_obj.pitch_classes:
                pc_vector[pitch_class] += 1
        except Exception:
            raise CapoValidationError(CHORD_FORMAT_ERROR_MESSAGE.format(chord=chord))
    scores = dict()
    for i, note in enumerate(NOTES_SHARP):
        profile_major = _rotate_list(KRUMHANSL_SCHMUCKLER_MAJOR_PROFILE, i)
        profile_minor = _rotate_list(KRUMHANSL_SCHMUCKLER_MINOR_PROFILE, i)
        key_major = str(Note(note).transpose(0, flat_mode))
        key_minor = str(Chord.from_string("{note}m".format(note=note), validate_suffix=False).transpose(0, flat_mode))
        scores[key_major] = _cosine_similarity(pc_vector, profile_major)
        scores[key_minor] = _cosine_similarity(pc_vector, profile_minor)

    return scores


def detect_key(chords: List[str], flat_mode: bool = False, validate_suffix: bool = True) -> str:
    """
    Infer the most likely musical key from a list of chords.

    :param chords: chords list
    :param flat_mode: flat mode flag
    :param validate_suffix: validate chord quality suffix
    """
    scores = key_scores(chords=chords, flat_mode=flat_mode, validate_suffix=validate_suffix)
    best_key = max(scores, key=scores.get)
    return best_key


def transpose_to_key(
        chords: List[str],
        target_key: str,
        current_key: str = "auto",
        flat_mode: bool = False,
        validate_suffix: bool = True) -> List[str]:
    """
    Transpose a list of chords from one musical key to another.

    :param chords: chords list
    :param target_key: target key
    :param current_key: current key, "auto" means detect automatically
    :param flat_mode: flat mode flag
    :param validate_suffix: validate chord quality suffix
    """
    _validate_chords(chords)
    _validate_key(target_key, current_key)

    if current_key.strip().lower() == "auto":
        current_key = detect_key(chords, validate_suffix=validate_suffix)

    target_root, _, _ = _extract_parts(target_key)
    current_root, _, _ = _extract_parts(current_key)

    target_pc = Note(target_root).pitch_class

    current_pc = Note(current_root).pitch_class

    semitones = target_pc - current_pc

    return transpose(
        chords=chords,
        semitones=semitones,
        flat_mode=flat_mode,
        validate_suffix=validate_suffix)


def sharp_to_flat(chords: List[str], validate_suffix: bool = True) -> List[str]:
    """
    Convert chords from sharp notation to flat notation.

    :param chords: chords list
    :param validate_suffix: validate chord quality suffix
    """
    return transpose(chords, semitones=0, flat_mode=True, validate_suffix=validate_suffix)


def flat_to_sharp(chords: List[str], validate_suffix: bool = True) -> List[str]:
    """
    Convert chords from flat notation to sharp notation.

    :param chords: chords list
    :param validate_suffix: validate chord quality suffix
    """
    return transpose(chords, semitones=0, flat_mode=False, validate_suffix=validate_suffix)
