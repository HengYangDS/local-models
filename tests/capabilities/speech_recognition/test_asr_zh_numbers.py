"""Chinese numeral folding in the speech-recognition number script, loaded without a runtime."""

from local_models.capabilities.speech_recognition.scripts import asr_zh_numbers


def test_numerals_with_units_and_shorthand():
    fold = asr_zh_numbers.normalise_numbers
    assert fold("十五") == "15"
    assert fold("二十") == "20"
    assert fold("一百五十") == "150"
    assert fold("一百五") == "150"
    assert fold("一千二") == "1200"
    assert fold("两百五") == "250"
    assert fold("一百零五") == "105"
    assert fold("三万五千") == "35000"
    assert fold("三万五") == "35000"
    assert fold("二零一一") == "2011"
    assert fold("十") == "10"
    assert fold("零") == "0"


def test_runs_that_are_not_well_formed_numbers_stay_unchanged():
    fold = asr_zh_numbers.normalise_numbers
    assert fold("万一") == "万一"
    assert fold("万万") == "万万"
    assert fold("万五千") == "万五千"
    assert fold("一二三四五六七八九十") == "一二三四五六七八九十"
    assert fold("三四十") == "三四十"
    assert fold("一两百") == "一两百"
    assert asr_zh_numbers.cn_run_to_number("十五米") == "十五米"
